// Career Studio V8 Server-First Store
// Single source of truth = authenticated PHP backend.
// Serialized write queue + monotonic localMutationSeq + optimistic revision checks (409) + 401 re-login hook.

import { ApiError, apiFetchState, apiPutState } from './api.js';
import { awardMilestone, evaluateActivityMilestones, XP_RULES } from './gamification.js';
import {
  cloneJson,
  createInitialState,
  isAnswered,
  isUsableAnswer,
  migrateToV8,
  PREFIXES,
  STATUSES
} from './migration.js';
import {
  broadcastPeerNotice,
  clearTabRecoveryEntry,
  getLastJournalPersistedAt,
  initRecoveryJournal,
  isRecoveryJournalAvailable,
  loadRecoveryCandidates,
  persistDeltaEntry,
  updateServerRecoveryKey
} from './recovery.js';

function getBufferStorageKey() {
  const boot = globalThis.__STUDIO_BOOT__ || {};
  const base = boot.baseUrl || (typeof location !== 'undefined' ? location.pathname.replace(/\/[^/]*$/, '/') : '/');
  const user = boot.username || 'anon';
  return `cs8-unsynced-draft:${base}:${user}`;
}

export const Store = {
  catalog: null,
  baseCatalog: null,
  state: null,
  serverRevision: 1,
  lastSyncedAt: '',
  route: { area: 'dashboard', sub: '' },
  ui: {
    selectedProjectId: '',
    selectedAssetId: '',
    selectedJobId: '',
    archiveTier: 'Core',
    archiveGroup: 'Alle',
    archiveQuery: '',
    archivePage: 1,
    archiveScope: 0,
    assetQuery: '',
    assetCollection: 'Alle',
    assetRightsFilter: 'Alle',
    assetFavoritesOnly: false,
    assetViewMode: 'grid',
    selectedAssetIds: new Set(),
    registryName: 'Berufliche Projekte',
    registryQuery: '',
    kbTab: 'Überblick',
    kbQuery: '',
    kbTier: 'Alle',
    kbRole: 'Alle',
    excerptsScope: 'KI-Profil',
    excerptsPreview: ''
  },
  dirty: false,
  saving: false,
  saveError: '',
  offlineUnsynced: false,
  hasUnsyncedBufferPrompt: false,
  unsyncedBufferConflict: false,
  recoveryCandidates: [],
  recoveryQuotaError: false,
  journalStatusText: '',
  bootWarnings: [],
  undoStack: [],
  listeners: new Set(),
  _serverBaselineState: null,
  _saveTimer: null,
  _inFlightSave: null,
  _queuedSave: false,
  _queuedReason: '',
  _localMutationSeq: 0,
  _committedMutationSeq: 0,
  _bufferTimer: null,
  _journalTimer: null,
  _prevAnswers: {},
  _editSessionToken: 0,
  _lastRevEntry: null,
  _onConflict: null,
  _onSessionExpired: null
};

export function setSyncHandlers({ onConflict, onSessionExpired }) {
  Store._onConflict = onConflict;
  Store._onSessionExpired = onSessionExpired;
}

export function initStore(catalogData) {
  Store.baseCatalog = cloneJson(catalogData);
  Store.catalog = cloneJson(catalogData);
  Store.state = createInitialState();
  Store._prevAnswers = cloneJson(Store.state.answers);
}

export async function bootStore(bootData = null) {
  const serverRes = await apiFetchState();
  Store.state = migrateToV8(serverRes.state, Store.baseCatalog);
  Store._serverBaselineState = cloneJson(Store.state);
  Store.serverRevision = Number(serverRes.revision || 1);
  Store.lastSyncedAt = serverRes.updated || '';
  Store.dirty = false;
  Store.offlineUnsynced = false;
  syncCatalogWithState();
  Store._prevAnswers = cloneJson(Store.state.answers);
  applyTheme();

  const journalInit = await initRecoveryJournal({
    bootData: bootData || globalThis.__STUDIO_BOOT__ || {},
    onPeerUpdate: msg => {
      if (msg?.type === 'revision-updated' && Number(msg.revision) > Store.serverRevision) {
        Store.journalStatusText = `Anderer Tab speicherte Rev. ${msg.revision}`;
        notify('save-status');
      }
    },
    onQuotaError: () => {
      Store.recoveryQuotaError = true;
      Store.journalStatusText = 'Browser-Speicherlimit erreicht – bitte manuell sichern!';
      notify('save-status');
    }
  });
  Store.journalStatusText = journalInit.available ? 'Verschlüsselt (IndexedDB)' : 'Fallback-Puffer (kein WebCrypto/IDB)';
  Store.recoveryCandidates = await loadRecoveryCandidates();

  // Check legacy sessionStorage reload buffer bound to installation + account
  try {
    const rawBuf = sessionStorage.getItem(getBufferStorageKey());
    if (rawBuf) {
      const parsed = JSON.parse(rawBuf);
      if (parsed && parsed.state) {
        Store.hasUnsyncedBufferPrompt = true;
        Store.unsyncedBufferConflict = Number(parsed.baseRevision) !== Store.serverRevision;
      }
    }
  } catch { /* ignore */ }
}

