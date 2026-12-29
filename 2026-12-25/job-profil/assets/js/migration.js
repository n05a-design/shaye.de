// V8 Lossless Data Migration (V1–V8), Schema Validation, Diffing, and Integrity Audit.

import { ASSET_COLLECTIONS, BRANCH_RULES, DISCOVERY_MODES } from '../data/semantics.js';

export const STATUSES = [
  'Nicht begonnen', 'In Bearbeitung', 'Teilweise erfasst', 'Erfasst, aber ungeprüft',
  'Verifiziert', 'Abgeschlossen', 'Nicht verfügbar', 'Nicht anwendbar', 'Bewusst ausgelassen'
];

export const LEVELS = [
  '',
  '0 · Keine Erfahrung',
  '1 · Theoretisches Wissen',
  '2 · Praxis mit Anleitung',
  '3 · Selbstständige Umsetzung',
  '4 · Fortgeschritten / komplexe Aufgaben',
  '5 · Methodische Verantwortung / Weitergabe'
];

export const PRIORITIES = ['P1', 'P2', 'P3'];

export const EVIDENCE_TYPES = [
  '', 'Selbstauskunft', 'Originalbeleg', 'Fremdbestätigung',
  'Mess-/Testnachweis', 'Interpretation / Schätzung', 'Widersprüchlich / offen'
];

export const PROFILE_VIS = [
  'Nicht geprüft / intern',
  'KI-Analyse erlaubt',
  'Öffentliche Verwendung prüfen',
  'Nicht weitergeben'
];

export const WS_SCOPES = ['KI-Profil', 'Stellenabgleich', 'Website'];

export const PREFIXES = {
  'Timeline': 'TIM',
  'Organisationen': 'ORG',
  'Berufliche Projekte': 'PRJ',
  'Unabhängige Projekte': 'IND',
  'Asset-Inventar': 'AST',
  'Quellenregister': 'SRC',
  'Rechte & Freigaben': 'RGT',
  'Lücken & Widersprüche': 'GAP',
  'Projektbewertung': 'EVA',
  'Marktbelege': 'MKT',
  'Maßnahmen': 'ACT',
  'Bewerbungen & Feedback': 'APP',
  'Wirkungsnachweise': 'IMP',
  'Führung & Entscheidungen': 'LED',
  'Portfolio-Auswahl': 'SEL'
};

export function safeKeys(obj, depth = 0) {
  if (depth > 60) return false;
  if (!obj || typeof obj !== 'object') return true;
  if (Array.isArray(obj)) return obj.every(item => safeKeys(item, depth + 1));
  for (const k of Object.keys(obj)) {
    if (k === '__proto__' || k === 'constructor' || k === 'prototype') return false;
    if (!safeKeys(obj[k], depth + 1)) return false;
  }
  return true;
}

export function cloneJson(obj) {
  return JSON.parse(JSON.stringify(obj));
}

export function isPlainObject(x) {
  return x !== null && typeof x === 'object' && !Array.isArray(x);
}

export function isAnswered(a) {
  if (!a) return false;
  if (a.status === 'Bewusst ausgelassen') return true;
  if (['Nicht verfügbar', 'Nicht anwendbar'].includes(a.status)) return Boolean((a.note || '').trim());
  return Boolean((a.answer || '').trim() || (a.level || '').trim());
}

export function isUsableAnswer(a) {
  return Boolean(
    a &&
    a.status !== 'Bewusst ausgelassen' &&
    !['Nicht verfügbar', 'Nicht anwendbar'].includes(a.status) &&
    ((a.answer || '').trim() || (a.level || '').trim())
  );
}

