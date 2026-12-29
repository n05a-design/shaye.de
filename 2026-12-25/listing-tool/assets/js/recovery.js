// Encrypted Incremental IndexedDB Recovery Journal for Listing Desk V2
// Server-held 256-bit recovery key imported non-extractable into memory closure.

import { base64ToBytes, bytesToBase64, decryptBytes, encryptBytes, hasWebCrypto, sha256Hex } from './crypto.js';

const DB_NAME = 'listing_desk_recovery_v2';
const DB_VERSION = 1;
const STORE_DELTAS = 'deltas';

let _dbPromise = null;
let _serverCryptoKey = null;
let _serverKeyVersion = 0;
let _scopeKey = '';
let _tabId = '';
let _channel = null;
let _onPeerUpdate = null;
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
    let tid = sessionStorage.getItem('ld2-tab-id');
    if (!tid) {
      tid = 'tab_' + Math.random().toString(36).slice(2, 10) + '_' + Date.now().toString(36);
      sessionStorage.setItem('ld2-tab-id', tid);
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
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error || new Error('IndexedDB Fehler.'));
  });
  return _dbPromise;
}

export async function initRecoveryJournal({ bootData, onPeerUpdate } = {}) {
  _onPeerUpdate = onPeerUpdate || null;
  getTabId();

  const installSrc = String(bootData?.installId || bootData?.baseUrl || '/');
  const userSrc = String(bootData?.username || 'anon');
  if (hasWebCrypto()) {
    const ih = await sha256Hex(installSrc);
    const ah = await sha256Hex(userSrc);
    _scopeKey = `${ih}:${ah}`;
  } else {
    _scopeKey = `${installSrc}:${userSrc}`;
  }

  if (hasWebCrypto() && bootData?.recoveryKey) {
    try {
      const rawBytes = base64ToBytes(bootData.recoveryKey);
      _serverCryptoKey = await crypto.subtle.importKey(
        'raw',
        rawBytes,
        { name: 'AES-GCM', length: 256 },
        false,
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
      _channel = new BroadcastChannel(`listing-desk-recovery:${_scopeKey}`);
      _channel.onmessage = ev => {
        const msg = ev.data;
        if (!msg || msg.tabId === getTabId()) return;
        _onPeerUpdate?.(msg);
      };
    } catch { /* ignore */ }
  }

  return { available: _journalAvailable, scopeKey: _scopeKey, tabId: getTabId() };
}

export async function updateServerRecoveryKey(b64Key, keyVersion) {
  if (!hasWebCrypto() || !b64Key) return;
  const raw = base64ToBytes(b64Key);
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

async function decryptWithServerKey(rec) {
  if (!_serverCryptoKey || Number(rec.keyVersion) !== _serverKeyVersion) {
    throw new Error('OBSOLETE_KEY_VERSION');
  }
  const iv = base64ToBytes(rec.iv);
  const cipher = base64ToBytes(rec.ciphertext);
  const plainBuf = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, _serverCryptoKey, cipher);
  return JSON.parse(new TextDecoder().decode(plainBuf));
}

export async function persistRecoverySnapshot(state, baseRevision) {
  if (!_journalAvailable || !_scopeKey) return false;
  try {
    const db = await openDb();
    const enc = await encryptWithServerKey({ state, baseRevision });
    const entry = {
      entryKey: `${_scopeKey}:${getTabId()}`,
      scopeKey: _scopeKey,
      tabId: getTabId(),
      updatedAt: new Date().toISOString(),
      ...enc
    };
    await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_DELTAS, 'readwrite');
      tx.objectStore(STORE_DELTAS).put(entry);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
    _lastPersistedAt = entry.updatedAt;
    return true;
  } catch {
    return false;
  }
}

export async function persistPassphraseProtectedSnapshot(state, baseRevision, passphrase) {
  const db = await openDb();
  const bytes = new TextEncoder().encode(JSON.stringify({ state, baseRevision }));
  const env = await encryptBytes(bytes, passphrase, 'listing-desk-recovery-passphrase');
  const entry = {
    entryKey: `${_scopeKey}:${getTabId()}`,
    scopeKey: _scopeKey,
    tabId: getTabId(),
    updatedAt: new Date().toISOString(),
    keyMode: 'passphrase',
    envelope: env
  };
  await new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_DELTAS, 'readwrite');
    tx.objectStore(STORE_DELTAS).put(entry);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
  return true;
}

export async function loadRecoveryCandidates() {
  if (!_scopeKey) return [];
  try {
    const db = await openDb();
    const rows = await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_DELTAS, 'readonly');
      const idx = tx.objectStore(STORE_DELTAS).index('scopeKey');
      const req = idx.getAll(_scopeKey);
      req.onsuccess = () => resolve(req.result || []);
      req.onerror = () => reject(req.error);
    });
    const out = [];
    for (const r of rows) {
      if (r.keyMode === 'passphrase') {
        out.push({ entryKey: r.entryKey, keyMode: 'passphrase', updatedAt: r.updatedAt, envelope: r.envelope, payload: null });
      } else {
        try {
          const payload = await decryptWithServerKey(r);
          out.push({ entryKey: r.entryKey, keyMode: 'server', updatedAt: r.updatedAt, payload });
        } catch {
          out.push({ entryKey: r.entryKey, keyMode: 'obsolete', updatedAt: r.updatedAt, payload: null });
        }
      }
    }
    return out;
  } catch {
    return [];
  }
}

export async function unlockPassphraseCandidate(cand, passphrase) {
  const bytes = await decryptBytes(cand.envelope, passphrase);
  return JSON.parse(new TextDecoder().decode(bytes));
}

export async function clearTabRecoveryEntry(entryKey = null) {
  if (!_scopeKey) return;
  try {
    const db = await openDb();
    const target = entryKey || `${_scopeKey}:${getTabId()}`;
    await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_DELTAS, 'readwrite');
      tx.objectStore(STORE_DELTAS).delete(target);
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
    });
  } catch { /* ignore */ }
}