export async function syncUpdatedRecoveryKey(key, version) {
  await updateServerRecoveryKey(key, version);
}

export async function flushRecoveryJournalNow(scopeLabel = 'autosave') {
  if (!Store.dirty && !Store.offlineUnsynced) return;
  const res = await persistDeltaEntry({
    baselineState: Store._serverBaselineState || Store.state,
    currentState: Store.state,
    baseRevision: Store.serverRevision,
    mutationSeq: Store._localMutationSeq,
    scopeLabel,
    resumeState: Store.state?.v7?.resumeState
  });
  if (res.ok && !res.empty) {
    Store.journalStatusText = `Lokal verschlüsselt (${new Date().toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit', second: '2-digit' })})`;
    notify('save-status');
  }
  return res;
}

export function saveUnsyncedBuffer() {
  try {
    sessionStorage.setItem(getBufferStorageKey(), JSON.stringify({
      baseRevision: Store.serverRevision,
      savedAt: new Date().toISOString(),
      username: globalThis.__STUDIO_BOOT__?.username || '',
      state: Store.state
    }));
  } catch { /* ignore quota errors cleanly */ }
}

function clearUnsyncedBuffer() {
  try {
    sessionStorage.removeItem(getBufferStorageKey());
  } catch { /* ignore */ }
  Store.hasUnsyncedBufferPrompt = false;
  Store.unsyncedBufferConflict = false;
}