export function createInitialState() {
  const now = new Date().toISOString();
  return {
    version: 1,
    appVersion: 8,
    created: now,
    updated: '',
    answers: {},
    questionEdits: {},
    customQuestions: [],
    customGroups: [],
    customFields: {},
    customOrgs: [],
    hiddenOrgs: [],
    orgRenames: {},
    catalog: {},
    customAssets: [],
    sourcePlans: {},
    customSources: [],
    records: {},
    coverage: {},
    outputStates: {},
    phaseStates: {},
    review: { approved: true, notes: '' },
    counters: {},
    knowledgeNotes: {},
    profile: { job: '', jobTitle: '', criteria: [], aboutDraft: '' },
    identity: {
      fullName: '',
      headline: '',
      location: '',
      email: '',
      website: '',
      linkedinUrl: '',
      summary: '',
      languages: ''
    },
    game: {
      enabled: true,
      goal: 5,
      earned: {},
      mission: null,
      lastResult: null
    },
    backupInfo: { lastExport: '', lastMediaExport: '' },
    v5: {
      excerpts: [],
      claims: [],
      jobs: [],
      activeJob: '',
      jobMeta: { url: '', date: '', conditions: '', decision: 'Offen' },
      seq: 0
    },
    v6: {
      theme: 'system',
      mode: 'Core Discovery (40)',
      branches: {},
      values: [],
      valueNotes: '',
      interests: [],
      skills: {},
      follow: {},
      links: {},
      history: [],
      checkpoints: [],
      analyses: [],
      questAwards: {},
      visits: {},
      revisions: {},
      lastMissionKey: '',
      archivedHistoryCount: 0,
      seq: 0
    },
    v7: {
      mediaAssets: [],
      collections: [...ASSET_COLLECTIONS],
      portfolioCollections: [],
      projectMeta: {},
      documents: {
        cvTemplate: 'visual',
        cvSelectedStations: [],
        cvSelectedProjects: [],
        cvSelectedSkills: [],
        cvStationFilterActive: false,
        cvProjectFilterActive: false,
        cvSkillFilterActive: false,
        cvIncludeConfidential: false,
        caseIncludeConfidential: false,
        publicValues: [],
        designPhilosophyPublic: false,
        publicIdentityHeadline: false,
        publicIdentitySummary: false,
        aboutShort: '',
        aboutMedium: '',
        designPhilosophy: '',
        linkedinHeadline: '',
        linkedinAbout: '',
        linkedinExperience: '',
        coverLetterTitle: '',
        coverLetterJobId: '',
        coverLetterRecipient: '',
        coverLetterBody: ''
      },
      gamification: {
        awarded: {},
        totalXp: 0,
        activityDays: []
      },
      resumeState: {
        area: 'dashboard',
        sub: '',
        missionKey: '',
        missionMode: '',
        selectedProjectId: '',
        wizardStep: 1,
        selectedJobId: '',
        updatedAt: ''
      },
      seq: 0
    },
    v8: {
      schemaVersion: 8,
      quarantine: [],
      migratedFrom: null
    }
  };
}

export function detectFormat(obj) {
  if (!isPlainObject(obj)) return 'unknown';
  if (obj.format === 'career-studio-v7-encrypted' || obj.format === 'career-studio-v8-encrypted' || obj.format === 'career-studio-v8-partial-encrypted') return 'encrypted-v7';
  if (obj.format === 'career-studio-encrypted-backup') return 'encrypted-v5-v6';
  if (obj.format === 'career-studio-v8-partial' && obj.archiveKind === 'partial') return 'v8-partial-json';
  if (obj.version === 1) {
    if (obj.appVersion === 8 && isPlainObject(obj.v8)) return 'v8-json';
    if (obj.appVersion === 7 && isPlainObject(obj.v7)) return 'v7-json';
    if (obj.appVersion === 6 || isPlainObject(obj.v6)) return 'v6-json';
    if (obj.appVersion === 5 || isPlainObject(obj.v5)) return 'v5-json';
    if (isPlainObject(obj.profile)) return 'v4-json';
    if (isPlainObject(obj.knowledgeNotes)) return 'v3-json';
    if (isPlainObject(obj.game) || Array.isArray(obj.customGroups)) return 'v2-json';
    return 'v1-json';
  }
  return 'unknown';
}

function mapLegacyMode(mode) {
  if (DISCOVERY_MODES.includes(mode)) return mode;
  if (mode === 'Quick Profile' || !mode) return 'Core Discovery (40)';
  if (mode === 'Deep Discovery') return 'Guided Discovery';
  if (mode === 'Free Exploration') return 'Freie Auswahl';
  return 'Core Discovery (40)';
}

