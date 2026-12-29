// Listing Desk V2.0.1 Media Pipeline (EXIF-stripping Canvas compression, Thumbnails, Receipts, HEIC guidance, Upload Barrier)

import { apiFetchMediaBlob, apiRoute, apiUploadMedia } from './api.js';
import { beginUpload, endUpload } from './state.js';

const _objectUrlCache = new Map();
const _inflight = new Map();

export function mediaDirectUrl(mediaId, variant = 'orig') {
  return apiRoute('media/file', { id: mediaId, variant });
}

export async function getMediaObjectUrl(mediaId, variant = 'orig') {
  const key = `${mediaId}:${variant}`;
  if (_objectUrlCache.has(key)) return _objectUrlCache.get(key);
  if (_inflight.has(key)) return _inflight.get(key);

  const p = apiFetchMediaBlob(mediaId, variant)
    .then(blob => {
      const url = URL.createObjectURL(blob);
      _objectUrlCache.set(key, url);
      _inflight.delete(key);
      return url;
    })
    .catch(err => {
      _inflight.delete(key);
      throw err;
    });
  _inflight.set(key, p);
  return p;
}

function loadImageFromFile(file) {
  return new Promise((resolve, reject) => {
    const isHeic = /\.(heic|heif)$/i.test(file.name) || /image\/hei[cf]/i.test(file.type || '');
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      URL.revokeObjectURL(url);
      resolve(img);
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      if (isHeic) {
        reject(new Error(`${file.name}: HEIC/HEIF wird von diesem Browser nicht direkt dekodiert. Bitte unter iOS „Maximale Kompatibilität“ (JPEG) nutzen oder über Safari hochladen.`));
      } else {
        reject(new Error(`${file.name}: Bildformat im Browser nicht lesbar (unterstützt: JPEG, PNG, WebP, GIF).`));
      }
    };
    img.src = url;
  });
}

function canvasToJpegBlob(img, maxSide, quality) {
  const ow = img.naturalWidth || img.width || 1;
  const oh = img.naturalHeight || img.height || 1;
  const scale = Math.min(1, maxSide / Math.max(ow, oh));
  const w = Math.max(1, Math.round(ow * scale));
  const h = Math.max(1, Math.round(oh * scale));
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, w, h);
  ctx.drawImage(img, 0, 0, w, h);
  return new Promise((resolve, reject) => {
    canvas.toBlob(blob => {
      if (!blob) reject(new Error('JPEG-Komprimierung fehlgeschlagen.'));
      else resolve({ blob, width: w, height: h, origWidth: ow, origHeight: oh });
    }, 'image/jpeg', quality);
  });
}

/**
 * Strips EXIF/GPS metadata by re-encoding via Canvas, generates max-1800px eBay JPEG + 420px thumbnail,
 * and uploads to the authenticated server while holding the central upload barrier.
 */
export async function processAndUploadPhoto(file, isFirstPhoto = false) {
  if (file.size > 32 * 1024 * 1024) {
    throw new Error(`${file.name}: überschreitet das 32-MB-Limit.`);
  }
  beginUpload();
  try {
    const img = await loadImageFromFile(file);
    const main = await canvasToJpegBlob(img, 1800, 0.88);
    const thumb = await canvasToJpegBlob(img, 420, 0.78);

    const mediaId = 'med_' + (crypto.randomUUID ? crypto.randomUUID().replace(/-/g, '').slice(0, 16) : Date.now().toString(36) + Math.random().toString(36).slice(2, 8));
    const cleanName = file.name.replace(/\.[^.]+$/, '') + '.jpg';
    const res = await apiUploadMedia(mediaId, main.blob, cleanName, 'photo', thumb.blob);
    const finalMediaId = res.entry?.id || mediaId;

    if (!_objectUrlCache.has(`${finalMediaId}:thumb`)) {
      _objectUrlCache.set(`${finalMediaId}:thumb`, URL.createObjectURL(thumb.blob));
    }
    if (!_objectUrlCache.has(`${finalMediaId}:orig`)) {
      _objectUrlCache.set(`${finalMediaId}:orig`, URL.createObjectURL(main.blob));
    }

    return {
      photo: {
        id: 'ph_' + Math.random().toString(36).slice(2, 10),
        mediaId: finalMediaId,
        name: file.name,
        note: '',
        tag: isFirstPhoto ? 'Titelbild' : 'Sonstiges',
        isCover: isFirstPhoto,
        piiChecked: false,
        width: main.width,
        height: main.height,
        origWidth: main.origWidth,
        origHeight: main.origHeight,
        bytes: main.blob.size,
        addedAt: new Date().toISOString()
      },
      deduplicated: Boolean(res.entry?.deduplicated),
      lowResolution: Math.max(main.origWidth, main.origHeight) < 500,
      noZoomHint: Math.max(main.origWidth, main.origHeight) < 1600
    };
  } finally {
    endUpload();
  }
}

export async function uploadPrivateReceipt(file) {
  if (file.size > 32 * 1024 * 1024) {
    throw new Error(`${file.name}: überschreitet das 32-MB-Limit.`);
  }
  beginUpload();
  try {
    const mediaId = 'rec_' + (crypto.randomUUID ? crypto.randomUUID().replace(/-/g, '').slice(0, 16) : Date.now().toString(36) + Math.random().toString(36).slice(2, 8));
    const res = await apiUploadMedia(mediaId, file, file.name, 'receipt', null);
    const entry = res.entry || {};
    return {
      id: 'rc_' + Math.random().toString(36).slice(2, 10),
      mediaId: entry.id || mediaId,
      name: file.name,
      note: '',
      mime: entry.mime || file.type || 'application/pdf',
      bytes: entry.size || file.size,
      addedAt: new Date().toISOString()
    };
  } finally {
    endUpload();
  }
}
