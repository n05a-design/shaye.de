// V7 Local Job Requirement Extractor, Synonym/Evidence Matcher & Semantic Redundancy Scanner.
// Zero fake percentage scores: every finding points to concrete evidence IDs or marks items as open.

import { JOB_SYNONYMS, SEMANTIC_CLUSTERS, SHORT_DOMAIN_TOKENS } from '../data/semantics.js';
import { isUsableAnswer, LEVELS } from './migration.js';

const STOP_WORDS = new Set(
  ('ich du mein meine meiner meinem meinen mir mich dich dein deine deiner deinen ' +
   'der die das den dem des ein eine einer einem einen und oder sowie mit von zu für ' +
   'in im am auf an als aus bei über welche welcher welchen was wie wann warum wo ' +
   'habe hast hat haben bin bist ist sind wurde wurden werden soll sollte kann kannst ' +
   'können möchte möchtest möchten').split(' ')
);

// Fixed lexical tokenizer: preserves 2-char domain acronyms (UX, UI, KI, AI, 3D, etc.)
export function tokenizeTitle(text) {
  const raw = String(text || '')
    .toLowerCase()
    .normalize('NFKC')
    .match(/[\p{L}\p{N}]+/gu) || [];

  const out = new Set();
  for (const w of raw) {
    if (STOP_WORDS.has(w)) continue;
    if (w.length <= 2 && !SHORT_DOMAIN_TOKENS.has(w)) continue;
    const stemmed = w.length > 5 ? w.replace(/(ungen|en|er|es|e|s)$/, '') : w;
    out.add(stemmed);
  }
  return out;
}

export function jaccardSimilarity(setA, setB) {
  if (!setA.size || !setB.size) return 0;
  let common = 0;
  for (const t of setA) if (setB.has(t)) common++;
  return common / (setA.size + setB.size - common);
}

export function scanLexicalPairs(questions, threshold = 0.52) {
  const rows = questions.map(q => ({ q, tokens: tokenizeTitle(q.title) }));
  const pairs = [];
  for (let i = 0; i < rows.length; i++) {
    for (let j = i + 1; j < rows.length; j++) {
      const a = rows[i];
      const b = rows[j];
      if (a.q.kind !== b.q.kind) continue;
      const score = jaccardSimilarity(a.tokens, b.tokens);
      if (score >= threshold) {
        pairs.push({ a: a.q.id, b: b.q.id, score });
      }
    }
  }
  return pairs.sort((x, y) => y.score - x.score);
}

export function getSemanticClustersWithState(state, catalog) {
  const qMap = new Map([...catalog.questions, ...(state.customQuestions || [])].map(q => [q.id, q]));
  return SEMANTIC_CLUSTERS.map(cluster => {
    const items = cluster.ids
      .map(id => {
        const q = qMap.get(id);
        if (!q) return null;
        const key = q.group === 'C' ? `${q.id}@0` : q.id;
        const ans = state.answers?.[key];
        return { id, q, key, answered: isUsableAnswer(ans), ans };
      })
      .filter(Boolean);
    const answeredCount = items.filter(x => x.answered).length;
    return { ...cluster, items, answeredCount };
  });
}

// Local Job Ad Extractor: splits job posting lines/bullets into structured requirements
export function extractJobRequirements(adText) {
  const reqs = [];
  const seen = new Set();
  let currentSectionPriority = 'Ungeklärt';

  for (const rawLine of String(adText || '').split(/\r?\n/)) {
    const isBulleted = /^\s*[•\-*–—]/.test(rawLine);
    const line = rawLine.replace(/^[\s•\-*–—\d.)]+/, '').trim();
    if (line.length < 6 || line.length > 260) continue;
    const lower = line.toLowerCase();
    const isHeaderLike = !isBulleted && line.length < 48 && /:$/.test(line);

    // Section header heuristics
    if (isHeaderLike && /(dein profil|was du mitbringst|anforderungen|requirements|qualifications|must-have|voraussetzungen)/.test(lower)) {
      currentSectionPriority = 'Muss';
      continue;
    }
    if (isHeaderLike && /(nice to have|wünschenswert|bonus|von vorteil|pluspunkt)/.test(lower)) {
      currentSectionPriority = 'Kann';
      continue;
    }
    if (isHeaderLike && /(deine aufgaben|was dich erwartet|responsibilities|aufgaben|wir bieten|benefits)/.test(lower)) {
      currentSectionPriority = 'Ungeklärt';
      continue;
    }

    // Only extract actionable requirement-like lines or lines matching known skill terms
    const hasActionCue = /(erfahrung|kenntnisse|sicherer umgang|führung|verantwortung|studium|ausbildung|portfolio|mindestens|fließend|verhandlungssicher|expertise|skills|ability|proven|jahre)/i.test(line);
    const matchesSyn = JOB_SYNONYMS.some(s => s.terms.some(t => lower.includes(t)));
    if (!hasActionCue && !matchesSyn && currentSectionPriority === 'Ungeklärt') continue;

    const norm = lower.replace(/\s+/g, ' ');
    if (seen.has(norm)) continue;
    seen.add(norm);

    let priority = currentSectionPriority;
    if (/(zwingend|muss|erforderlich|vorausgesetzt|mindestens|verhandlungssicher|required)/.test(lower)) priority = 'Muss';
    else if (/(wünschenswert|von vorteil|nice to have|idealerweise|optional|plus)/.test(lower)) priority = 'Kann';
    else if (priority === 'Ungeklärt') priority = 'Muss';

    reqs.push({ requirement: line, priority });
    if (reqs.length >= 25) break;
  }

  return reqs;
}

