// Career Studio V8 Server-First API Client
// Sole source of truth is the authenticated PHP backend. Handles CSRF, HTTP 409 conflicts,
// HTTP 401 session-expired recovery, and binary multipart / chunked media uploads.

export function getBoot() {
  return globalThis.__STUDIO_BOOT__ || {};
}

export function setCsrfToken(token) {
  if (globalThis.__STUDIO_BOOT__ && token) {
    globalThis.__STUDIO_BOOT__.csrfToken = token;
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

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new ApiError(data.message || data.error || `HTTP ${res.status}`, res.status, data);
  }
  return data;
}

export async function apiFetchState() {
  return requestJson('state', { method: 'GET' });
}

export async function apiPutState(state, { expectedRevision, force = false, reason = 'autosave' } = {}) {
  return requestJson('state', {
    method: 'PUT',
    body: { state, expectedRevision, force, reason }
  });
}

export async function apiLogin(username, password) {
  const res = await requestJson('auth/login', {
    method: 'POST',
    body: { username, password }
  });
  if (res.csrfToken) setCsrfToken(res.csrfToken);
  return res;
}

export async function apiLogout() {
  return requestJson('auth/logout', { method: 'POST', body: {} });
}

export async function apiChangePassword(currentPassword, newPassword) {
  const res = await requestJson('auth/password', {
    method: 'POST',
    body: { currentPassword, newPassword }
  });
  if (res.csrfToken) setCsrfToken(res.csrfToken);
  return res;
}

export async function apiGetRecoveryKey() {
  return requestJson('auth/recovery-key', { method: 'GET' });
}

export async function apiBackupPreflight(segmentBytes = null) {
  return requestJson('backup/preflight', { method: 'GET', params: segmentBytes ? { segmentBytes } : {} });
}

export async function apiCreateSegmentPlan(segmentBytes = null) {
  return requestJson('backup/segment-plan', {
    method: 'POST',
    body: segmentBytes ? { segmentBytes } : {}
  });
}

export async function apiExportPartial(spec, format = 'career') {
  const res = await fetch(apiRoute('backup/export-partial'), {
    method: 'POST',
    credentials: 'same-origin',
    cache: 'no-store',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRF-Token': getBoot().csrfToken || ''
    },
    body: JSON.stringify({ ...spec, format })
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new ApiError(data.message || data.error || `HTTP ${res.status}`, res.status, data);
  }
  return new Uint8Array(await res.arrayBuffer());
}

export async function apiCommitPartialStage({ stageId, expectedRevision, decisions, preserveExistingRights = true, applyResumePosition = false }) {
  return requestJson('backup/commit-partial', {
    method: 'POST',
    body: { stageId, expectedRevision, decisions, preserveExistingRights, applyResumePosition }
  });
}

export async function apiListCheckpoints() {
  return requestJson('checkpoint/list', { method: 'GET' });
}

export async function apiCreateCheckpoint(spec) {
  return requestJson('checkpoint/create', { method: 'POST', body: spec });
}

export async function apiPreviewCheckpointRestore(id) {
  return requestJson('checkpoint/preview-restore', { method: 'POST', body: { id } });
}

export async function apiRestoreCheckpoint(payload) {
  return requestJson('checkpoint/restore', { method: 'POST', body: payload });
}

export async function apiDeleteCheckpoint(id) {
  return requestJson('checkpoint', { method: 'DELETE', params: { id } });
}

export async function apiFetchHistoryArchive(year = '', offset = 0, limit = 100) {
  return requestJson('history/archive', { method: 'GET', params: { year, offset, limit } });
}

export async function apiGetCompat() {
  return requestJson('system/compat', { method: 'GET' });
}

export async function apiListRecovery() {
  return requestJson('backup/recovery-list', { method: 'GET' });
}

export async function apiRestoreRecovery(id, previewOnly = false) {
  return requestJson('backup/recovery-restore', {
    method: 'POST',
    body: { id, previewOnly }
  });
}

export async function apiDeleteMedia(id) {
  return requestJson('media', { method: 'DELETE', params: { id } });
}

export async function apiCancelBackupChunks(uploadId) {
  return requestJson('backup/chunk-cancel', { method: 'POST', body: { uploadId } }).catch(() => {});
}

export async function apiCancelMediaChunks(uploadId) {
  return requestJson('media/chunk-cancel', { method: 'POST', body: { uploadId } }).catch(() => {});
}

