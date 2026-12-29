// Encrypted Incremental IndexedDB Recovery Journal (V8.0.5)
// - Persists ONLY unsynced delta patches + resume position (no full state copy on every keystroke)
// - Bound to installationId + username via SHA-256 scope and per-tab tabId
// - Server-held 256-bit recovery key imported non-extractable into memory closure (never stored in Web Storage/IDB!)
// - Supports optional user-passphrase protection on logout when offline/unsynced

import { bytesToBase64, base64ToBytes, decryptBytes, encryptBytes, hasWebCrypto, sha256Hex } from './crypto.js';

const DB_NAME = 'studio_recovery_v1';
const DB_VERSION = 1;
const STORE_DELTAS = 'deltas';

let _dbPromise = null;
let _serverCryptoKey = null;
let _serverKeyVersion = 0;
let _scopeKey = '';
let _installHash = '';
let _accountHash = '';
let _tabId = '';
let _channel = null;
let _onPeerUpdate = null;
let _onQuotaError = null;
let _journalAvailable = false;
let _lastPersistedAt = '';

export function isRecoveryJournalAvailable() {
  return _journalAvailable;
}

export function getLastJournalPersistedAt() {
  return _lastPersistedAt;
}

export function getTabId() {
  if (_tabId) return _tabId;
  try {
    let tid = sessionStorage.getItem('studio-tab-id');
    if (!tid) {
      tid = 'tab_' + Math.random().toString(36).slice(2, 10) + '_' + Date.now().toString(36);
      sessionStorage.setItem('studio-tab-id', tid);
    }
    _tabId = tid;
  } catch {
    _tabId = 'tab_' + Math.random().toString(36).slice(2, 10);
  }
  return _tabId;
}

function openDb() {
  if (typeof indexedDB === 'undefined') {
    return Promise.reject(new Error('IndexedDB nicht verfügbar.'));
  }
  if (_dbPromise) return _dbPromise;
  _dbPromise = new Promise((resolve, reject) => {
    const req = indexedDB.open(DB_NAME, DB_VERSION);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(STORE_DELTAS)) {
        const store = db.createObjectStore(STORE_DELTAS, { keyPath: 'entryKey' });
        store.createIndex('scopeKey', 'scopeKey', { unique: false });
        store.createIndex('status', 'status', { unique: false });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error || new Error('IndexedDB konnte nicht geöffnet werden.'));
  });
  return _dbPromise;
}

function b64ToRawBytes(b64) {
  return base64ToBytes(b64);
}

export async function initRecoveryJournal({ bootData, onPeerUpdate, onQuotaError } = {}) {
  _onPeerUpdate = onPeerUpdate || null;
  _onQuotaError = onQuotaError || null;
  getTabId();

  const installSrc = String(bootData?.installId || bootData?.baseUrl || '/');
  const userSrc = String(bootData?.username || 'anon');
  if (hasWebCrypto()) {
    _installHash = await sha256Hex(installSrc);
    _accountHash = await sha256Hex(userSrc);
  } else {
    _installHash = installSrc;
    _accountHash = userSrc;
  }
  _scopeKey = `${_installHash}:${_accountHash}`;

  // Import server-side key as non-extractable AES-GCM CryptoKey and scrub raw secret from bootData!
  if (hasWebCrypto() && bootData?.recoveryKey) {
    try {
      const rawBytes = b64ToRawBytes(bootData.recoveryKey);
      _serverCryptoKey = await crypto.subtle.importKey(
        'raw',
        rawBytes,
        { name: 'AES-GCM', length: 256 },
        false, // NON-EXTRACTABLE: XSS cannot export key material to disk!
        ['encrypt', 'decrypt']
      );
      _serverKeyVersion = Number(bootData.recoveryKeyVersion || 1);
      delete bootData.recoveryKey;
    } catch {
      _serverCryptoKey = null;
    }
  }

  try {
    await openDb();
    _journalAvailable = Boolean(_serverCryptoKey && hasWebCrypto());
  } catch {
    _journalAvailable = false;
  }

  if (typeof BroadcastChannel !== 'undefined' && _scopeKey) {
    try {
      _channel?.close();
      _channel = new BroadcastChannel(`studio-recovery:${_scopeKey}`);
      _channel.onmessage = ev => {
        const msg = ev.data;
        if (!msg || msg.tabId === getTabId()) return;
        _onPeerUpdate?.(msg);
      };
    } catch { /* ignore BroadcastChannel errors in restricted contexts */ }
  }

  return {
    available: _journalAvailable,
    scopeKey: _scopeKey,
    tabId: getTabId(),
    keyVersion: _serverKeyVersion
  };
}