export function matchRequirementLocally(requirementText, state, catalog) {
  const lower = String(requirementText || '').toLowerCase();
  const matchedThemes = JOB_SYNONYMS.filter(group =>
    group.terms.some(term => {
      if (term.length <= 3) {
        return new RegExp(`(^|[^\\p{L}\\p{N}])${term}([^\\p{L}\\p{N}]|$)`, 'iu').test(lower);
      }
      return lower.includes(term);
    })
  );

  const evidenceIds = [];
  let hasStrongProof = false;
  let hasSelfReport = false;
  const notes = [];

  for (const theme of matchedThemes) {
    notes.push(theme.label);
    for (const qId of theme.skillIds) {
      const ans = state.answers?.[qId] || state.answers?.[`${qId}@0`];
      if (isUsableAnswer(ans)) {
        evidenceIds.push(qId);
        const lvlIdx = LEVELS.indexOf(ans.level || '');
        const hasDoc = Boolean(ans.source?.trim()) && ['Originalbeleg', 'Fremdbestätigung', 'Mess-/Testnachweis'].includes(ans.evidence);
        if (hasDoc || lvlIdx >= 4) hasStrongProof = true;
        else hasSelfReport = true;
      }
    }
  }

  // Also scan projects (tools, role, strategic approach, product stack)
  const allProjects = [
    ...(state.records['Berufliche Projekte'] || []),
    ...(state.records['Unabhängige Projekte'] || [])
  ];
  const words = [...tokenizeTitle(requirementText)];
  for (const prj of allProjects) {
    const blob = JSON.stringify(prj.data || {}).toLowerCase();
    const hits = words.filter(w => w.length >= 4 && blob.includes(w));
    if (hits.length >= 1) {
      evidenceIds.push(prj.id);
      if ((state.v7?.projectMeta?.[prj.id]?.assetIds?.length || 0) > 0 || prj.data?.Endergebnis?.trim()) {
        hasStrongProof = true;
      } else {
        hasSelfReport = true;
      }
    }
  }

  // Also scan visual media asset tags/titles
  for (const asset of (state.v7?.mediaAssets || [])) {
    const blob = `${asset.title} ${asset.collection} ${(asset.tags || []).join(' ')}`.toLowerCase();
    if (words.some(w => w.length >= 4 && blob.includes(w))) {
      evidenceIds.push(asset.id);
      if (asset.rights && asset.rights !== 'Ungeklärt' && asset.rights !== 'Gesperrt') {
        hasStrongProof = true;
      } else {
        hasSelfReport = true;
      }
    }
  }

  const uniqueIds = [...new Set(evidenceIds)].slice(0, 8);
  let status = 'Offen';
  if (hasStrongProof) status = 'Vorhandener Nachweis';
  else if (hasSelfReport || uniqueIds.length > 0) status = 'Zu prüfen';
  else if (matchedThemes.length > 0) status = 'Nicht belegt';

  return {
    status,
    evidence: uniqueIds.join(', '),
    matchedThemes: notes,
    note: matchedThemes.length
      ? `Themenbezug: ${notes.join(', ')}${uniqueIds.length ? '' : ' (bisher ohne hinterlegte Profil- oder Projektbelege)'}`
      : 'Kein automatischer Keyword-Treffer – manuell anhand deiner Erfahrung einordnen.'
  };
}
