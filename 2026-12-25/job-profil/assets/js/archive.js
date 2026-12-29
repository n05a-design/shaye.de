// Pure-JS PKZIP (STORE, UTF-8 filenames, CRC-32) + .career portable archive builder/reader.
// 100% compatible with macOS Finder, unzip, Windows Explorer, and Python zipfile.

import { sha256Hex } from './crypto.js';

const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    }
    table[n] = c >>> 0;
  }
  return table;
})();

export function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) {
    c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function dosDateTime(date = new Date()) {
  const year = Math.max(1980, date.getFullYear());
  const dosTime = ((date.getHours() & 0x1f) << 11) | ((date.getMinutes() & 0x3f) << 5) | ((date.getSeconds() >> 1) & 0x1f);
  const dosDate = (((year - 1980) & 0x7f) << 9) | (((date.getMonth() + 1) & 0x0f) << 5) | (date.getDate() & 0x1f);
  return { dosTime, dosDate };
}

export function createZip(entries) {
  const encoder = new TextEncoder();
  const { dosTime, dosDate } = dosDateTime();
  const localParts = [];
  const centralParts = [];
  let offset = 0;

  for (const entry of entries) {
    const nameBytes = encoder.encode(entry.name);
    const dataBytes = entry.data instanceof Uint8Array ? entry.data : encoder.encode(String(entry.data));
    const crc = crc32(dataBytes);
    const size = dataBytes.length;

    const lfh = new Uint8Array(30 + nameBytes.length);
    const lv = new DataView(lfh.buffer);
    lv.setUint32(0, 0x04034b50, true); // Local file header signature
    lv.setUint16(4, 20, true); // Version needed
    lv.setUint16(6, 0x0800, true); // UTF-8 filename flag
    lv.setUint16(8, 0, true); // Compression method: STORE
    lv.setUint16(10, dosTime, true);
    lv.setUint16(12, dosDate, true);
    lv.setUint32(14, crc, true);
    lv.setUint32(18, size, true);
    lv.setUint32(22, size, true);
    lv.setUint16(26, nameBytes.length, true);
    lv.setUint16(28, 0, true);
    lfh.set(nameBytes, 30);

    const cdh = new Uint8Array(46 + nameBytes.length);
    const cv = new DataView(cdh.buffer);
    cv.setUint32(0, 0x02014b50, true); // Central directory signature
    cv.setUint16(4, 20, true);
    cv.setUint16(6, 20, true);
    cv.setUint16(8, 0x0800, true); // UTF-8
    cv.setUint16(10, 0, true); // STORE
    cv.setUint16(12, dosTime, true);
    cv.setUint16(14, dosDate, true);
    cv.setUint32(16, crc, true);
    cv.setUint32(20, size, true);
    cv.setUint32(24, size, true);
    cv.setUint16(28, nameBytes.length, true);
    cv.setUint16(30, 0, true);
    cv.setUint16(32, 0, true);
    cv.setUint16(34, 0, true);
    cv.setUint16(36, 0, true);
    cv.setUint32(38, 0, true);
    cv.setUint32(42, offset, true);
    cdh.set(nameBytes, 46);

    localParts.push(lfh, dataBytes);
    centralParts.push(cdh);
    offset += lfh.length + dataBytes.length;
  }

  const centralSize = centralParts.reduce((s, p) => s + p.length, 0);
  const eocd = new Uint8Array(22);
  const ev = new DataView(eocd.buffer);
  ev.setUint32(0, 0x06054b50, true);
  ev.setUint16(4, 0, true);
  ev.setUint16(6, 0, true);
  ev.setUint16(8, entries.length, true);
  ev.setUint16(10, entries.length, true);
  ev.setUint32(12, centralSize, true);
  ev.setUint32(16, offset, true);
  ev.setUint16(20, 0, true);

  const totalLen = offset + centralSize + eocd.length;
  const out = new Uint8Array(totalLen);
  let pos = 0;
  for (const part of localParts) { out.set(part, pos); pos += part.length; }
  for (const part of centralParts) { out.set(part, pos); pos += part.length; }
  out.set(eocd, pos);
  return out;
}

export function parseZip(zipBytes) {
  const bytes = zipBytes instanceof Uint8Array ? zipBytes : new Uint8Array(zipBytes);
  const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  // Locate End of Central Directory (search backwards up to 64KB + 22)
  let eocdOffset = -1;
  const minOffset = Math.max(0, bytes.length - 65557);
  for (let i = bytes.length - 22; i >= minOffset; i--) {
    if (dv.getUint32(i, true) === 0x06054b50) {
      eocdOffset = i;
      break;
    }
  }
  if (eocdOffset < 0) throw new Error('Ungültiges .career Archiv (ZIP-Signatur fehlt).');

  const entryCount = dv.getUint16(eocdOffset + 10, true);
  const cdOffset = dv.getUint32(eocdOffset + 16, true);
  const decoder = new TextDecoder('utf-8');
  const entries = new Map();
  let ptr = cdOffset;

  for (let i = 0; i < entryCount; i++) {
    if (dv.getUint32(ptr, true) !== 0x02014b50) {
      throw new Error('Beschädigtes Archiv-Inhaltsverzeichnis.');
    }
    const method = dv.getUint16(ptr + 10, true);
    if (method !== 0) {
      throw new Error(`Nicht unterstützte ZIP-Kompression (Methode ${method}). Bitte unkomprimiertes .career Archiv verwenden.`);
    }
    const expectedCrc = dv.getUint32(ptr + 16, true);
    const compSize = dv.getUint32(ptr + 20, true);
    const nameLen = dv.getUint16(ptr + 28, true);
    const extraLen = dv.getUint16(ptr + 30, true);
    const commentLen = dv.getUint16(ptr + 32, true);
    const localOffset = dv.getUint32(ptr + 42, true);
    const name = decoder.decode(bytes.subarray(ptr + 46, ptr + 46 + nameLen));
    ptr += 46 + nameLen + extraLen + commentLen;

    if (name.includes('..') || name.startsWith('/')) {
      throw new Error('Unsicherer Dateipfad im Archiv abgelehnt.');
    }
    if (dv.getUint32(localOffset, true) !== 0x04034b50) {
      throw new Error(`Beschädigter Eintrag im Archiv: ${name}`);
    }
    const lNameLen = dv.getUint16(localOffset + 26, true);
    const lExtraLen = dv.getUint16(localOffset + 28, true);
    const dataStart = localOffset + 30 + lNameLen + lExtraLen;
    const data = bytes.slice(dataStart, dataStart + compSize);
    if (crc32(data) !== expectedCrc) {
      throw new Error(`CRC-Prüfsummenfehler bei ${name}. Datei möglicherweise beschädigt.`);
    }
    entries.set(name, data);
  }
  return entries;
}

function extForMime(mime = '', fallbackName = '') {
  const lower = fallbackName.toLowerCase();
  if (lower.endsWith('.pdf') || mime === 'application/pdf') return '.pdf';
  if (lower.endsWith('.png') || mime === 'image/png') return '.png';
  if (lower.endsWith('.webp') || mime === 'image/webp') return '.webp';
  if (lower.endsWith('.gif') || mime === 'image/gif') return '.gif';
  if (lower.endsWith('.svg') || mime === 'image/svg+xml') return '.svg';
  if (lower.endsWith('.mp4') || mime === 'video/mp4') return '.mp4';
  if (lower.endsWith('.webm') || mime === 'video/webm') return '.webm';
  if (lower.endsWith('.mov') || mime === 'video/quicktime') return '.mov';
  return '.jpg';
}

export async function buildCareerArchive(state, mediaMap = new Map()) {
  const enc = new TextEncoder();
  const entries = [];
  const checksums = {};

  const addFile = async (name, content) => {
    const data = content instanceof Uint8Array ? content : enc.encode(JSON.stringify(content, null, 2));
    checksums[name] = await sha256Hex(data);
    entries.push({ name, data });
  };

  // Canonical modular views of the workspace (matches V7 spec)
  await addFile('workspace.json', state);
  await addFile('profile.json', {
    appVersion: 7,
    identity: state.identity,
    values: state.v6.values,
    valueNotes: state.v6.valueNotes,
    interests: state.v6.interests,
    profile: state.profile,
    claims: state.v5.claims
  });
  await addFile('answers.json', state.answers);
  await addFile('projects.json', {
    beruflicheProjekte: state.records['Berufliche Projekte'] || [],
    unabhaengigeProjekte: state.records['Unabhängige Projekte'] || [],
    projektMeta: state.v7.projectMeta || {},
    projektBewertung: state.records['Projektbewertung'] || []
  });
  await addFile('competencies.json', {
    skills: state.v6.skills,
    branches: state.v6.branches,
    links: state.v6.links,
    follow: state.v6.follow
  });
  await addFile('portfolio.json', {
    mediaAssets: state.v7.mediaAssets || [],
    collections: state.v7.collections || [],
    portfolioCollections: state.v7.portfolioCollections || [],
    documents: state.v7.documents || {}
  });
  await addFile('applications.json', {
    jobs: state.v5.jobs || [],
    activeJob: state.v5.activeJob || '',
    jobMeta: state.v5.jobMeta || {},
    tracker: state.records['Bewerbungen & Feedback'] || []
  });
  await addFile('history.json', {
    history: state.v6.history || [],
    checkpoints: state.v6.checkpoints || [],
    analyses: state.v6.analyses || []
  });
  await addFile('permissions.json', {
    excerpts: state.v5.excerpts || [],
    rightsRegister: state.records['Rechte & Freigaben'] || []
  });

  const mediaIndex = [];
  for (const asset of (state.v7.mediaAssets || [])) {
    const rec = mediaMap.get(asset.id);
    if (!rec) continue;
    const folder = asset.kind === 'pdf' ? 'assets/documents' : asset.kind === 'video' ? 'assets/media' : 'assets/images';
    const origExt = extForMime(asset.mime, asset.filename);
    const origPath = `${folder}/${asset.id}${origExt}`;
    const thumbPath = rec.thumbBytes ? `assets/thumbnails/${asset.id}.webp` : '';
    const previewPath = rec.previewBytes ? `assets/images/${asset.id}_preview.webp` : '';

    if (rec.originalBytes) await addFile(origPath, rec.originalBytes);
    if (rec.thumbBytes) await addFile(thumbPath, rec.thumbBytes);
    if (rec.previewBytes) await addFile(previewPath, rec.previewBytes);

    mediaIndex.push({
      id: asset.id,
      filename: asset.filename,
      mime: asset.mime,
      kind: asset.kind,
      hash: asset.hash || '',
      origPath: rec.originalBytes ? origPath : '',
      thumbPath,
      previewPath
    });
  }

  const manifest = {
    format: 'career-studio-v7-archive',
    version: 7,
    created: new Date().toISOString(),
    includesMedia: mediaIndex.length > 0,
    mediaCount: mediaIndex.length,
    answerCount: Object.keys(state.answers || {}).length,
    mediaIndex,
    checksums
  };
  entries.unshift({ name: 'manifest.json', data: enc.encode(JSON.stringify(manifest, null, 2)) });
  return createZip(entries);
}

export async function readCareerArchive(zipBytes) {
  const entries = parseZip(zipBytes);
  const dec = new TextDecoder('utf-8');
  const manifestRaw = entries.get('manifest.json');
  const workspaceRaw = entries.get('workspace.json');
  if (!manifestRaw || !workspaceRaw) {
    throw new Error('Archiv enthält kein gültiges manifest.json oder workspace.json.');
  }
  const manifest = JSON.parse(dec.decode(manifestRaw));
  if (manifest.format !== 'career-studio-v7-archive') {
    throw new Error('Unbekanntes Archivformat.');
  }
  const warnings = [];
  if (manifest.checksums) {
    for (const [name, expected] of Object.entries(manifest.checksums)) {
      const data = entries.get(name);
      if (!data) {
        warnings.push(`Fehlender Eintrag im Archiv: ${name}`);
        continue;
      }
      if (expected) {
        const actual = await sha256Hex(data);
        if (actual && actual !== expected) {
          throw new Error(`SHA-256 Prüfsummenfehler bei ${name}.`);
        }
      }
    }
  }
  const state = JSON.parse(dec.decode(workspaceRaw));
  const mediaEntries = new Map();
  for (const item of (manifest.mediaIndex || [])) {
    const originalBytes = item.origPath ? entries.get(item.origPath) || null : null;
    const thumbBytes = item.thumbPath ? entries.get(item.thumbPath) || null : null;
    const previewBytes = item.previewPath ? entries.get(item.previewPath) || null : null;
    if (originalBytes || thumbBytes || previewBytes) {
      mediaEntries.set(item.id, {
        id: item.id,
        mime: item.mime,
        kind: item.kind,
        hash: item.hash || '',
        originalBytes,
        thumbBytes,
        previewBytes
      });
    } else {
      warnings.push(`Mediendatei für ${item.id} (${item.filename}) fehlte im Archiv.`);
    }
  }
  return { state, mediaEntries, manifest, warnings };
}