export async function updateServerRecoveryKey(b64Key, keyVersion) {
  if (!hasWebCrypto() || !b64Key) return;
  const raw = b64ToRawBytes(b64Key);
  _serverCryptoKey = await crypto.subtle.importKey('raw', raw, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
  _serverKeyVersion = Number(keyVersion || _serverKeyVersion || 1);
  _journalAvailable = true;
}

export function broadcastPeerNotice(type, payload = {}) {
  try {
    _channel?.postMessage({ type, tabId: getTabId(), at: new Date().toISOString(), ...payload });
  } catch { /* ignore */ }
}

async function encryptWithServerKey(plainObj) {
  if (!_serverCryptoKey) throw new Error('Kein Recovery-Schlüssel im Speicher.');
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const plainBytes = new TextEncoder().encode(JSON.stringify(plainObj));
  const cipher = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, _serverCryptoKey, plainBytes);
  return {
    keyMode: 'server',
    keyVersion: _serverKeyVersion,
    iv: bytesToBase64(iv),
    ciphertext: bytesToBase64(new Uint8Array(cipher))
  };
}

async function decryptWithServerKey(record) {
  if (!_serverCryptoKey || Number(record.keyVersion) !== _serverKeyVersion) {
    throw new Error('OBSOLETE_KEY_VERSION');
  }
  const iv = base64ToBytes(record.iv);
  const cipher = base64ToBytes(record.ciphertext);
  const plainBuf = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, _serverCryptoKey, cipher);
  return JSON.parse(new TextDecoder().decode(plainBuf));
}

// Compute compact delta between confirmed server baseline and current edited state
export function buildCompactDelta(baselineState, currentState) {
  const delta = {};
  if (!baselineState || !currentState) return delta;

  const baseA = baselineState.answers || {};
  const curA = currentState.answers || {};
  const changedAnswers = {};
  for (const k of new Set([...Object.keys(baseA), ...Object.keys(curA)])) {
    if (JSON.stringify(baseA[k] ?? null) !== JSON.stringify(curA[k] ?? null)) {
      changedAnswers[k] = curA[k] ?? null;
    }
  }
  if (Object.keys(changedAnswers).length) delta.answers = changedAnswers;

  for (const scalar of ['identity', 'review', 'profile', 'game']) {
    if (JSON.stringify(baselineState[scalar] ?? null) !== JSON.stringify(currentState[scalar] ?? null)) {
      delta[scalar] = currentState[scalar];
    }
  }

  // Changed record rows by register + ID
  const baseRec = baselineState.records || {};
  const curRec = currentState.records || {};
  const recDelta = {};
  for (const reg of new Set([...Object.keys(baseRec), ...Object.keys(curRec)])) {
    const bArr = Array.isArray(baseRec[reg]) ? baseRec[reg] : [];
    const cArr = Array.isArray(curRec[reg]) ? curRec[reg] : [];
    if (JSON.stringify(bArr) !== JSON.stringify(cArr)) {
      const bMap = new Map(bArr.map(r => [r.id, r]));
      const cMap = new Map(cArr.map(r => [r.id, r]));
      const upserts = [];
      const deletes = [];
      for (const [id, row] of cMap) {
        if (!bMap.has(id) || JSON.stringify(bMap.get(id)) !== JSON.stringify(row)) {
          upserts.push(row);
        }
      }
      for (const id of bMap.keys()) {
        if (!cMap.has(id)) deletes.push(id);
      }
      if (upserts.length || deletes.length) recDelta[reg] = { upserts, deletes };
    }
  }
  if (Object.keys(recDelta).length) delta.records = recDelta;

  for (const ns of ['v5', 'v6', 'v7']) {
    const bNs = baselineState[ns] || {};
    const cNs = currentState[ns] || {};
    const sub = {};
    for (const k of new Set([...Object.keys(bNs), ...Object.keys(cNs)])) {
      if (k === 'history' || k === 'checkpoints') continue; // tracked server-side
      if (JSON.stringify(bNs[k] ?? null) !== JSON.stringify(cNs[k] ?? null)) {
        sub[k] = cNs[k];
      }
    }
    if (Object.keys(sub).length) delta[ns] = sub;
  }

  return delta;
}

