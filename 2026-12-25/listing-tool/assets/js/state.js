// Listing Desk V2.0.1 Server-First State Store & Central Export Barrier (LD201-006)

import { ApiError, apiDeleteUnreferencedMedia, apiFetchState, apiPutState } from './api.js';
import {
  broadcastPeerNotice,
  clearTabRecoveryEntry,
  initRecoveryJournal,
  isRecoveryJournalAvailable,
  loadRecoveryCandidates,
  persistRecoverySnapshot
} from './recovery.js';

export const Store = {
  state: null,
  serverRevision: 1,
  lastSyncedAt: '',
  route: 'dashboard',
  activeArticleId: '',
  ui: {
    searchQuery: '',
    statusFilter: 'alle',
    dashboardMode: 'cards',
    selectedIds: new Set(),
    editorTab: 'form',
    editorMode: 'full',
    previewMobile: false
  },
  dirty: false,
  saving: false,
  activeUploads: 0,
  uploadFailures: new Set(),
  conflictActive: false,
  saveError: '',
  offlineUnsynced: false,
  recoveryCandidates: [],
  _saveTimer: null,
  _journalTimer: null,
  _inFlightSave: null,
  _localMutationSeq: 0,
  _committedMutationSeq: 0,
  _listeners: new Set(),
  _statusListeners: new Set(),
  _onConflict: null,
  _onSessionExpired: null
};

export function cloneJson(x) {
  return JSON.parse(JSON.stringify(x));
}

export function setSyncHandlers({ onConflict, onSessionExpired }) {
  Store._onConflict = onConflict;
  Store._onSessionExpired = onSessionExpired;
}

export function subscribe(fn) {
  Store._listeners.add(fn);
  return () => Store._listeners.delete(fn);
}

export function subscribeStatus(fn) {
  Store._statusListeners.add(fn);
  return () => Store._statusListeners.delete(fn);
}

export function notifyRender() {
  for (const fn of Store._listeners) fn();
}

export function notifyStatus() {
  for (const fn of Store._statusListeners) fn();
}

export function beginUpload() {
  Store.activeUploads += 1;
  notifyStatus();
}

export function endUpload() {
  Store.activeUploads = Math.max(0, Store.activeUploads - 1);
  notifyStatus();
}

export function applyTheme(theme = null) {
  const t = theme || Store.state?.settings?.theme || 'system';
  document.documentElement.setAttribute('data-theme', t);
}

export function getActiveArticle() {
  const list = Store.state?.articles || [];
  return list.find(a => a.id === Store.activeArticleId) || list[0] || null;
}

export function createArticleRecord({ template = null, quickTitle = '' } = {}) {
  const prof = Store.state?.sellerProfile || {};
  const now = new Date().toISOString();
  const baseFields = {
    title: quickTitle,
    url: '',
    referenceNotes: '',
    brand: '',
    category: '',
    variant: '',
    identifier: '',
    condition: 'Nicht angegeben',
    functionality: 'Nicht angegeben',
    wear: '',
    defects: '',
    history: '',
    features: '',
    specs: '',
    included: '',
    excluded: '',
    documents: '',
    saleType: prof.sellerType || 'Privatverkauf',
    shipping: 'Versand oder Abholung',
    shippingPreset: prof.defaultShippingPreset || 'dhl_paket_2kg',
    shippingCost: '',
    price: '',
    location: prof.location || '',
    saleNotes: prof.defaultShippingNotes || '',
    tone: prof.defaultTone || 'Knackig, sachlich und ansprechend',
    length: prof.defaultLength || 'Kompakt (ca. 60–120 Wörter)',
    notes: '',
    avoid: '',
    gpsrNotes: '',
    includeLegalDisclaimer: Boolean(prof.includeLegalDisclaimer)
  };
  const tplFields = template?.fields || {};
  const tplCatFields = template?.categoryFields || {};
  return {
    id: 'art_' + (crypto.randomUUID ? crypto.randomUUID().replace(/-/g, '').slice(0, 12) : Date.now().toString(36) + Math.random().toString(36).slice(2, 6)),
    createdAt: now,
    updatedAt: now,
    status: 'entwurf',
    categoryGroup: template?.categoryGroup || 'allgemein',
    fields: { ...baseFields, ...tplFields, ...(quickTitle ? { title: quickTitle } : {}) },
    categoryFields: { ...tplCatFields },
    specifics: [],
    outputs: Array.isArray(prof.defaultOutputs) && prof.defaultOutputs.length ? [...prof.defaultOutputs] : ['title', 'description', 'questions'],
    photos: [],
    receipts: [],
    result: {
      ebayTitle: '',
      descriptionPlain: '',
      descriptionHtml: '',
      bulletsText: '',
      kleinanzeigenText: '',
      aiQuestions: '',
      rawAiResponse: '',
      updatedAt: ''
    },
    listing: {
      ebayLiveUrl: '',
      listedAt: '',
      soldAt: '',
      saleOutcome: 'normal',
      askingPriceEur: null,
      soldPriceEur: null,
      shippingChargedEur: null,
      refundedEur: null,
      feesEur: null,
      sellerShippingCostEur: null,
      privateBuyerNote: '',
      trackingNumber: ''
    }
  };
}

