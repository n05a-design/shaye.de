// Listing Desk V2.0.1 Server-First API Client

export function getBoot() {
  return globalThis.__LD2_BOOT__ || {};
}

export function setCsrfToken(token) {
  if (globalThis.__LD2_BOOT__ && token) {
    globalThis.__LD2_BOOT__.csrfToken = token;
  }
}

export function apiRoute(route, params = {}) {
  const base = getBoot().apiUrl || 'api/index.php';
  const url = new URL(base, window.location.href);
  url.searchParams.set('route', route);
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== null && v !== '') {
      url.searchParams.set(k, String(v));
    }
  }
  return url.toString();
}

export class ApiError extends Error {
  constructor(message, status, payload = {}) {
    super(message);
    this.status = status;
    this.payload = payload;
  }
}

async function requestJson(route, { method = 'GET', body = null, params = {} } = {}) {
  const headers = {};
  if (method !== 'GET') {
    headers['X-CSRF-Token'] = getBoot().csrfToken || '';
  }
  let payload = body;
  if (body !== null && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
    payload = JSON.stringify(body);
  }

  let res;
  try {
    res = await fetch(apiRoute(route, params), {
      method,
      headers,
      credentials: 'same-origin',
      cache: 'no-store',
      body: method === 'GET' ? undefined : payload
    });
  } catch {
    throw new ApiError('Server nicht erreichbar (Verbindung unterbrochen).', 0);
  }

  const isJson = /^application\/json(?:\s*;|$)/i.test(res.headers.get('content-type') || '');
  const data = isJson ? await res.json().catch(() => null) : null;
  if (!res.ok) {
    throw new ApiError(data?.message || data?.error || `HTTP ${res.status}`, res.status, data);
  }
  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    throw new ApiError('Ungültige Serverantwort. Der Vorgang wurde nicht bestätigt.', res.status);
  }
  return data;
}