export function applyCompactDeltaToState(baseState, delta) {
  const next = JSON.parse(JSON.stringify(baseState));
  if (!delta || typeof delta !== 'object') return next;

  if (delta.answers) {
    next.answers ??= {};
    for (const [k, v] of Object.entries(delta.answers)) {
      if (v === null) delete next.answers[k];
      else next.answers[k] = JSON.parse(JSON.stringify(v));
    }
  }
  for (const scalar of ['identity', 'review', 'profile', 'game']) {
    if (delta[scalar] && typeof delta[scalar] === 'object') {
      next[scalar] = { ...(next[scalar] || {}), ...JSON.parse(JSON.stringify(delta[scalar])) };
    }
  }
  if (delta.records) {
    next.records ??= {};
    for (const [reg, ops] of Object.entries(delta.records)) {
      const list = Array.isArray(next.records[reg]) ? [...next.records[reg]] : [];
      const delSet = new Set(ops.deletes || []);
      const filtered = list.filter(r => !delSet.has(r.id));
      const idxMap = new Map(filtered.map((r, i) => [r.id, i]));
      for (const u of (ops.upserts || [])) {
        if (idxMap.has(u.id)) filtered[idxMap.get(u.id)] = JSON.parse(JSON.stringify(u));
        else filtered.push(JSON.parse(JSON.stringify(u)));
      }
      next.records[reg] = filtered;
    }
  }
  for (const ns of ['v5', 'v6', 'v7']) {
    if (delta[ns]) {
      next[ns] = { ...(next[ns] || {}), ...JSON.parse(JSON.stringify(delta[ns])) };
    }
  }
  return next;
}

export function summarizeDelta(delta) {
  const ansCount = Object.keys(delta?.answers || {}).length;
  const recCount = Object.values(delta?.records || {}).reduce((acc, o) => acc + (o.upserts?.length || 0) + (o.deletes?.length || 0), 0);
  const parts = [];
  if (ansCount) parts.push(`${ansCount} Antwort(en)`);
  if (recCount) parts.push(`${recCount} Register-/Projektdatensatz`);
  if (delta?.identity) parts.push('Identität');
  if (delta?.v5) parts.push('Stellen/Aussagen');
  if (delta?.v6) parts.push('Werte/Interessen/Position');
  if (delta?.v7) parts.push('Dokumente/Medien');
  return parts.join(', ') || 'Ungesicherte Sitzungsdaten';
}

function idbPut(db, record) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_DELTAS, 'readwrite');
    tx.objectStore(STORE_DELTAS).put(record);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
    tx.onabort = () => reject(tx.error || new Error('IDB Transaction aborted'));
  });
}

function idbDelete(db, entryKey) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_DELTAS, 'readwrite');
    tx.objectStore(STORE_DELTAS).delete(entryKey);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