export function duplicateArticleRecord(source) {
  const draft = createArticleRecord();
  draft.categoryGroup = source.categoryGroup || draft.categoryGroup;
  for (const key of Object.keys(draft.fields)) {
    if (Object.hasOwn(source.fields, key)) draft.fields[key] = source.fields[key];
  }
  draft.fields.title = (String(source.fields.title || '').trim() || 'Artikel') + ' (Kopie)';
  draft.categoryFields = cloneJson(source.categoryFields ?? {});
  draft.specifics = cloneJson(source.specifics ?? []);
  draft.outputs = cloneJson(source.outputs ?? draft.outputs);
  draft.photos = cloneJson(source.photos ?? []);
  return draft;
}

export function addHistoryEntry(action, articleId = '', summary = '') {
  if (!Store.state) return;
  Store.state.history ??= [];
  Store.state.history.push({
    id: 'h_' + Math.random().toString(36).slice(2, 10),
    at: new Date().toISOString(),
    action,
    articleId,
    summary
  });
  if (Store.state.history.length > 200) {
    Store.state.history = Store.state.history.slice(-200);
  }
}

export async function bootStore(bootData = null) {
  const serverRes = await apiFetchState();
  Store.state = serverRes.state;
  Store.serverRevision = Number(serverRes.revision || 1);
  Store.lastSyncedAt = serverRes.updated || '';
  Store.dirty = false;
  Store.saving = false;
  Store.activeUploads = 0;
  Store.conflictActive = false;
  Store.saveError = '';
  Store.offlineUnsynced = false;
  Store.ui.editorMode = Store.state.settings?.editorMode || 'full';

  const articles = Store.state.articles || [];
  const lastId = Store.state.settings?.lastArticleId || '';
  Store.activeArticleId = articles.some(a => a.id === lastId) ? lastId : (articles[0]?.id || '');

  applyTheme();

  await initRecoveryJournal({
    bootData: bootData || globalThis.__LD2_BOOT__ || {},
    onPeerUpdate: msg => {
      if (msg?.type === 'revision-updated' && Number(msg.revision) > Store.serverRevision) {
        notifyStatus();
      }
    }
  });
  Store.recoveryCandidates = await loadRecoveryCandidates();
  notifyStatus();
}

export function markDirty(reason = 'autosave', { immediate = false } = {}) {
  Store._localMutationSeq += 1;
  Store.dirty = true;
  Store.saveError = '';
  notifyStatus();

  if (isRecoveryJournalAvailable()) {
    clearTimeout(Store._journalTimer);
    Store._journalTimer = setTimeout(() => {
      persistRecoverySnapshot(Store.state, Store.serverRevision);
    }, 350);
  }

  clearTimeout(Store._saveTimer);
  if (immediate) {
    return flushSave(reason);
  }
  Store._saveTimer = setTimeout(() => flushSave(reason), 450);
  return Promise.resolve();
}