export async function apiStageBackupFile(fileOrBlob, filename, onProgress, { signal } = {}) {
  const limits = getBoot().limits || {};
  const singleLimit = Math.max(1024 * 1024, Math.floor((limits.effectiveSingleUploadBytes || 8 * 1024 * 1024) * 0.85));
  const safeName = filename || 'backup.json';

  if (fileOrBlob.size <= singleLimit) {
    const fd = new FormData();
    fd.append('file', fileOrBlob, safeName);
    return requestJson('backup/stage', { method: 'POST', body: fd });
  }

  const chunkSize = limits.recommendedChunkBytes || 512 * 1024;
  const totalChunks = Math.max(1, Math.ceil(fileOrBlob.size / chunkSize));
  const initRes = await requestJson('backup/chunk-init', {
    method: 'POST',
    body: { filename: safeName, totalChunks }
  });
  const uploadId = initRes.uploadId;
  try {
    for (let i = 0; i < totalChunks; i++) {
      if (signal?.aborted) {
        await apiCancelBackupChunks(uploadId);
        throw new Error('Backup-Upload abgebrochen.');
      }
      const start = i * chunkSize;
      const slice = fileOrBlob.slice(start, Math.min(fileOrBlob.size, start + chunkSize));
      const fd = new FormData();
      fd.append('uploadId', uploadId);
      fd.append('index', String(i));
      fd.append('chunk', slice, `part_${i}`);
      await requestJson('backup/chunk-part', { method: 'POST', body: fd });
      onProgress?.(Math.min(95, Math.round(((i + 1) / totalChunks) * 95)));
    }
    const finFd = new FormData();
    finFd.append('uploadId', uploadId);
    const res = await requestJson('backup/chunk-finish', { method: 'POST', body: finFd });
    onProgress?.(100);
    return res;
  } catch (err) {
    await apiCancelBackupChunks(uploadId);
    throw err;
  }
}

export async function apiCommitBackupStage(stageId) {
  return requestJson('backup/commit', { method: 'POST', body: { stageId } });
}

export async function apiCancelBackupStage(stageId) {
  return requestJson('backup/cancel', { method: 'POST', body: { stageId } });
}

export function mediaFileUrl(id, variant = 'original', cacheBust = '') {
  return apiRoute('media/file', { id, variant, v: cacheBust || undefined });
}

// Binary Multipart XHR upload with real progress callback; auto-switches to resumable chunks if > hosting limit
export async function apiUploadMedia({ id, originalFile, thumbBlob, previewBlob, onProgress }) {
  const limits = getBoot().limits || {};
  const singleLimit = Math.max(1024 * 1024, Math.floor((limits.effectiveSingleUploadBytes || 8 * 1024 * 1024) * 0.85));
  const totalBytes = originalFile.size + (thumbBlob?.size || 0) + (previewBlob?.size || 0);

  if (totalBytes <= singleLimit) {
    return uploadMultipartSingle({ id, originalFile, thumbBlob, previewBlob, onProgress });
  }
  return uploadChunked({
    id,
    originalFile,
    thumbBlob,
    previewBlob,
    chunkSize: limits.recommendedChunkBytes || 512 * 1024,
    onProgress
  });
}

function uploadMultipartSingle({ id, originalFile, thumbBlob, previewBlob, onProgress }) {
  return new Promise((resolve, reject) => {
    const fd = new FormData();
    fd.append('id', id);
    fd.append('original', originalFile, originalFile.name || `${id}.bin`);
    if (thumbBlob) fd.append('thumb', thumbBlob, 'thumb.webp');
    if (previewBlob) fd.append('preview', previewBlob, 'preview.webp');

    const xhr = new XMLHttpRequest();
    xhr.open('POST', apiRoute('media/upload'));
    xhr.withCredentials = true;
    xhr.setRequestHeader('X-CSRF-Token', getBoot().csrfToken || '');

    xhr.upload.onprogress = e => {
      if (e.lengthComputable && onProgress) {
        onProgress(Math.round((e.loaded / e.total) * 100));
      }
    };
    xhr.onload = () => {
      let data = {};
      try { data = JSON.parse(xhr.responseText || '{}'); } catch { /* ignore */ }
      if (xhr.status >= 200 && xhr.status < 300) {
        onProgress?.(100);
        resolve(data);
      } else {
        reject(new ApiError(data.error || data.message || `Upload HTTP ${xhr.status}`, xhr.status, data));
      }
    };
    xhr.onerror = () => reject(new ApiError('Netzwerkfehler beim Upload.', 0));
    xhr.send(fd);
  });
}

async function uploadChunked({ id, originalFile, thumbBlob, previewBlob, chunkSize, onProgress }) {
  const totalChunks = Math.max(1, Math.ceil(originalFile.size / chunkSize));
  const initRes = await requestJson('media/chunk-init', {
    method: 'POST',
    body: { id, filename: originalFile.name || `${id}.bin`, totalChunks }
  });
  const uploadId = initRes.uploadId;

  for (let i = 0; i < totalChunks; i++) {
    const start = i * chunkSize;
    const slice = originalFile.slice(start, Math.min(originalFile.size, start + chunkSize));
    const fd = new FormData();
    fd.append('uploadId', uploadId);
    fd.append('index', String(i));
    fd.append('chunk', slice, `part_${i}`);
    await requestJson('media/chunk-part', { method: 'POST', body: fd });
    onProgress?.(Math.min(95, Math.round(((i + 1) / totalChunks) * 95)));
  }

  const finishFd = new FormData();
  finishFd.append('uploadId', uploadId);
  if (thumbBlob) finishFd.append('thumb', thumbBlob, 'thumb.webp');
  if (previewBlob) finishFd.append('preview', previewBlob, 'preview.webp');
  const fin = await requestJson('media/chunk-finish', { method: 'POST', body: finishFd });
  onProgress?.(100);
  return fin;
}

export async function apiUploadThumb(id, thumbBlob) {
  const fd = new FormData();
  fd.append('id', id);
  fd.append('thumb', thumbBlob, 'thumb.webp');
  return requestJson('media/thumb', { method: 'POST', body: fd });
}
