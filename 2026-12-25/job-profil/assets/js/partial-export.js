// Contextual Partial Export Engine (V8.0.5):
// - Online .career (with/without media), encrypted .career.enc, and .json partial archives
// - Offline fallback partial/emergency export directly from browser RAM + Recovery Journal
//   explicitly flagged with containsUnsavedChanges: true & missingDependencies!

import { apiCreateCheckpoint, apiExportPartial, getBoot } from './api.js';
import { encryptBytes, hasWebCrypto, sha256Hex } from './crypto.js';
import { stamp, triggerFileDownload } from './exporters.js';
import { cloneJson } from './migration.js';
import { Store } from './state.js';

function extractOfflineScopeClient(state, { scopeType, scopeId, label }) {
  const partial = {
    answers: {},
    records: {},
    projectMeta: {},
    values: null,
    valueNotes: null,
    interests: [],
    skills: {},
    portfolioCollections: [],
    mediaAssets: [],
    jobs: [],
    claims: [],
    excerpts: [],
    analyses: [],
    documents: {},
    identity: null,
    resumePosition: null
  };
  const stableIds = [];
  const references = [];
  const releaseStatus = {};
  const missingDependencies = [];
  const collectIds = raw => String(raw || '').match(/\b[A-Z]{2,5}-\d{2,6}\b/g) || [];

  const addAns = key => {
    const a = state.answers?.[key];
    if (!a) return;
    partial.answers[key] = cloneJson(a);
    stableIds.push(key);
    releaseStatus[key] = a.visibility || 'Nicht geprüft / intern';
    for (const rid of collectIds(a.source)) references.push(rid);
  };

  if (scopeType === 'question' || scopeType === 'answer') {
    addAns(scopeId);
  } else if (scopeType === 'sequence' || scopeType === 'core') {
    for (const k of Object.keys(state.answers || {})) addAns(k);
    partial.resumePosition = {
      lastMissionKey: state.v6?.lastMissionKey || '',
      mode: state.v6?.mode || 'Core Discovery (40)',
      resumeState: cloneJson(state.v7?.resumeState || {})
    };
  } else if (scopeType === 'group') {
    const qIds = new Set([...(Store.catalog?.questions || []), ...(state.customQuestions || [])].filter(q => q.group === scopeId).map(q => q.id));
    for (const k of Object.keys(state.answers || {})) {
      if (qIds.has(k.split('@')[0])) addAns(k);
    }
  } else if (scopeType === 'values_interests') {
    partial.values = cloneJson(state.v6?.values || []);
    partial.valueNotes = state.v6?.valueNotes || '';
    partial.interests = cloneJson(state.v6?.interests || []);
    stableIds.push('V6-VALUES');
  } else if (scopeType === 'skills') {
    const sIds = new Set([...(Store.catalog?.questions || []), ...(state.customQuestions || [])].filter(q => q.kind === 'skill').map(q => q.id));
    for (const k of Object.keys(state.answers || {})) if (sIds.has(k.split('@')[0])) addAns(k);
    partial.skills = cloneJson(state.v6?.skills || {});
  } else if (scopeType === 'project' || scopeType === 'project_wizard') {
    for (const reg of ['Berufliche Projekte', 'Unabhängige Projekte']) {
      for (const r of (state.records?.[reg] || [])) {
        if (r.id === scopeId) {
          (partial.records[reg] ??= []).push(cloneJson(r));
          stableIds.push(r.id);
          releaseStatus[r.id] = r.data?.Freigabestatus || 'Ungeklärt';
          if (state.v7?.projectMeta?.[r.id]) partial.projectMeta[r.id] = cloneJson(state.v7.projectMeta[r.id]);
        }
      }
    }
    for (const a of (state.v7?.mediaAssets || [])) {
      if (a.projectId === scopeId) {
        partial.mediaAssets.push(cloneJson(a));
        stableIds.push(a.id);
        missingDependencies.push({ id: a.id, reason: 'Server nicht erreichbar: nur Metadaten im Offline-Notfallexport enthalten (keine Mediendatei)' });
      }
    }
  } else if (scopeType === 'portfolio') {
    partial.portfolioCollections = cloneJson((state.v7?.portfolioCollections || []).filter(c => !scopeId || c.id === scopeId));
    for (const col of partial.portfolioCollections) {
      stableIds.push(col.id);
      for (const mid of (col.assetIds || [])) {
        const asset = (state.v7?.mediaAssets || []).find(a => a.id === mid);
        if (asset) {
          partial.mediaAssets.push(cloneJson(asset));
          missingDependencies.push({ id: mid, reason: 'Offline-Notfallexport enthält keine Server-Mediendatei' });
        }
      }
    }
  } else if (scopeType === 'document') {
    partial.documents = cloneJson(state.v7?.documents || {});
    partial.identity = cloneJson(state.identity || {});
    stableIds.push('V7-DOCUMENTS', 'V8-IDENTITY');
  } else if (scopeType === 'job') {
    partial.jobs = cloneJson((state.v5?.jobs || []).filter(j => !scopeId || j.id === scopeId));
    for (const j of partial.jobs) stableIds.push(j.id);
  } else if (scopeType === 'ai') {
    partial.claims = cloneJson(state.v5?.claims || []);
    partial.excerpts = cloneJson(state.v5?.excerpts || []);
    partial.analyses = cloneJson(state.v6?.analyses || []);
  } else {
    // Fallback / area
    for (const k of Object.keys(state.answers || {})) addAns(k);
    partial.records = cloneJson(state.records || {});
    partial.values = cloneJson(state.v6?.values || []);
    partial.valueNotes = state.v6?.valueNotes || '';
    partial.interests = cloneJson(state.v6?.interests || []);
    partial.skills = cloneJson(state.v6?.skills || {});
    partial.jobs = cloneJson(state.v5?.jobs || []);
    partial.documents = cloneJson(state.v7?.documents || {});
    partial.identity = cloneJson(state.identity || {});
  }

  return { partial, stableIds: [...new Set(stableIds)], references: [...new Set(references)], releaseStatus, missingDependencies };
}