export async function flushSave(reason = 'autosave', { force = false, confirmedRevision = null } = {}) {
  if (force && (!Number.isSafeInteger(confirmedRevision) || confirmedRevision < 1)) {
    return { ok: false, error: new Error('Bestätigte Serverrevision fehlt.') };
  }
  clearTimeout(Store._saveTimer);
  Store._saveTimer = null;

  if (!Store.state) return { ok: true };
  const requestedMutation = Store._localMutationSeq;
  while (Store._inFlightSave) {
    const previous = await Store._inFlightSave;
    if (!previous.ok || (!force && Store._committedMutationSeq >= requestedMutation)) {
      return previous;
    }
  }

  const run = async () => {
    const seqAtStart = Store._localMutationSeq;
    Store.saving = true;
    Store.saveError = '';
    notifyStatus();

    try {
      const res = await apiPutState(Store.state, {
        expectedRevision: force ? confirmedRevision : Store.serverRevision,
        force,
        reason
      });
      Store.serverRevision = Number(res.revision);
      Store.lastSyncedAt = res.updated || new Date().toISOString();
      Store._committedMutationSeq = Math.max(Store._committedMutationSeq, seqAtStart);
      Store.offlineUnsynced = false;
      Store.conflictActive = false;
      Store.dirty = Store._localMutationSeq > Store._committedMutationSeq;
      if (!Store.dirty) {
        await clearTabRecoveryEntry();
      }
      broadcastPeerNotice('revision-updated', { revision: Store.serverRevision });
      return { ok: true, revision: Store.serverRevision };
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        Store.conflictActive = true;
        Store.saveError = 'Versionskonflikt erkannt (anderes Gerät/Tab hat gespeichert).';
        Store._onConflict?.(err.payload);
        return { ok: false, conflict: true, payload: err.payload };
      }
      if (err instanceof ApiError && err.status === 401) {
        Store.saveError = 'Sitzung abgelaufen — erneute Anmeldung erforderlich.';
        Store._onSessionExpired?.();
        return { ok: false, sessionExpired: true };
      }
      Store.offlineUnsynced = true;
      Store.saveError = err.message || 'Server nicht erreichbar';
      if (isRecoveryJournalAvailable()) {
        await persistRecoverySnapshot(Store.state, Store.serverRevision);
      }
      return { ok: false, error: err };
    } finally {
      Store.saving = false;
      Store._inFlightSave = null;
      notifyStatus();
    }
  };

  Store._inFlightSave = run();
  return Store._inFlightSave;
}

export async function applyLocalRecovery(payload) {
  if (!payload?.state || payload.baseRevision !== Store.serverRevision
      || Store.dirty || Store.saving || Store.activeUploads > 0 || Store.conflictActive) {
    throw new Error('Der lokale Stand passt nicht zur aktuellen Serverrevision. Bitte als Notfall-JSON sichern und im Import prüfen.');
  }
  Store.saving = true;
  notifyStatus();
  try {
    const result = await apiPutState(payload.state, {
      expectedRevision: payload.baseRevision,
      reason: 'restore'
    });
    Store.state = payload.state;
    Store.serverRevision = result.revision;
    Store.lastSyncedAt = result.updated || new Date().toISOString();
    Store.offlineUnsynced = false;
    broadcastPeerNotice('revision-updated', { revision: result.revision });
  } finally {
    Store.saving = false;
    notifyStatus();
  }
}

/**
 * Central Export & Sync Barrier (LD201-006):
 * Guarantees no active media upload, no pending dirty state, no unresolved 409 conflict,
 * and a confirmed consistent serverRevision before any export runs.
 */
export async function ensureExportReady(reason = 'pre-export-sync') {
  if (Store.activeUploads > 0) {
    throw new Error('Bitte warten: Es laufen noch Medien-Uploads.');
  }
  if (Store.uploadFailures.size) {
    throw new Error('Export blockiert: Fehlgeschlagene Foto-Uploads zuerst wiederholen oder ausdrücklich verwerfen.');
  }
  if (Store.conflictActive) {
    throw new Error('Export blockiert: Bitte zuerst den Versionskonflikt (HTTP 409) lösen.');
  }
  if (Store._inFlightSave) {
    const res = await Store._inFlightSave;
    if (!res?.ok) {
      throw new Error(Store.saveError || 'Export blockiert: Speichervorgang nicht abgeschlossen.');
    }
  }
  if (Store.dirty) {
    const res = await flushSave(reason);
    if (!res?.ok) {
      throw new Error(Store.saveError || 'Export blockiert: Änderungen konnten nicht auf dem Server gespeichert werden.');
    }
  }
  if (Store.dirty || Store.saving || Store.activeUploads > 0 || Store.conflictActive || Store.saveError) {
    throw new Error(Store.saveError || 'Export blockiert: Arbeitsstand ist noch nicht vollständig synchronisiert.');
  }
  return { ok: true, revision: Store.serverRevision };
}

export async function removeMediaReferenceIfUnused(mediaId) {
  if (!mediaId) return;
  try {
    await apiDeleteUnreferencedMedia(mediaId);
  } catch { /* retention protects referenced media */ }
}