async function requestBlob(route, { method = 'GET', body = null, params = {} } = {}) {
  const headers = {};
  if (method !== 'GET') {
    headers['X-CSRF-Token'] = getBoot().csrfToken || '';
  }
  let payload = body;
  if (body !== null && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
    payload = JSON.stringify(body);
  }
  const res = await fetch(apiRoute(route, params), {
    method,
    headers,
    credentials: 'same-origin',
    cache: 'no-store',
    body: method === 'GET' ? undefined : payload
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new ApiError(data.message || data.error || `HTTP ${res.status}`, res.status, data);
  }
  const type = (res.headers.get('content-type') || '').split(';')[0].trim().toLowerCase();
  const expected = route.endsWith('-zip') || route === 'backup/export-pack' ? 'application/zip'
    : route === 'export/article-dossier' ? 'text/html'
    : route === 'backup/export-json' ? 'application/json' : null;
  if (expected && type !== expected || route === 'media/file' && !/^(image\/(jpeg|png|gif|webp)|application\/pdf)$/.test(type)) {
    throw new ApiError('Unerwarteter Dateityp vom Server. Download abgebrochen.', res.status);
  }
  const bytes = new Uint8Array(await res.arrayBuffer());
  if (!bytes.length || (expected === 'application/zip' && !(bytes[0] === 80 && bytes[1] === 75 && bytes[2] === 3 && bytes[3] === 4))) {
    throw new ApiError('Ungültiger oder leerer Download.', res.status);
  }
  return bytes;
}

export async function apiFetchState() {
  const result = await requestJson('state');
  if (!Number.isSafeInteger(result.revision) || result.revision < 1 || !Array.isArray(result.state?.articles)) {
    throw new ApiError('Ungültiger Server-Arbeitsstand.', 200);
  }
  return result;
}

export async function apiPutState(state, { expectedRevision, force = false, reason = 'autosave' } = {}) {
  const result = await requestJson('state', {
    method: 'PUT',
    body: { state, expectedRevision, force, reason }
  });
  if (result.ok !== true || !Number.isSafeInteger(result.revision) || result.revision <= expectedRevision) {
    throw new ApiError('Der Server hat keine gültige neue Speicherrevision bestätigt.', 200);
  }
  return result;
}

export async function apiLogin(username, password) {
  const res = await requestJson('auth/login', { method: 'POST', body: { username, password } });
  if (res.csrfToken) setCsrfToken(res.csrfToken);
  return res;
}

export async function apiLogout() {
  const result = await requestJson('auth/logout', { method: 'POST', body: {} });
  if (result.ok !== true) throw new ApiError('Abmeldung nicht bestätigt.', 200);
  return result;
}

export async function apiChangePassword(currentPassword, newPassword) {
  const res = await requestJson('auth/password', { method: 'POST', body: { currentPassword, newPassword } });
  if (res.csrfToken) setCsrfToken(res.csrfToken);
  return res;
}

export function apiGetRecoveryKey() {
  return requestJson('auth/recovery-key');
}

export async function apiUploadMedia(id, origBlob, filename, role = 'photo', thumbBlob = null) {
  const limits = getBoot().limits || {};
  const chunkSize = limits.recommendedChunkBytes || 1024 * 1024;
  const maxDirect = limits.effectiveSingleUploadBytes || 2 * 1024 * 1024;

  if (origBlob.size <= maxDirect * 0.8) {
    const fd = new FormData();
    fd.append('id', id);
    fd.append('role', role);
    fd.append('original', origBlob, filename);
    if (thumbBlob) fd.append('thumb', thumbBlob, 'thumb.jpg');
    return requestJson('media/upload', { method: 'POST', body: fd });
  }

  const totalChunks = Math.ceil(origBlob.size / chunkSize);
  const init = await requestJson('media/chunk-init', {
    method: 'POST',
    body: { id, role, filename, totalChunks }
  });
  try {
    for (let i = 0; i < totalChunks; i++) {
      const slice = origBlob.slice(i * chunkSize, (i + 1) * chunkSize);
      const fd = new FormData();
      fd.append('uploadId', init.uploadId);
      fd.append('index', String(i));
      fd.append('chunk', slice, `part_${i}`);
      await requestJson('media/chunk-part', { method: 'POST', body: fd });
    }
    const commitFd = new FormData();
    commitFd.append('uploadId', init.uploadId);
    if (thumbBlob) commitFd.append('thumb', thumbBlob, 'thumb.jpg');
    return await requestJson('media/chunk-commit', { method: 'POST', body: commitFd });
  } catch (err) {
    await requestJson('media/chunk-cancel', { method: 'POST', body: { uploadId: init.uploadId } }).catch(() => {});
    throw err;
  }
}

export async function apiFetchMediaBlob(mediaId, variant = 'orig') {
  const bytes = await requestBlob('media/file', { params: { id: mediaId, variant } });
  return new Blob([bytes]);
}

export function apiDeleteUnreferencedMedia(mediaId) {
  return requestJson('media/file', { method: 'DELETE', params: { id: mediaId } });
}

export function apiMediaIntegrity() {
  return requestJson('media/integrity');
}

export function apiRunMediaGc() {
  return requestJson('media/gc', { method: 'POST', body: {} });
}

// Lightweight server-side ZIP/Dossier exports (zero Base64 bounce!)
export function apiExportArticleZip({ articleId, expectedRevision, photosOnly = false }) {
  return requestBlob('export/article-zip', {
    method: 'POST',
    body: { articleId, expectedRevision, photosOnly }
  });
}

export async function apiExportArticlePrompt(articleId, expectedRevision) {
  const result = await requestJson('export/article-prompt', { params: { id: articleId, expectedRevision } });
  if (result.ok !== true || result.revision !== expectedRevision || typeof result.prompt !== 'string') {
    throw new ApiError('Ungültige Prompt-Bestätigung.', 200);
  }
  return result.prompt;
}

export function apiExportArticleDossier(articleId, expectedRevision) {
  return requestBlob('export/article-dossier', {
    method: 'GET',
    params: { id: articleId, expectedRevision }
  });
}

export function apiExportBatchZip({ articleIds, expectedRevision }) {
  return requestBlob('export/batch-zip', {
    method: 'POST',
    body: { articleIds, expectedRevision }
  });
}

export function apiBackupPreflight() {
  return requestJson('backup/preflight');
}

export function apiDownloadFullPack() {
  return requestBlob('backup/export-pack');
}

export function apiDownloadBackupJson() {
  return requestBlob('backup/export-json');
}

export async function apiStageBackupFile(file) {
  const limits = getBoot().limits || {};
  const chunkSize = limits.recommendedChunkBytes || 1024 * 1024;
  const maxDirect = limits.effectiveSingleUploadBytes || 2 * 1024 * 1024;

  if (file.size <= maxDirect * 0.8) {
    const fd = new FormData();
    fd.append('file', file, file.name);
    return requestJson('backup/stage', { method: 'POST', body: fd });
  }

  const totalChunks = Math.ceil(file.size / chunkSize);
  const init = await requestJson('backup/chunk-init', {
    method: 'POST',
    body: { filename: file.name, totalChunks }
  });
  try {
    for (let i = 0; i < totalChunks; i++) {
      const slice = file.slice(i * chunkSize, (i + 1) * chunkSize);
      const fd = new FormData();
      fd.append('uploadId', init.uploadId);
      fd.append('index', String(i));
      fd.append('chunk', slice, `part_${i}`);
      await requestJson('backup/chunk-part', { method: 'POST', body: fd });
    }
    return await requestJson('backup/chunk-stage', { method: 'POST', body: { uploadId: init.uploadId } });
  } catch (err) {
    await requestJson('backup/chunk-cancel', { method: 'POST', body: { uploadId: init.uploadId } }).catch(() => {});
    throw err;
  }
}

export function apiCommitBackupStage(stageId, mode = 'merge') {
  return requestJson('backup/commit', { method: 'POST', body: { stageId, mode } });
}

export function apiListRecoveryPoints() {
  return requestJson('recovery/list');
}

export function apiRestoreRecoveryPoint(id, expectedRevision) {
  return requestJson('recovery/restore', { method: 'POST', body: { id, expectedRevision } });
}

export function apiListCheckpoints() {
  return requestJson('checkpoints/list');
}

export function apiCreateCheckpoint(label) {
  return requestJson('checkpoints/create', { method: 'POST', body: { label } });
}

export function apiRestoreCheckpoint(id, expectedRevision) {
  return requestJson('checkpoints/restore', { method: 'POST', body: { id, expectedRevision } });
}

export function apiDeleteCheckpoint(id) {
  return requestJson('checkpoints/delete', { method: 'DELETE', params: { id } });
}

export function apiSystemDiagnostics() {
  return requestJson('system/diagnostics');
}

export function downloadBytes(data, filename, mimeType = 'application/octet-stream') {
  const blob = data instanceof Blob ? data : new Blob([data], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