export function migrateToV8(rawObj, catalog = null) {
  if (!safeKeys(rawObj)) {
    throw new Error('Unsichere Schlüssel in den Importdaten abgelehnt.');
  }
  if (!isPlainObject(rawObj) || rawObj.version !== 1) {
    throw new Error('Nicht unterstütztes Backup-Format (erwartet version: 1).');
  }
  const sourceVersion = Number(rawObj.appVersion || 1);
  if (sourceVersion > 8) {
    throw new Error(`Backup stammt aus einer neueren Anwendungsversion (${sourceVersion}).`);
  }

  const base = createInitialState();
  const src = cloneJson(rawObj);

  const state = {
    ...base,
    ...src,
    version: 1,
    appVersion: 8,
    review: { ...base.review, ...(src.review || {}) },
    profile: { ...base.profile, ...(src.profile || {}) },
    identity: { ...base.identity, ...(src.identity || {}) },
    game: { ...base.game, ...(src.game || {}) },
    backupInfo: { ...base.backupInfo, ...(src.backupInfo || {}) },
    v5: {
      ...base.v5,
      ...(src.v5 || {}),
      jobMeta: { ...base.v5.jobMeta, ...(src.v5?.jobMeta || {}) }
    },
    v6: {
      ...base.v6,
      ...(src.v6 || {}),
      mode: mapLegacyMode(src.v6?.mode)
    },
    v7: {
      ...base.v7,
      ...(src.v7 || {}),
      collections: Array.isArray(src.v7?.collections) && src.v7.collections.length
        ? src.v7.collections
        : [...ASSET_COLLECTIONS],
      documents: { ...base.v7.documents, ...(src.v7?.documents || {}) },
      gamification: {
        ...base.v7.gamification,
        ...(src.v7?.gamification || {}),
        awarded: { ...(src.v7?.gamification?.awarded || {}) },
        activityDays: Array.isArray(src.v7?.gamification?.activityDays) ? [...src.v7.gamification.activityDays] : []
      },
      resumeState: {
        ...base.v7.resumeState,
        ...(src.v7?.resumeState || {})
      }
    },
    v8: {
      ...base.v8,
      ...(src.v8 || {}),
      schemaVersion: 8,
      migratedFrom: src.v8?.migratedFrom || (sourceVersion < 8 ? `V${sourceVersion}` : null)
    }
  };

  if (state.profile.aboutDraft && !state.v7.documents.aboutMedium) {
    state.v7.documents.aboutMedium = state.profile.aboutDraft;
  }

  const led = state.v7.gamification;
  const days = new Set(led.activityDays);
  for (const [key, entry] of Object.entries(state.game.earned || {})) {
    const mKey = `answer:${key}`;
    if (!led.awarded[mKey]) {
      led.awarded[mKey] = { xp: 10, at: entry?.at || new Date().toISOString(), label: `Antwort ${key}` };
    }
    if (entry?.day) days.add(entry.day);
  }
  for (const [qId, at] of Object.entries(state.v6.questAwards || {})) {
    const mKey = `legacy-quest:${qId}`;
    if (!led.awarded[mKey]) {
      led.awarded[mKey] = { xp: 50, at: typeof at === 'string' ? at : new Date().toISOString(), label: `V6 Challenge ${qId}` };
    }
    if (typeof at === 'string' && /^\d{4}-\d{2}-\d{2}/.test(at)) days.add(at.slice(0, 10));
  }
  led.activityDays = [...days].sort();
  led.totalXp = Object.values(led.awarded).reduce((sum, item) => sum + (Number(item?.xp) || 0), 0);

  if (isPlainObject(state.v6.visits)) {
    const nextVisits = {};
    for (const [m, v] of Object.entries(state.v6.visits)) {
      const mapped = mapLegacyMode(m);
      nextVisits[mapped] = { ...(nextVisits[mapped] || {}), ...(isPlainObject(v) ? v : {}) };
    }
    state.v6.visits = nextVisits;
  }

  for (const regName of ['Berufliche Projekte', 'Unabhängige Projekte']) {
    for (const rec of (state.records[regName] || [])) {
      if (!state.v7.projectMeta[rec.id]) {
        state.v7.projectMeta[rec.id] = {
          assetIds: [],
          coverAssetId: '',
          beforeAfterPairs: [],
          wizardStep: 1
        };
      }
    }
  }

  for (const k of ['answers', 'questionEdits', 'catalog', 'sourcePlans', 'records', 'coverage', 'outputStates', 'phaseStates', 'counters', 'knowledgeNotes', 'customFields', 'orgRenames']) {
    if (!isPlainObject(state[k])) state[k] = {};
  }
  for (const k of ['customQuestions', 'customAssets', 'customSources', 'customGroups', 'customOrgs', 'hiddenOrgs']) {
    if (!Array.isArray(state[k])) state[k] = [];
  }

  if (catalog) {
    const chk = validateV8(state, catalog);
    if (chk.errors.length) throw new Error(chk.errors.join(' '));
  }
  return state;
}

const VALID_ID_RE = /^[A-Za-z0-9_@-]{1,120}$/;
const RATING_OK = x => x === '' || ['0', '1', '2', '3', '4', '5'].includes(x);