function idbGetByScope(db, scopeKey) {
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_DELTAS, 'readonly');
    const idx = tx.objectStore(STORE_DELTAS).index('scopeKey');
    const req = idx.getAll(scopeKey);
    req.onsuccess = () => resolve(req.result || []);
    req.onerror = () => reject(req.error);
  });
}

export async function persistDeltaEntry({ baselineState, currentState, baseRevision, mutationSeq, scopeLabel = 'autosave', resumeState = null }) {
  if (!_scopeKey) return { ok: false, reason: 'uninitialized' };
  const delta = buildCompactDelta(baselineState, currentState);
  const hasDelta = Object.keys(delta).length > 0;
  if (!hasDelta) return { ok: true, empty: true };

  if (!_journalAvailable || !_serverCryptoKey) {
    return { ok: false, reason: 'no-crypto-key' };
  }

  const entryKey = `${_scopeKey}:${getTabId()}`;
  const now = new Date().toISOString();
  const payload = {
    schemaVersion: 8,
    baseRevision: Number(baseRevision || 1),
    mutationSeq: Number(mutationSeq || 0),
    scopeLabel,
    updatedAt: now,
    summary: summarizeDelta(delta),
    resumeState: resumeState || currentState?.v7?.resumeState || null,
    delta
  };

  try {
    const enc = await encryptWithServerKey(payload);
    const db = await openDb();
    const record = {
      entryKey,
      scopeKey: _scopeKey,
      tabId: getTabId(),
      status: 'pending',
      keyMode: enc.keyMode,
      keyVersion: enc.keyVersion,
      baseRevision: Number(baseRevision || 1),
      mutationSeq: Number(mutationSeq || 0),
      updatedAt: now,
      iv: enc.iv,
      ciphertext: enc.ciphertext
    };

    try {
      await idbPut(db, record);
    } catch (err) {
      // Handle QuotaExceededError (R14): prune synced entries first, retry once, else warn user explicitly
      if (err?.name === 'QuotaExceededError') {
        const all = await idbGetByScope(db, _scopeKey);
        for (const r of all) {
          if (r.status === 'synced') await idbDelete(db, r.entryKey).catch(() => {});
        }
        try {
          await idbPut(db, record);
        } catch (err2) {
          _onQuotaError?.(err2);
          return { ok: false, quotaExceeded: true, error: err2 };
        }
      } else {
        throw err;
      }
    }

    _lastPersistedAt = now;
    broadcastPeerNotice('pending-delta', { mutationSeq, baseRevision });
    return { ok: true, persistedAt: now, summary: payload.summary };
  } catch (err) {
    return { ok: false, error: err };
  }
}

export async function clearTabRecoveryEntry(tabId = null) {
  if (!_scopeKey) return;
  try {
    const db = await openDb();
    await idbDelete(db, `${_scopeKey}:${tabId || getTabId()}`);
    broadcastPeerNotice('delta-cleared', {});
  } catch { /* ignore */ }
}

export async function clearAllAccountRecoveryEntries() {
  if (!_scopeKey) return;
  try {
    const db = await openDb();
    const rows = await idbGetByScope(db, _scopeKey);
    for (const r of rows) {
      await idbDelete(db, r.entryKey);
    }
  } catch { /* ignore */ }
  _serverCryptoKey = null;
}