export function getUnsyncedBuffer() {
  try {
    const raw = sessionStorage.getItem(getBufferStorageKey());
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function discardUnsyncedBuffer() {
  clearUnsyncedBuffer();
}

export function subscribe(fn) {
  Store.listeners.add(fn);
  return () => Store.listeners.delete(fn);
}

export function notify(reason = 'render') {
  for (const fn of Store.listeners) fn(reason);
}

export function navigate(area, sub = '') {
  Store.route = { area, sub };
  if (Store.state?.v7?.resumeState) {
    Store.state.v7.resumeState.area = area;
    Store.state.v7.resumeState.sub = sub;
    Store.state.v7.resumeState.updatedAt = new Date().toISOString();
  }
  applyTheme();
  notify('navigate');
  if (typeof window !== 'undefined') window.scrollTo({ top: 0, behavior: 'instant' });
}

export function updateResumeState(patch = {}) {
  if (!Store.state?.v7) return;
  Store.state.v7.resumeState = {
    ...(Store.state.v7.resumeState || {}),
    ...patch,
    area: patch.area || Store.route.area,
    sub: patch.sub !== undefined ? patch.sub : Store.route.sub,
    updatedAt: new Date().toISOString()
  };
}

export function resumeLastTask() {
  const rs = Store.state?.v7?.resumeState || {};
  if (rs.selectedProjectId) Store.ui.selectedProjectId = rs.selectedProjectId;
  if (rs.selectedJobId) Store.ui.selectedJobId = rs.selectedJobId;
  const targetArea = rs.area && rs.area !== 'dashboard' ? rs.area : (Store.state?.v6?.lastMissionKey ? 'discover' : 'discover');
  const targetSub = rs.sub || (targetArea === 'discover' ? 'mission' : targetArea === 'collect' ? 'projects' : '');
  navigate(targetArea, targetSub);
}

export function openCheckpointManager() {
  navigate('workspace', 'backups');
}

export function applyTheme() {
  if (typeof document === 'undefined') return;
  document.documentElement.dataset.theme = Store.state?.v6?.theme || 'system';
}

export function syncCatalogWithState() {
  const base = Store.baseCatalog;
  const s = Store.state;
  const hiddenSet = new Set(s.hiddenOrgs || []);
  const renamedBaseOrgs = base.orgs
    .map(name => ({ original: name, active: s.orgRenames?.[name] || name }))
    .filter(x => !hiddenSet.has(x.original));

  Store.catalog.groups = [...base.groups, ...(s.customGroups || [])];
  Store.catalog.orgs = [
    ...renamedBaseOrgs.map(x => x.active),
    ...(s.customOrgs || [])
  ];
  Store.catalog.orgSlots = [
    ...base.orgs.map((orig, idx) => ({
      index: idx,
      original: orig,
      name: s.orgRenames?.[orig] || orig,
      hidden: hiddenSet.has(orig),
      isBase: true
    })),
    ...(s.customOrgs || []).map((name, i) => ({
      index: base.orgs.length + i,
      original: name,
      name,
      hidden: false,
      isBase: false
    }))
  ];
  Store.catalog.schemas = Object.fromEntries(
    Object.entries(base.schemas).map(([k, fields]) => [
      k,
      [...new Set([...fields, ...(s.customFields?.[k] || [])])]
    ])
  );
}

export function allQuestions() {
  const edits = Store.state.questionEdits || {};
  return [...Store.catalog.questions, ...(Store.state.customQuestions || [])].map(q => ({
    ...q,
    ...(edits[q.id] || {})
  }));
}

export function questionInstances() {
  const slots = Store.catalog.orgSlots || Store.catalog.orgs.map((name, index) => ({ index, name, hidden: false }));
  const visibleSlots = slots.filter(x => !x.hidden);
  return allQuestions().flatMap(q => {
    if (q.group === 'C') {
      return visibleSlots.map(slot => ({
        q,
        key: `${q.id}@${slot.index}`,
        org: slot.name,
        orgIndex: slot.index
      }));
    }
    return [{ q, key: q.id, org: '', orgIndex: 0 }];
  });
}

export function answerStatus(a) {
  return a?.status || 'Nicht begonnen';
}

export function nextSeqId(prefix, existingIds = []) {
  const set = new Set(existingIds);
  let seq = Store.state.v7.seq || 0;
  let id;
  do {
    seq++;
    id = `${prefix}-${String(seq).padStart(4, '0')}`;
  } while (set.has(id));
  Store.state.v7.seq = seq;
  return id;
}

export function nextRegisterId(regType) {
  const prefix = PREFIXES[regType] || 'REC';
  const existing = new Set((Store.state.records[regType] || []).map(r => r.id));
  let n = (Store.state.counters[prefix] || 0) + 1;
  while (existing.has(`${prefix}-${String(n).padStart(3, '0')}`)) n++;
  Store.state.counters[prefix] = n;
  return `${prefix}-${String(n).padStart(3, '0')}`;
}

export function recordUndo(label, undoFn) {
  Store.undoStack.push({ label, undoFn, at: Date.now() });
  if (Store.undoStack.length > 30) Store.undoStack.shift();
}

export function popUndo() {
  const item = Store.undoStack.pop();
  if (!item) return null;
  item.undoFn();
  scheduleSave({ immediate: true, historyReason: `Rückgängig: ${item.label}` });
  notify('undo');
  return item;
}

function trackAnswerRevisions(reason = '') {
  const cur = Store.state.answers || {};
  const prev = Store._prevAnswers || {};
  const keys = new Set([...Object.keys(prev), ...Object.keys(cur)]);
  const changed = [];
  for (const key of keys) {
    const before = prev[key] ?? null;
    const after = cur[key] ?? null;
    if (JSON.stringify(before) !== JSON.stringify(after)) {
      changed.push([key, before, after]);
    }
  }
  if (!changed.length) return;

  const ins = questionInstances();
  for (const [key, before, after] of changed) {
    const last = Store.state.v6.history.at(-1);
    const sameSession =
      !reason &&
      changed.length === 1 &&
      Store._lastRevEntry &&
      Store._lastRevEntry.key === key &&
      Store._lastRevEntry.token === Store._editSessionToken &&
      last?.id === Store._lastRevEntry.id;

    const at = new Date().toISOString();
    if (sameSession) {
      last.after = cloneJson(after);
      last.at = at;
      Store.state.v6.revisions[key] = last.id;
    } else {
      const id = `REV-${String(++Store.state.v6.seq).padStart(6, '0')}`;
      const title = ins.find(x => x.key === key)?.q.title || key;
      const row = {
        id,
        key,
        at,
        title,
        reason: reason || 'Bearbeitung',
        before: cloneJson(before),
        after: cloneJson(after)
      };
      Store.state.v6.history.push(row);
      Store.state.v6.revisions[key] = id;
      Store._lastRevEntry = { key, token: Store._editSessionToken, id };
    }
  }
  Store._prevAnswers = cloneJson(cur);
}

export function endEditSession() {
  Store._editSessionToken++;
  Store._lastRevEntry = null;
}

async function performSingleServerWrite(reason, force = false) {
  const seqAtStart = Store._localMutationSeq;
  trackAnswerRevisions(reason);
  evaluateActivityMilestones(Store.state);
  const snapshot = cloneJson(Store.state);

  Store.saving = true;
  Store.saveError = '';
  notify('save-status');

  try {
    let attempt = 0;
    let res = null;
    while (attempt < 2) {
      try {
        res = await apiPutState(snapshot, {
          expectedRevision: Store.serverRevision,
          force,
          reason: reason || 'autosave'
        });
        break;
      } catch (err) {
        if (err instanceof ApiError && (err.status === 0 || err.status >= 502) && attempt === 0) {
          attempt++;
          await new Promise(r => setTimeout(r, 450));
          continue;
        }
        throw err;
      }
    }

    Store.serverRevision = Number(res.revision);
    Store.lastSyncedAt = res.updated || new Date().toISOString();
    Store._committedMutationSeq = Math.max(Store._committedMutationSeq, seqAtStart);
    Store.dirty = Store._localMutationSeq > Store._committedMutationSeq;
    Store.offlineUnsynced = false;
    Store.saveError = '';
    if (res.state) {
      // Keep hot-history rotation & server-normalized shape aligned without dropping concurrent in-flight edits
      if (Array.isArray(res.state.v6?.history)) Store.state.v6.history = res.state.v6.history;
      if (typeof res.state.v6?.archivedHistoryCount === 'number') Store.state.v6.archivedHistoryCount = res.state.v6.archivedHistoryCount;
    }
    if (!Store.dirty) {
      Store._serverBaselineState = cloneJson(Store.state);
      clearUnsyncedBuffer();
      await clearTabRecoveryEntry();
      Store.recoveryCandidates = await loadRecoveryCandidates();
    }
    broadcastPeerNotice('revision-updated', { revision: Store.serverRevision });
    return res;
  } catch (err) {
    saveUnsyncedBuffer();
    await flushRecoveryJournalNow('save-error');
    if (err instanceof ApiError && err.status === 409) {
      Store.saveError = 'Versionskonflikt · Entscheidung nötig';
      Store._queuedSave = false;
      Store._onConflict?.(err.payload);
      return null;
    }
    if (err instanceof ApiError && err.status === 401) {
      Store.saveError = 'Sitzung abgelaufen · Neu anmelden';
      Store._queuedSave = false;
      Store._onSessionExpired?.();
      return null;
    }
    const isHttpError = err instanceof ApiError && err.status >= 400;
    Store.offlineUnsynced = !isHttpError;
    Store.saveError = err.message || (isHttpError ? `Serverfehler (HTTP ${err.status})` : 'Server nicht erreichbar (Entwurf gepuffert)');
    return null;
  } finally {
    Store.saving = false;
    notify('save-status');
  }
}

export async function flushSave(historyReason = '', { force = false } = {}) {
  if (Store._saveTimer) {
    clearTimeout(Store._saveTimer);
    Store._saveTimer = null;
  }
  if (Store._inFlightSave) {
    Store._queuedSave = true;
    Store._queuedReason = historyReason || Store._queuedReason;
    return Store._inFlightSave;
  }

  Store._inFlightSave = (async () => {
    try {
      const res = await performSingleServerWrite(historyReason, force);
      // If newer edits occurred while saving (and no conflict/auth block), drain once more
      while ((Store._queuedSave || Store._localMutationSeq > Store._committedMutationSeq) && !Store.saveError) {
        const nextReason = Store._queuedReason;
        Store._queuedSave = false;
        Store._queuedReason = '';
        await performSingleServerWrite(nextReason, false);
      }
      return res;
    } finally {
      Store._inFlightSave = null;
    }
  })();

  return Store._inFlightSave;
}

export function scheduleSave({ immediate = false, historyReason = '' } = {}) {
  Store._localMutationSeq++;
  Store.dirty = true;
  if (immediate) {
    saveUnsyncedBuffer();
    flushRecoveryJournalNow(historyReason || 'immediate');
    return flushSave(historyReason);
  }
  if (Store._bufferTimer) clearTimeout(Store._bufferTimer);
  Store._bufferTimer = setTimeout(() => {
    if (Store.dirty) saveUnsyncedBuffer();
  }, 120);
  if (Store._journalTimer) clearTimeout(Store._journalTimer);
  Store._journalTimer = setTimeout(() => {
    if (Store.dirty) flushRecoveryJournalNow(historyReason || 'autosave-delta');
  }, 120);
  if (Store._saveTimer) clearTimeout(Store._saveTimer);
  Store._saveTimer = setTimeout(() => {
    flushSave(historyReason);
  }, 400);
  notify('save-status');
  return Promise.resolve();
}

export function confirmAnswerStep(key) {
  const ans = Store.state.answers[key];
  if (!isAnswered(ans)) return { ok: false, xpAwarded: false };
  if (ans.status === 'Nicht begonnen' || !ans.status) {
    ans.status = 'In Bearbeitung';
  }
  const xpAwarded = awardMilestone(Store.state, `answer:${key}`, XP_RULES.ANSWER, `Antwort ${key}`);
  scheduleSave({ immediate: true });
  return { ok: true, xpAwarded };
}

export function applyServerStateDirectly(newState, revision, updated = '') {
  Store.state = migrateToV8(newState, Store.baseCatalog);
  Store._serverBaselineState = cloneJson(Store.state);
  Store.serverRevision = Number(revision);
  Store.lastSyncedAt = updated || new Date().toISOString();
  Store._localMutationSeq++;
  Store._committedMutationSeq = Store._localMutationSeq;
  Store.dirty = false;
  Store.offlineUnsynced = false;
  Store.saveError = '';
  clearUnsyncedBuffer();
  clearTabRecoveryEntry();
  syncCatalogWithState();
  Store._prevAnswers = cloneJson(Store.state.answers);
  Store._lastRevEntry = null;
  applyTheme();
  notify('full');
}

// Explicit 7-state Storage Indicator (§ 09): NEVER conflates local buffer with server confirmation!
export function getSyncState() {
  const confirmedTime = Store.lastSyncedAt
    ? new Date(Store.lastSyncedAt).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' })
    : '—';

  if (Store.saveError && /Konflikt/i.test(Store.saveError)) {
    return { code: 'conflict', tone: 'danger', label: 'Konflikt vorhanden · Entscheidung nötig', detail: `${Store.saveError} (Server-Stand: Rev. ${Store.serverRevision} · ${confirmedTime})` };
  }
  if (Store.saving) {
    return { code: 'saving', tone: 'info', label: 'Speicherung läuft…', detail: `Übertrage Änderungen auf Server (Basis Rev. ${Store.serverRevision})` };
  }
  if (Store.offlineUnsynced || (typeof navigator !== 'undefined' && navigator.onLine === false)) {
    const jTime = getLastJournalPersistedAt() ? ' · Journal aktiv' : '';
    return { code: 'offline', tone: 'warn', label: `Offline${jTime} · Server-Stand: ${confirmedTime}`, detail: 'Verbindung unterbrochen. Änderungen werden lokal verschlüsselt gesichert, aber sind noch NICHT auf dem Server.' };
  }
  if (Store.saveError) {
    return { code: 'error', tone: 'danger', label: `Speicherung fehlgeschlagen · Letzter Server-Stand: ${confirmedTime}`, detail: Store.saveError };
  }
  if (Store.recoveryQuotaError) {
    return { code: 'error', tone: 'danger', label: 'Lokales Speicherlimit erreicht · Bitte sichern!', detail: 'IndexedDB-Speicher voll. Bitte Notfallstand lokal herunterladen oder auf Server synchronisieren.' };
  }
  if (Store.dirty) {
    const hasIdb = isRecoveryJournalAvailable() && Boolean(getLastJournalPersistedAt());
    return {
      code: hasIdb ? 'local-protected' : 'unsynced',
      tone: 'warn',
      label: hasIdb ? `Lokal gesichert · Server-Stand: Rev. ${Store.serverRevision} (${confirmedTime})` : 'Noch nicht synchronisiert…',
      detail: hasIdb ? 'Änderungen lokal verschlüsselt gepuffert – Synchronisation mit dem Server folgt.' : 'Eingabe im Arbeitsspeicher – Server-Synchronisation läuft gleich.'
    };
  }
  if (Store.hasUnsyncedBufferPrompt || (Store.recoveryCandidates && Store.recoveryCandidates.length > 0)) {
    return { code: 'local-protected', tone: 'warn', label: `Lokaler Notfallstand vorhanden · Server Rev. ${Store.serverRevision} (${confirmedTime})`, detail: 'Aus einer früheren Sitzung oder einem Absturz liegt ein lokaler Notfallstand vor.' };
  }
  return {
    code: 'synced',
    tone: 'ok',
    label: Store.lastSyncedAt ? `Serverseitig gespeichert (Rev. ${Store.serverRevision}) · ${confirmedTime}` : `Serverseitig gespeichert · Rev. ${Store.serverRevision}`,
    detail: `Alle Änderungen sind serverseitig bestätigt (Rev. ${Store.serverRevision}).`
  };
}

export function getStorageBadgeText() {
  return getSyncState().label;
}

export { isAnswered, isUsableAnswer, STATUSES };