export async function buildOfflinePartialJsonPayload(spec) {
  const { partial, stableIds, references, releaseStatus, missingDependencies } = extractOfflineScopeClient(Store.state, spec);
  const partialJson = JSON.stringify(partial);
  const hash = hasWebCrypto() ? await sha256Hex(partialJson) : '';
  const containsUnsavedChanges = Boolean(Store.dirty || Store.offlineUnsynced || Store.saveError);

  const manifest = {
    format: 'career-studio-v8-partial',
    archiveKind: 'partial',
    version: 8,
    exportType: containsUnsavedChanges ? 'emergency-local-partial' : 'partial-scope',
    backupScope: {
      scopeType: spec.scopeType || 'sequence',
      scopeId: spec.scopeId || '',
      label: spec.label || spec.scopeType,
      includeMedia: false,
      containsUnsavedChanges,
      offlineMetadataOnly: true
    },
    schemaVersion: 8,
    appRevision: getBoot().version || '8.0.5',
    exportedAt: new Date().toISOString(),
    baseRevision: Store.serverRevision,
    affectedRecords: {
      answers: Object.keys(partial.answers || {}).length,
      records: Object.values(partial.records || {}).reduce((acc, a) => acc + (Array.isArray(a) ? a.length : 0), 0),
      mediaMetadataOnly: (partial.mediaAssets || []).length
    },
    stableIds,
    references,
    releaseStatus,
    includedMedia: [],
    missingDependencies,
    checksums: hash ? { 'partial.json': hash } : {}
  };

  return {
    format: 'career-studio-v8-partial',
    archiveKind: 'partial',
    version: 8,
    manifest,
    partial
  };
}

export async function exportPartialScope(spec, { format = 'career', passphrase = '' } = {}) {
  const scopeSlug = `${spec.scopeType || 'teil'}${spec.scopeId ? '_' + spec.scopeId : ''}`.replace(/[^a-zA-Z0-9_-]/g, '_');

  // If server offline / unreachable or dirty offline mode -> generate self-contained offline partial JSON (or encrypted envelope) directly!
  if (Store.offlineUnsynced || !navigator.onLine) {
    const payloadObj = await buildOfflinePartialJsonPayload(spec);
    const jsonText = JSON.stringify(payloadObj, null, 2);
    if (format === 'enc' && passphrase) {
      const env = await encryptBytes(new TextEncoder().encode(jsonText), passphrase, 'career-studio-v8-partial-encrypted');
      triggerFileDownload(`Studio_NotfallTeil_${scopeSlug}_${stamp()}.career.enc`, JSON.stringify(env), 'application/json');
      return { offlineFallback: true, encrypted: true, containsUnsavedChanges: payloadObj.manifest.backupScope.containsUnsavedChanges };
    }
    triggerFileDownload(`Studio_NotfallTeil_${scopeSlug}_${stamp()}.json`, jsonText, 'application/json');
    return { offlineFallback: true, encrypted: false, containsUnsavedChanges: payloadObj.manifest.backupScope.containsUnsavedChanges };
  }

  try {
    if (format === 'json') {
      const bytes = await apiExportPartial(spec, 'json');
      triggerFileDownload(`Studio_Teil_${scopeSlug}_${stamp()}.json`, bytes, 'application/json');
      return { offlineFallback: false, format: 'json' };
    }
    const zipBytes = await apiExportPartial(spec, 'career');
    if (format === 'enc') {
      if (!hasWebCrypto()) throw new Error('Web Crypto für Passwort-Schutz erforderlich.');
      const env = await encryptBytes(zipBytes, passphrase, 'career-studio-v8-partial-encrypted');
      triggerFileDownload(`Studio_Teil_${scopeSlug}_${stamp()}.career.enc`, JSON.stringify(env), 'application/json');
      return { offlineFallback: false, format: 'enc' };
    }
    triggerFileDownload(`Studio_Teil_${scopeSlug}_${stamp()}.career`, zipBytes, 'application/zip');
    return { offlineFallback: false, format: 'career' };
  } catch (err) {
    if (err?.status === 0 || !navigator.onLine) {
      const payloadObj = await buildOfflinePartialJsonPayload(spec);
      const jsonText = JSON.stringify(payloadObj, null, 2);
      triggerFileDownload(`Studio_NotfallTeil_${scopeSlug}_${stamp()}.json`, jsonText, 'application/json');
      return { offlineFallback: true, containsUnsavedChanges: true };
    }
    throw err;
  }
}

export async function createNamedMilestone(title, spec = {}) {
  return apiCreateCheckpoint({
    kind: 'milestone',
    title,
    area: Store.route.area,
    scopeType: spec.scopeType || 'sequence',
    scopeId: spec.scopeId || ''
  });
}
