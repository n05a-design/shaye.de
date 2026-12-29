// Gamification 3.0: Unified, idempotent progress tracking across all Studio activities.
// Never locks any feature; reflects real engagement without rating professional talent.

export const V7_LEVELS = [
  { level: 1, name: 'Explorer', minXp: 0, desc: 'Persönlichkeit, Werte und Interessen entdecken' },
  { level: 2, name: 'Creator', minXp: 150, desc: 'Kompetenzen und visuelle Arbeitsproben erfassen' },
  { level: 3, name: 'Architect', minXp: 400, desc: 'Projekte, Belege und Wissen verbinden' },
  { level: 4, name: 'Curator', minXp: 750, desc: 'Eigenes Portfolio gezielt kuratieren' },
  { level: 5, name: 'Strategist', minXp: 1200, desc: 'Karrierewege und Stellenangebote analysieren' },
  { level: 6, name: 'Master Profile', minXp: 1800, desc: 'Überprüftes, einsatzbereites Profil & Unterlagen' }
];

export const XP_RULES = {
  ANSWER: 10,
  INTEREST: 10,
  ASSET: 15,
  SKILL_PROOF: 20,
  VALUES_COMPLETE: 30,
  PROJECT_CORE: 30,
  CLAIM_ACCEPTED: 20,
  CASE_STUDY: 100,
  PORTFOLIO_COLLECTION: 100,
  DOC_READY: 100
};

export function localDay(date = new Date()) {
  return [
    date.getFullYear(),
    String(date.getMonth() + 1).padStart(2, '0'),
    String(date.getDate()).padStart(2, '0')
  ].join('-');
}

// Idempotent milestone award: never awards twice for the same key (even after delete + re-create).
export function awardMilestone(state, milestoneKey, xp, label) {
  const g = state.v7.gamification;
  if (g.awarded[milestoneKey]) return false;

  const now = new Date().toISOString();
  const day = localDay();
  g.awarded[milestoneKey] = { xp, at: now, label };
  if (!g.activityDays.includes(day)) g.activityDays.push(day);
  g.totalXp = Object.values(g.awarded).reduce((s, item) => s + (Number(item?.xp) || 0), 0);

  // Keep V5/V6 game.earned mirror in sync for answer:* milestones
  if (milestoneKey.startsWith('answer:')) {
    const qKey = milestoneKey.slice(7);
    if (!state.game.earned[qKey]) {
      state.game.earned[qKey] = { day, at: now };
    }
  }
  return true;
}

export function computeStreak(activityDays = []) {
  const set = new Set(activityDays);
  const today = localDay();
  const d = new Date();
  if (!set.has(today)) d.setDate(d.getDate() - 1);
  let streak = 0;
  while (set.has(localDay(d))) {
    streak++;
    d.setDate(d.getDate() - 1);
  }
  return streak;
}

export function getGamificationStats(state) {
  const g = state.v7.gamification;
  const totalXp = Object.values(g.awarded || {}).reduce((s, item) => s + (Number(item?.xp) || 0), 0);
  let currentLevel = V7_LEVELS[0];
  let nextLevel = V7_LEVELS[1] || null;
  for (let i = 0; i < V7_LEVELS.length; i++) {
    if (totalXp >= V7_LEVELS[i].minXp) {
      currentLevel = V7_LEVELS[i];
      nextLevel = V7_LEVELS[i + 1] || null;
    }
  }
  const today = localDay();
  const todaySteps = Object.values(g.awarded || {}).filter(x => typeof x?.at === 'string' && x.at.startsWith(today)).length;
  const span = nextLevel ? nextLevel.minXp - currentLevel.minXp : 1;
  const intoLevel = nextLevel ? totalXp - currentLevel.minXp : 1;

  return {
    enabled: state.game?.enabled !== false,
    xp: totalXp,
    level: currentLevel.level,
    levelName: currentLevel.name,
    levelDesc: currentLevel.desc,
    nextLevel,
    progressToNext: nextLevel ? Math.min(100, Math.round((intoLevel / span) * 100)) : 100,
    xpRemaining: nextLevel ? Math.max(0, nextLevel.minXp - totalXp) : 0,
    streak: computeStreak(g.activityDays),
    todaySteps,
    goal: state.game?.goal || 5,
    milestoneCount: Object.keys(g.awarded || {}).length
  };
}