export async function protectTabEntryWithPassphrase({ baselineState, currentState, baseRevision, mutationSeq, passphrase, resumeState = null }) {
  const delta = buildCompactDelta(baselineState, currentState);
  const payload = {
    schemaVersion: 8,
    baseRevision: Number(baseRevision || 1),
    mutationSeq: Number(mutationSeq || 0),
    scopeLabel: 'logout-protected',
    updatedAt: new Date().toISOString(),
    summary: summarizeDelta(delta),
    resumeState: resumeState || currentState?.v7?.resumeState || null,
    delta
  };
  const plainBytes = new TextEncoder().encode(JSON.stringify(payload));
  const envelope = await encryptBytes(plainBytes, passphrase, 'studio-recovery-passphrase-v1');
  const db = await openDb();
  const entryKey = `${_scopeKey}:${getTabId()}:locked`;
  await idbPut(db, {
    entryKey,
    scopeKey: _scopeKey,
    tabId: getTabId(),
    status: 'pending',
    keyMode: 'passphrase',
    keyVersion: 0,
    baseRevision: Number(baseRevision || 1),
    mutationSeq: Number(mutationSeq || 0),
    updatedAt: payload.updatedAt,
    envelope
  });
  // Scrub any server-key plaintext/ciphertext entries for this tab and forget RAM key
  await idbDelete(db, `${_scopeKey}:${getTabId()}`).catch(() => {});
  _serverCryptoKey = null;
  return { ok: true, entryKey };
}

export async function unlockPassphraseRecoveryEntry(entryKey, passphrase) {
  const db = await openDb();
  const rows = await idbGetByScope(db, _scopeKey);
  const rec = rows.find(r => r.entryKey === entryKey);
  if (!rec || rec.keyMode !== 'passphrase' || !rec.envelope) {
    throw new Error('Passphrase-geschützter Entwurf nicht gefunden.');
  }
  const plainBytes = await decryptBytes(rec.envelope, passphrase);
  return JSON.parse(new TextDecoder().decode(plainBytes));
}

export async function loadRecoveryCandidates() {
  if (!_scopeKey) return [];
  try {
    const db = await openDb();
    const rows = await idbGetByScope(db, _scopeKey);
    const out = [];
    for (const r of rows) {
      if (r.status !== 'pending') continue;
      if (r.keyMode === 'passphrase') {
        out.push({
          entryKey: r.entryKey,
          tabId: r.tabId,
          keyMode: 'passphrase',
          locked: true,
          obsoleteKey: false,
          baseRevision: r.baseRevision,
          mutationSeq: r.mutationSeq,
          updatedAt: r.updatedAt,
          summary: 'Passphrase-geschützter lokaler Notfallstand'
        });
        continue;
      }
      try {
        const plain = await decryptWithServerKey(r);
        out.push({
          entryKey: r.entryKey,
          tabId: r.tabId,
          keyMode: 'server',
          locked: false,
          obsoleteKey: false,
          baseRevision: plain.baseRevision ?? r.baseRevision,
          mutationSeq: plain.mutationSeq ?? r.mutationSeq,
          updatedAt: plain.updatedAt || r.updatedAt,
          summary: plain.summary || summarizeDelta(plain.delta),
          resumeState: plain.resumeState || null,
          delta: plain.delta
        });
      } catch (err) {
        out.push({
          entryKey: r.entryKey,
          tabId: r.tabId,
          keyMode: r.keyMode || 'server',
          locked: true,
          obsoleteKey: err?.message === 'OBSOLETE_KEY_VERSION' || Number(r.keyVersion) !== _serverKeyVersion,
          baseRevision: r.baseRevision,
          mutationSeq: r.mutationSeq,
          updatedAt: r.updatedAt,
          summary: 'Verschlüsselter Entwurf mit veraltetem Schlüssel (nach Passwortänderung nicht mehr lesbar)'
        });
      }
    }
    out.sort((a, b) => String(b.updatedAt).localeCompare(String(a.updatedAt)));
    return out;
  } catch {
    return [];
  }
}

export async function removeRecoveryEntry(entryKey) {
  try {
    const db = await openDb();
    await idbDelete(db, entryKey);
  } catch { /* ignore */ }
}

export async function forceQuotaSimulationPutForTest() {
  if (!_scopeKey) return;
  const db = await openDb();
  return idbPut(db, { entryKey: `${_scopeKey}:test`, scopeKey: _scopeKey, status: 'pending', updatedAt: new Date().toISOString() });
}
