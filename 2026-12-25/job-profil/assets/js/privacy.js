// Central Privacy & Export Policy Engine for Studio V8.0.4
// Implements strict fail-closed filtering across all 4 output classes:
//   1. private-backup        (100% full personal archive & private master report)
//   2. internal-workspace    (Master CV / internal review drafts with explicit warning)
//   3. scoped-ai             (strictly redacted & approved excerpts for a specific AI purpose)
//   4. public-doc            (external Profil-Pass, CV, Portfolio, Case Study, Website quotes)

import { PROFILE_VIS } from './migration.js';

export const EXPORT_CLASSES = {
  PRIVATE_BACKUP: 'private-backup',
  INTERNAL_WORKSPACE: 'internal-workspace',
  SCOPED_AI: 'scoped-ai',
  PUBLIC_DOC: 'public-doc'
};

export const RIGHTS_PUBLIC = 'Öffentlich freigegeben';
export const RIGHTS_CONFIDENTIAL = 'Vertraulich im Gespräch';
export const RIGHTS_UNKNOWN = 'Ungeklärt';
export const RIGHTS_BLOCKED = 'Gesperrt';

const VALID_RIGHTS = new Set([RIGHTS_PUBLIC, RIGHTS_CONFIDENTIAL, RIGHTS_UNKNOWN, RIGHTS_BLOCKED]);

// Higher number = stricter restriction; conflicts always resolve to the strictest rule.
const RIGHTS_STRICTNESS = {
  [RIGHTS_PUBLIC]: 1,
  [RIGHTS_CONFIDENTIAL]: 2,
  [RIGHTS_UNKNOWN]: 3,
  [RIGHTS_BLOCKED]: 4
};

export function normalizeRights(value) {
  const v = String(value || '').trim();
  if (v === 'Vertraulich' || v === RIGHTS_CONFIDENTIAL) return RIGHTS_CONFIDENTIAL;
  if (v === 'Intern' || v === 'Nicht weitergeben' || v === RIGHTS_BLOCKED) return RIGHTS_BLOCKED;
  return VALID_RIGHTS.has(v) ? v : RIGHTS_UNKNOWN;
}

export function isPublicAnswerVisibility(visibility) {
  return visibility === PROFILE_VIS[2]; // 'Öffentliche Verwendung prüfen'
}

export function isAiAllowedVisibility(visibility) {
  return visibility === PROFILE_VIS[1] || visibility === PROFILE_VIS[2];
}

// Resolve strictest rights across the primary item and any matching entry in `Rechte & Freigaben`
export function resolveRegisterRightsConflict(id, title, baseRights, state) {
  let effective = normalizeRights(baseRights);
  const rows = state?.records?.['Rechte & Freigaben'] || [];
  const normId = String(id || '').trim().toLowerCase();
  const normTitle = String(title || '').trim().toLowerCase();

  for (const r of rows) {
    const d = r?.data || {};
    const refBlob = [
      d['Betreffendes Projekt / Asset'],
      d['Projekt-ID'],
      d['Asset-ID'],
      d['Objekt / Projekt'],
      d['Referenz'],
      d.Titel,
      d.Hinweis
    ].filter(Boolean).join(' ').toLowerCase();
    if (!refBlob) continue;

    const idMatch = normId && (
      refBlob.includes(normId) ||
      matchesIdRange(normId, refBlob)
    );
    const titleMatch = normTitle && normTitle.length >= 4 && refBlob.includes(normTitle);
    if (!idMatch && !titleMatch) continue;

    const regStatus = normalizeRights(d.Freigabestatus || d.Status);
    if (RIGHTS_STRICTNESS[regStatus] > RIGHTS_STRICTNESS[effective]) {
      effective = regStatus;
    }
  }
  return effective;
}

function matchesIdRange(targetLower, textLower) {
  // Supports compact test ranges like "med-9001..med-9004"
  const mTarget = targetLower.match(/^([a-z]+)-(\d+)$/);
  if (!mTarget) return false;
  const prefix = mTarget[1];
  const num = Number(mTarget[2]);
  const re = new RegExp(`${prefix}-(\\d+)\\s*\\.\\.\\s*(?:${prefix}-)?(\\d+)`, 'g');
  let m;
  while ((m = re.exec(textLower)) !== null) {
    const a = Number(m[1]);
    const b = Number(m[2]);
    if (num >= Math.min(a, b) && num <= Math.max(a, b)) return true;
  }
  return false;
}

export function resolveProjectRights(projectRecord, state) {
  if (!projectRecord) return RIGHTS_UNKNOWN;
  const d = projectRecord.data || {};
  const title = d.Projektname || projectRecord.id;
  // Support both schema keys safely; fail closed if unknown/empty
  const rawRights = d.Freigabestatus || d['Rechte & Freigaben'] || '';
  return resolveRegisterRightsConflict(projectRecord.id, title, rawRights, state);
}