export function evaluateActivityMilestones(state) {
  const awardedNow = [];
  const tryAward = (key, xp, label) => {
    if (awardMilestone(state, key, xp, label)) awardedNow.push({ key, xp, label });
  };

  // Values complete (>= 3 prioritized values + conflict reflection)
  if ((state.v6.values || []).length >= 3 && (state.v6.valueNotes || '').trim().length >= 10) {
    tryAward('values-complete', XP_RULES.VALUES_COMPLETE, 'Werte-Kompass abgeschlossen');
  }

  // Interests documented
  for (const item of (state.v6.interests || [])) {
    if (item.title?.trim() && item.motivation !== '' && item.ambition !== '') {
      tryAward(`interest:${item.id}`, XP_RULES.INTEREST, `Interesse · ${item.title}`);
    }
  }

  // Skill connected with evidence
  for (const [key, ans] of Object.entries(state.answers || {})) {
    if (ans?.level && ans?.source?.trim() && ['Originalbeleg', 'Fremdbestätigung', 'Mess-/Testnachweis'].includes(ans.evidence)) {
      tryAward(`skill-proof:${key}`, XP_RULES.SKILL_PROOF, `Kompetenzbeleg · ${key}`);
    }
  }

  // Visual Media Assets fully documented
  for (const asset of (state.v7.mediaAssets || [])) {
    if (asset.title?.trim() && asset.collection && asset.rights && asset.rights !== 'Ungeklärt') {
      tryAward(`asset:${asset.id}`, XP_RULES.ASSET, `Arbeitsprobe · ${asset.title}`);
    }
  }

  // Projects: Step 1 core & Step 5 full Case Study
  for (const regName of ['Berufliche Projekte', 'Unabhängige Projekte']) {
    for (const rec of (state.records[regName] || [])) {
      const d = rec.data || {};
      const meta = state.v7.projectMeta?.[rec.id] || {};
      if (d.Projektname?.trim() && (d['Meine Rolle']?.trim() || d['Eigener Entwicklungsanteil']?.trim() || d.Ausgangssituation?.trim() || d.Produktidee?.trim())) {
        tryAward(`project-core:${rec.id}`, XP_RULES.PROJECT_CORE, `Projektgrunddaten · ${d.Projektname}`);
      }
      const hasResult = !!(d.Endergebnis?.trim() || d['Messbare Resultate, sofern nachweisbar']?.trim() || d['Aktueller Entwicklungsstand']?.trim());
      const hasProcess = !!(d['Strategischer Ansatz']?.trim() || d['Kreatives Konzept']?.trim() || d['Produktstrategie']?.trim() || d.Erkenntnisse?.trim());
      if (d.Projektname?.trim() && hasResult && hasProcess && (meta.assetIds?.length || 0) > 0) {
        tryAward(`case-study:${rec.id}`, XP_RULES.CASE_STUDY, `Case Study · ${d.Projektname}`);
      }
    }
  }

  // Claims accepted
  for (const c of (state.v5.claims || [])) {
    if (c.status === 'Angenommen' && c.refs?.length > 0) {
      tryAward(`claim-accepted:${c.id}`, XP_RULES.CLAIM_ACCEPTED, `Aussage geprüft · ${c.id}`);
    }
  }

  // Portfolio Collections (>= 2 assets + title)
  for (const col of (state.v7.portfolioCollections || [])) {
    if (col.title?.trim() && (col.assetIds?.length || 0) >= 2) {
      tryAward(`portfolio-collection:${col.id}`, XP_RULES.PORTFOLIO_COLLECTION, `Portfolio · ${col.title}`);
    }
  }

  // Documents ready (CV or About)
  const doc = state.v7.documents || {};
  if (state.identity?.fullName?.trim() && (state.records.Timeline || []).length >= 1) {
    tryAward('doc-ready:cv', XP_RULES.DOC_READY, 'Lebenslauf-Grundlage vollständig');
  }
  if ((doc.aboutShort?.trim() || doc.aboutMedium?.trim()) && (state.v6.values || []).length >= 3) {
    tryAward('doc-ready:profile', XP_RULES.DOC_READY, 'Profil-Pass & Über-mich bereit');
  }

  return awardedNow;
}

export function getBadges(state, stats) {
  const mediaCount = (state.v7.mediaAssets || []).length;
  const projectCount = (state.records['Berufliche Projekte'] || []).length + (state.records['Unabhängige Projekte'] || []).length;
  const jobsCount = (state.v5.jobs || []).length;
  const answersCount = Object.values(state.answers || {}).filter(a => a && ((a.answer || '').trim() || (a.level || '').trim())).length;

  return [
    { id: 'b-first', icon: '✦', title: 'Erster Impuls', desc: 'Erste Antwort oder Arbeitsprobe erfasst', earned: stats.milestoneCount >= 1 },
    { id: 'b-ten', icon: '◈', title: '10 Bausteine', desc: 'Mindestens 10 Antworten ausgefüllt', earned: answersCount >= 10 },
    { id: 'b-values', icon: '◎', title: 'Werte-Kompass', desc: 'Mindestens 3 Werte & Zielkonflikte definiert', earned: Boolean(state.v7.gamification.awarded['values-complete']) },
    { id: 'b-gallery', icon: '▣', title: 'Visuelle Sammlung', desc: 'Mindestens 3 Arbeitsproben hochgeladen', earned: mediaCount >= 3 },
    { id: 'b-case', icon: '❖', title: 'Case Study Autor', desc: 'Erstes Projekt mit Medien & Wirkung aufgebaut', earned: projectCount >= 1 && Object.keys(state.v7.gamification.awarded).some(k => k.startsWith('case-study:')) },
    { id: 'b-streak', icon: '↗', title: '3-Tage-Rhythmus', desc: 'An 3 aufeinanderfolgenden Tagen gearbeitet', earned: stats.streak >= 3 },
    { id: 'b-explore', icon: '⚑', title: 'Markt-Strategie', desc: 'Erste Stellenakte im Stellenabgleich geprüft', earned: jobsCount >= 1 },
    { id: 'b-master', icon: '★', title: 'Bewerbungsbereit', desc: 'Level 4 (Curator) oder höher erreicht', earned: stats.level >= 4 }
  ];
}