export function validateV8(state, catalog) {
  const errors = [];
  const warnings = [];

  try {
    if (!safeKeys(state)) {
      errors.push('Unsichere Objektschlüssel (__proto__/constructor/prototype) erkannt.');
      return { errors, warnings };
    }
    if (!isPlainObject(state) || state.version !== 1) {
      errors.push('Ungültige Basisstruktur (version !== 1).');
      return { errors, warnings };
    }
    if (Number(state.appVersion || 1) > 8) {
      errors.push('Backup stammt aus einer neueren Anwendungsversion (> 8).');
    }

    for (const k of ['answers', 'questionEdits', 'catalog', 'sourcePlans', 'records', 'coverage', 'outputStates', 'phaseStates', 'review', 'counters']) {
      if (!isPlainObject(state[k])) errors.push(`Ungültiger Abschnitt: ${k}`);
    }
    if (errors.length) return { errors, warnings };

    for (const [k, v] of Object.entries(state.answers)) {
      if (!VALID_ID_RE.test(k) || !isPlainObject(v) || !Object.values(v).every(val => typeof val === 'string')) {
        errors.push(`Ungültiger Antwortdatensatz: ${k}`);
        break;
      }
    }
    if (!Object.values(state.counters).every(x => Number.isSafeInteger(x) && x >= 0)) {
      errors.push('Registerzähler ungültig.');
    }

    const recs = Object.values(state.records).flat();
    const recIds = recs.map(r => r?.id);
    if (recs.some(r => !isPlainObject(r) || !VALID_ID_RE.test(r.id) || !isPlainObject(r.data) || !Object.values(r.data).every(v => typeof v === 'string'))) {
      errors.push('Ungültige Registerdatensätze gefunden.');
    } else if (new Set(recIds).size !== recIds.length) {
      errors.push('Doppelte Datensatz-IDs in den Registern.');
    }

    const groups = [...catalog.groups, ...(state.customGroups || [])];
    if (new Set(groups.map(g => g.id)).size !== groups.length) {
      errors.push('Doppelte Themenbereichs-IDs.');
    }
    const questions = [...catalog.questions, ...(state.customQuestions || [])];
    if (new Set(questions.map(q => q.id)).size !== questions.length) {
      errors.push('Doppelte Fragen-IDs.');
    }
    if (questions.some(q => !groups.some(g => g.id === q.group))) {
      errors.push('Frage verweist auf unbekannten Themenbereich.');
    }

    const v6 = state.v6 || {};
    if (Array.isArray(v6.interests)) {
      for (const item of v6.interests) {
        if (!isPlainObject(item) || !VALID_ID_RE.test(item.id || '') || !['motivation', 'experience', 'ambition'].every(f => RATING_OK(item[f] ?? ''))) {
          errors.push('Ungültige Interessen-Bewertung (erlaubt: leer oder 0–5).');
          break;
        }
      }
    }
    if (isPlainObject(v6.branches)) {
      for (const [k, val] of Object.entries(v6.branches)) {
        if (!BRANCH_RULES.some(b => b.id === k) || !['', 'yes', 'no', 'unknown'].includes(val)) {
          errors.push(`Ungültige Branch-Einstufung: ${k}`);
          break;
        }
      }
    }

    const links = v6.links || {};
    for (const [k, target] of Object.entries(links)) {
      if (k === target) { errors.push(`Selbstverweis nicht zulässig: ${k}`); break; }
      const seen = new Set([k]);
      let cur = target;
      while (cur) {
        if (seen.has(cur)) { errors.push(`Zyklischer Querverweis bei ${k}`); break; }
        seen.add(cur);
        cur = links[cur];
      }
    }

    const orgs = [...catalog.orgs, ...(state.customOrgs || [])];
    const validKeys = new Set(
      questions.flatMap(q => q.group === 'C' ? orgs.map((_, i) => `${q.id}@${i}`) : [q.id])
    );
    const orphans = Object.keys(state.answers).filter(k => !validKeys.has(k));
    if (orphans.length) {
      warnings.push(`${orphans.length} Antwort(en) ohne aktuelle Katalogfrage (Altbestand) bleiben geschützt erhalten.`);
    }
  } catch (err) {
    errors.push(`Schema-Prüfung fehlgeschlagen: ${err.message}`);
  }

  return { errors, warnings };
}

export function summarizeForDiff(state) {
  return {
    appVersion: state.appVersion || 1,
    updated: state.updated || 'Unbekannt',
    answers: Object.keys(state.answers || {}).length,
    records: Object.values(state.records || {}).reduce((acc, arr) => acc + (Array.isArray(arr) ? arr.length : 0), 0),
    mediaAssets: (state.v7?.mediaAssets || []).length,
    claims: (state.v5?.claims || []).length,
    excerpts: (state.v5?.excerpts || []).length,
    jobs: (state.v5?.jobs || []).length,
    values: (state.v6?.values || []).length,
    interests: (state.v6?.interests || []).length,
    xp: state.v7?.gamification?.totalXp ?? (Object.keys(state.game?.earned || {}).length * 10),
    history: (state.v6?.history || []).length + Number(state.v6?.archivedHistoryCount || 0)
  };
}

export function diffStates(currentState, incomingState) {
  const curA = currentState.answers || {};
  const incA = incomingState.answers || {};
  const removed = Object.keys(curA).filter(k => !Object.hasOwn(incA, k));
  const added = Object.keys(incA).filter(k => !Object.hasOwn(curA, k));
  const changed = Object.keys(curA).filter(k => Object.hasOwn(incA, k) && JSON.stringify(curA[k]) !== JSON.stringify(incA[k]));

  return {
    current: summarizeForDiff(currentState),
    incoming: summarizeForDiff(incomingState),
    removed,
    added,
    changed
  };
}