export function isProjectAllowedExternal(projectRecord, state, includeConfidential = false) {
  const rights = resolveProjectRights(projectRecord, state);
  if (rights === RIGHTS_PUBLIC) return true;
  if (includeConfidential && rights === RIGHTS_CONFIDENTIAL) return true;
  return false;
}

export function resolveAssetRights(asset, state) {
  if (!asset) return RIGHTS_UNKNOWN;
  let effective = resolveRegisterRightsConflict(asset.id, asset.title || asset.filename, asset.rights, state);
  if (asset.projectId) {
    const allPrj = [
      ...(state?.records?.['Berufliche Projekte'] || []),
      ...(state?.records?.['Unabhängige Projekte'] || [])
    ];
    const parentPrj = allPrj.find(p => p.id === asset.projectId);
    if (parentPrj) {
      const prjRights = resolveProjectRights(parentPrj, state);
      // A blocked parent project locks its assets; conversely a confidential/blocked asset stays restricted inside a public project.
      if (prjRights === RIGHTS_BLOCKED && RIGHTS_STRICTNESS[prjRights] > RIGHTS_STRICTNESS[effective]) {
        effective = RIGHTS_BLOCKED;
      }
    }
  }
  return effective;
}

export function isAssetAllowedExternal(asset, state, includeConfidential = false) {
  const rights = resolveAssetRights(asset, state);
  if (rights === RIGHTS_PUBLIC) return true;
  if (includeConfidential && rights === RIGHTS_CONFIDENTIAL) return true;
  return false;
}

export function isEvidenceIdAllowedExternal(refId, state, includeConfidential = false) {
  const id = String(refId || '').trim();
  if (!id) return false;
  const allRegs = Object.values(state?.records || {}).flat();
  const rec = allRegs.find(r => r.id === id);
  if (rec) {
    const d = rec.data || {};
    const status = String(d.Status || '').trim();
    if (['Gesperrt', 'Nicht weitergeben', 'Vertraulich'].includes(status)) return false;
    if (status === RIGHTS_CONFIDENTIAL && !includeConfidential) return false;
    const rawRights = d.Freigabestatus || d['Rechte & Freigaben'] || '';
    if (rawRights) {
      const eff = resolveRegisterRightsConflict(rec.id, Object.values(d)[0] || rec.id, rawRights, state);
      if (eff === RIGHTS_PUBLIC) return true;
      return includeConfidential && eff === RIGHTS_CONFIDENTIAL;
    }
    // Check explicit entry in Rechte & Freigaben
    const conflict = resolveRegisterRightsConflict(rec.id, Object.values(d)[0] || rec.id, RIGHTS_PUBLIC, state);
    if (conflict === RIGHTS_BLOCKED) return false;
    if (conflict === RIGHTS_CONFIDENTIAL && !includeConfidential) return false;
    // Sources/Impact records explicitly marked Verifiziert / Vorhanden and not restricted in Rechte register
    return ['Verifiziert', 'Abgeschlossen', 'Vorhanden'].includes(status);
  }
  const asset = (state?.v7?.mediaAssets || []).find(a => a.id === id);
  if (asset) return isAssetAllowedExternal(asset, state, includeConfidential);
  return false;
}

export function isTimelineAllowedExternal(record, state, includeConfidential = false) {
  if (!record) return false;
  const d = record.data || {};
  const status = String(d.Status || '').trim();
  if (['Gesperrt', 'Nicht weitergeben', 'Vertraulich'].includes(status)) return false;
  if (status === RIGHTS_CONFIDENTIAL && !includeConfidential) return false;
  const rawRights = d.Freigabestatus || d['Rechte & Freigaben'] || '';
  const eff = resolveRegisterRightsConflict(
    record.id,
    d['Station / Abschluss'] || d['Offizieller Titel'] || record.id,
    rawRights || RIGHTS_PUBLIC,
    state
  );
  if (eff === RIGHTS_BLOCKED) return false;
  if (eff === RIGHTS_CONFIDENTIAL && !includeConfidential) return false;
  return rawRights ? eff === RIGHTS_PUBLIC || (includeConfidential && eff === RIGHTS_CONFIDENTIAL) : true;
}

export function parseCsvIds(text) {
  return String(text || '')
    .split(/[,;\s]+/)
    .map(x => x.trim())
    .filter(x => /^[A-Z]{2,5}-\d{2,6}$/i.test(x));
}

