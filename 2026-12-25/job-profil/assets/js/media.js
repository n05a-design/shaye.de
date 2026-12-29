// V8 Server-First Media Pipeline:
// Client-side Canvas thumbnails/previews -> binary multipart/chunked upload to PHP ->
// authenticated mediaFileUrl streams (no local IndexedDB duplication).

import {
  apiDeleteMedia,
  apiUploadMedia,
  apiUploadThumb,
  mediaFileUrl
} from './api.js';
import { bytesToBase64, sha256Hex } from './crypto.js';

export function inferMediaKind(mime = '', filename = '') {
  const lower = filename.toLowerCase();
  if (mime === 'application/pdf' || lower.endsWith('.pdf')) return 'pdf';
  if (mime.startsWith('video/') || /\.(mp4|webm|mov)$/.test(lower)) return 'video';
  return 'image';
}

export function guessCollection(filename = '') {
  const l = filename.toLowerCase();
  if (/logo|brand|ci-|cd-|identity/.test(l)) return 'Branding';
  if (/magazin|editorial|print|brosch|expose|exposé|book/.test(l)) return 'Editorial';
  if (/web|ui|ux|figma|screen|app|wireframe/.test(l)) return 'Webdesign';
  if (/kampagne|campaign|social|ad|plakat|poster/.test(l)) return 'Kampagnen';
  if (/foto|photo|shoot|portrait/.test(l)) return 'Fotografie';
  if (/glide|chess|steps|keyless|produkt|product/.test(l)) return 'Produkte';
  if (/motion|video|reel|3d/.test(l)) return 'Motion & 3D';
  return 'Sonstiges';
}

function canvasToBlob(canvas, mime = 'image/webp', quality = 0.86) {
  return new Promise(resolve => {
    canvas.toBlob(blob => {
      if (blob) {
        resolve(blob);
        return;
      }
      canvas.toBlob(jb => resolve(jb || null), 'image/jpeg', quality);
    }, mime, quality);
  });
}

async function renderScaledImageBlob(fileBlob, maxDim, quality = 0.86) {
  const objUrl = URL.createObjectURL(fileBlob);
  try {
    const img = await new Promise((resolve, reject) => {
      const el = new Image();
      el.onload = () => resolve(el);
      el.onerror = reject;
      el.src = objUrl;
    });
    const w = img.naturalWidth || img.width || 1;
    const h = img.naturalHeight || img.height || 1;
    const scale = Math.min(1, maxDim / Math.max(w, h));
    const tw = Math.max(1, Math.round(w * scale));
    const th = Math.max(1, Math.round(h * scale));
    const canvas = document.createElement('canvas');
    canvas.width = tw;
    canvas.height = th;
    canvas.getContext('2d').drawImage(img, 0, 0, tw, th);
    const blob = await canvasToBlob(canvas, 'image/webp', quality);
    return { blob, width: w, height: h };
  } finally {
    URL.revokeObjectURL(objUrl);
  }
}

async function renderVideoThumbBlob(fileBlob) {
  const objUrl = URL.createObjectURL(fileBlob);
  try {
    const vid = document.createElement('video');
    vid.muted = true;
    vid.playsInline = true;
    vid.preload = 'metadata';
    vid.src = objUrl;
    await new Promise((resolve, reject) => {
      const t = setTimeout(() => reject(new Error('timeout')), 2500);
      vid.onloadeddata = () => { clearTimeout(t); resolve(); };
      vid.onerror = () => { clearTimeout(t); reject(new Error('video')); };
    });
    const w = vid.videoWidth || 640;
    const h = vid.videoHeight || 360;
    const scale = Math.min(1, 440 / Math.max(w, h));
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(w * scale));
    canvas.height = Math.max(1, Math.round(h * scale));
    canvas.getContext('2d').drawImage(vid, 0, 0, canvas.width, canvas.height);
    const blob = await canvasToBlob(canvas, 'image/webp', 0.8);
    return { blob, width: w, height: h };
  } catch {
    return { blob: null, width: 0, height: 0 };
  } finally {
    URL.revokeObjectURL(objUrl);
  }
}

export async function prepareAndUploadMedia({ id, file, existingAssets = [], onProgress }) {
  const buf = await file.arrayBuffer();
  const originalBytes = new Uint8Array(buf);
  const hash = await sha256Hex(originalBytes);
  const duplicate = hash ? existingAssets.find(a => a.hash === hash) : null;
  if (duplicate) {
    return { duplicate };
  }

  const mime = file.type || (file.name.toLowerCase().endsWith('.pdf') ? 'application/pdf' : 'image/png');
  const kind = inferMediaKind(mime, file.name);
  let thumbBlob = null;
  let previewBlob = null;
  let width = 0;
  let height = 0;

  if (kind === 'image') {
    try {
      const thumbRes = await renderScaledImageBlob(file, 440, 0.84);
      thumbBlob = thumbRes.blob;
      width = thumbRes.width;
      height = thumbRes.height;
      if (mime !== 'image/svg+xml' && (Math.max(width, height) > 2000 || originalBytes.length > 1_200_000)) {
        const prevRes = await renderScaledImageBlob(file, 2000, 0.88);
        previewBlob = prevRes.blob;
      } else if (mime === 'image/svg+xml') {
        // Rasterized safe preview for SVG!
        const prevRes = await renderScaledImageBlob(file, 1600, 0.9);
        previewBlob = prevRes.blob;
      }
    } catch {
      // Fallback: server stores original directly
    }
  } else if (kind === 'video') {
    const res = await renderVideoThumbBlob(file);
    thumbBlob = res.blob;
    width = res.width;
    height = res.height;
  }

  const res = await apiUploadMedia({
    id,
    originalFile: file,
    thumbBlob,
    previewBlob,
    onProgress
  });

  return {
    duplicate: null,
    hash,
    mime: res.entry?.mime || mime,
    kind: res.entry?.kind || kind,
    size: res.entry?.size || originalBytes.length,
    width,
    height
  };
}

export async function updateCustomPdfThumbnail(id, imageFile) {
  const res = await renderScaledImageBlob(imageFile, 480, 0.86);
  if (!res.blob) throw new Error('Titelbild konnte nicht verarbeitet werden.');
  await apiUploadThumb(id, res.blob);
}

export async function removeMediaData(id) {
  await apiDeleteMedia(id);
}

export async function getMediaDisplayUrls(asset) {
  if (!asset) return { thumbUrl: '', previewUrl: '', originalUrl: '' };
  const bust = asset.created || '';
  return {
    thumbUrl: asset.kind === 'image' || asset.hasCustomThumb || asset.kind === 'video'
      ? mediaFileUrl(asset.id, 'thumb', bust)
      : '',
    previewUrl: mediaFileUrl(asset.id, 'preview', bust),
    originalUrl: mediaFileUrl(asset.id, 'original', bust)
  };
}

export async function getMediaDataUri(asset, preferPreview = true) {
  if (!asset) return '';
  const variant = asset.kind === 'image'
    ? (preferPreview ? 'preview' : 'original')
    : 'thumb';
  try {
    const res = await fetch(mediaFileUrl(asset.id, variant), { credentials: 'same-origin' });
    if (!res.ok) return '';
    const mime = res.headers.get('Content-Type') || asset.mime || 'image/webp';
    const bytes = new Uint8Array(await res.arrayBuffer());
    return `data:${mime};base64,${bytesToBase64(bytes)}`;
  } catch {
    return '';
  }
}

export function formatBytes(bytes = 0) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}
