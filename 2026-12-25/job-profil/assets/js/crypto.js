// V7 Cryptography module: full compatibility with V5/V6 AES-256-GCM envelopes
// plus binary encryption support for .career.enc archives.

export const PBKDF2_ITERATIONS = 600000;

export function hasWebCrypto() {
  return Boolean(globalThis.crypto && globalThis.crypto.subtle);
}

export function bytesToBase64(bytes) {
  const arr = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  let str = '';
  for (let i = 0; i < arr.length; i += 0x8000) {
    str += String.fromCharCode(...arr.subarray(i, i + 0x8000));
  }
  return btoa(str);
}

export function base64ToBytes(b64) {
  if (typeof b64 !== 'string' || b64.length > 160_000_000) {
    throw new Error('Ungültige Backup-Kodierung.');
  }
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

export async function sha256Hex(bytes) {
  if (!hasWebCrypto()) return '';
  const buf = bytes instanceof Uint8Array ? bytes : new TextEncoder().encode(String(bytes));
  const digest = await crypto.subtle.digest('SHA-256', buf);
  return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('');
}

async function deriveAesKey(passphrase, salt) {
  if (!hasWebCrypto()) {
    throw new Error('Web Crypto ist in diesem Browserkontext nicht verfügbar. Bitte nutze den lokalen Starter (Career-Studio-Start.command) oder Chrome/Edge.');
  }
  const raw = new TextEncoder().encode(passphrase);
  const keyMaterial = await crypto.subtle.importKey('raw', raw, 'PBKDF2', false, ['deriveKey']);
  return crypto.subtle.deriveKey(
    { name: 'PBKDF2', salt, iterations: PBKDF2_ITERATIONS, hash: 'SHA-256' },
    keyMaterial,
    { name: 'AES-GCM', length: 256 },
    false,
    ['encrypt', 'decrypt']
  );
}

export async function encryptBytes(bytes, passphrase, format = 'career-studio-v7-encrypted') {
  if (typeof passphrase !== 'string' || passphrase.length < 12) {
    throw new Error('Die Passphrase muss mindestens 12 Zeichen lang sein.');
  }
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const key = await deriveAesKey(passphrase, salt);
  const cipherBuf = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, bytes);
  return {
    format,
    version: 1,
    kdf: 'PBKDF2-SHA256',
    iterations: PBKDF2_ITERATIONS,
    cipher: 'AES-256-GCM',
    salt: bytesToBase64(salt),
    iv: bytesToBase64(iv),
    data: bytesToBase64(new Uint8Array(cipherBuf))
  };
}

export async function decryptBytes(envelope, passphrase) {
  if (
    !envelope ||
    typeof envelope !== 'object' ||
    envelope.version !== 1 ||
    envelope.kdf !== 'PBKDF2-SHA256' ||
    envelope.iterations !== PBKDF2_ITERATIONS ||
    envelope.cipher !== 'AES-256-GCM'
  ) {
    throw new Error('Verschlüsselungsformat wird nicht unterstützt.');
  }
  const salt = base64ToBytes(envelope.salt);
  const iv = base64ToBytes(envelope.iv);
  const data = base64ToBytes(envelope.data);
  if (salt.length !== 16 || iv.length !== 12 || data.length < 16) {
    throw new Error('Beschädigtes verschlüsseltes Backup.');
  }
  const key = await deriveAesKey(passphrase, salt);
  try {
    const plainBuf = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, data);
    return new Uint8Array(plainBuf);
  } catch {
    throw new Error('Passwort falsch oder Backup beschädigt. Arbeitsstand unverändert.');
  }
}

// V5/V6 compatible JSON text encryption/decryption
export async function wsEncryptText(text, passphrase) {
  return encryptBytes(new TextEncoder().encode(text), passphrase, 'career-studio-encrypted-backup');
}

export async function wsDecryptText(envelope, passphrase) {
  const bytes = await decryptBytes(envelope, passphrase);
  return new TextDecoder().decode(bytes);
}