export function filterProjectProofsExternal(sourceText, state, includeConfidential = false) {
  const ids = parseCsvIds(sourceText);
  if (!ids.length) return [];
  const allowed = [];
  for (const id of ids) {
    if (isEvidenceIdAllowedExternal(id, state, includeConfidential)) {
      const rec = Object.values(state?.records || {}).flat().find(r => r.id === id);
      const asset = (state?.v7?.mediaAssets || []).find(a => a.id === id);
      const label = rec
        ? (rec.data?.['Dokument / Quelle'] || rec.data?.['Nachweis-Titel'] || rec.data?.Projektname || rec.id)
        : (asset?.title || id);
      allowed.push({ id, label });
    }
  }
  return allowed;
}

export function claimPublicApprovalKey(claim) {
  return JSON.stringify([claim.text, claim.category, claim.type, claim.refs, claim.snapshot]);
}

export function isRefPubliclyEligible(ref, state, catalog, helpers) {
  const { isExcerptCurrent, isExcerptAllowed, map } = helpers;
  if (!ref || typeof ref !== 'string') return false;

  if (ref.startsWith('EXT-')) {
    const ex = (state?.v5?.excerpts || []).find(x => x.id === ref);
    if (!ex || !isExcerptCurrent(ex, state, map)) return false;
    if (!isExcerptAllowed(ex, 'Website', state, map)) return false;
    // Also verify underlying excerpt source against strict privacy policy
    return isRefPubliclyEligible(ex.source, state, catalog, helpers);
  }

  const baseId = ref.split('::')[0];

  if (baseId === 'V6-VALUES-NOTE') return false;
  if (baseId === 'V6-VALUES') return getPublicValues(state).length > 0;
  if (baseId.startsWith('INT-')) {
    const it = (state?.v6?.interests || []).find(i => i.id === baseId);
    return Boolean(it?.publicApproved === true);
  }
  if (baseId.startsWith('Q-')) {
    const ans = state?.answers?.[baseId];
    return Boolean(ans && isPublicAnswerVisibility(ans.visibility));
  }
  if (baseId.startsWith('PRJ-') || baseId.startsWith('IND-')) {
    const allPrj = [
      ...(state?.records?.['Berufliche Projekte'] || []),
      ...(state?.records?.['Unabhängige Projekte'] || [])
    ];
    const prj = allPrj.find(p => p.id === baseId);
    return isProjectAllowedExternal(prj, state, false);
  }
  if (baseId.startsWith('MED-')) {
    const asset = (state?.v7?.mediaAssets || []).find(a => a.id === baseId);
    return isAssetAllowedExternal(asset, state, false);
  }

  // Other register items (Timeline, Quellenregister, etc.) must explicitly be allowed external and not private-blocked
  const rec = Object.values(state?.records || {}).flat().find(r => r.id === baseId);
  if (rec) {
    return isEvidenceIdAllowedExternal(baseId, state, false);
  }
  return false;
}

export function isClaimPubliclyApproved(claim, state, catalog, helpers) {
  const { isClaimCurrent } = helpers;
  if (!claim || !isClaimCurrent(claim, state, helpers.map)) return false;
  if (claim.publicApproved !== true) return false;
  if (claim.publicApprovalKey !== claimPublicApprovalKey(claim)) return false;
  if (!Array.isArray(claim.refs) || claim.refs.length === 0) return false;
  return claim.refs.every(r => isRefPubliclyEligible(r, state, catalog, helpers));
}

export function getPublicValues(state) {
  const all = Array.isArray(state?.v6?.values) ? state.v6.values : [];
  const pubSet = new Set(Array.isArray(state?.v7?.documents?.publicValues) ? state.v7.documents.publicValues : []);
  return all.filter(v => pubSet.has(v));
}

export function getPublicInterests(state) {
  const all = Array.isArray(state?.v6?.interests) ? state.v6.interests : [];
  return all.filter(item => item?.publicApproved === true);
}

export function getPublicProfileFields(state) {
  const docs = state?.v7?.documents || {};
  const id = state?.identity || {};
  const ansHeadline = state?.answers?.['Q-V4-AF-01'];
  const ansPhil = state?.answers?.['Q-V4-AB-08'];

  const tagline = isPublicAnswerVisibility(ansHeadline?.visibility)
    ? (ansHeadline?.answer || '')
    : (docs.publicIdentityHeadline === true ? (id.headline || '') : '');

  let philosophy = '';
  if (docs.designPhilosophyPublic === true && docs.designPhilosophy?.trim()) {
    philosophy = docs.designPhilosophy;
  } else if (isPublicAnswerVisibility(ansPhil?.visibility) && ansPhil?.answer?.trim()) {
    philosophy = ansPhil.answer;
  } else if (docs.publicIdentitySummary === true && id.summary?.trim()) {
    philosophy = id.summary;
  }

  return { tagline, philosophy };
}
