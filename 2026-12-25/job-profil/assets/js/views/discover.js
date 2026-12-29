// Area 01 Discover:
// - Fokus-Mission (1 question at a time, tailored inputs, collapsible advanced drawer, zero review-gate block)
// - Werte & Motivation (Ranking + Conflict Notes + Interests + 6x6 Matrix)
// - Kompetenzbaum (137 skills with passion/ambition/level/evidence picker)
// - Präferenzen (12 bipolar scales)
// - Fragen-Archiv & Semantische Cluster (3 tiers Core/Guided/Expert 463, paginated 20/page, semantic clusters + fixed similarity)

import {
  BRANCH_RULES,
  CORE_CONFIG_MAP,
  CORE_ID_SET,
  DISCOVERY_MODES,
  DISCOVERY_VALUES,
  FOLLOWUP_RULES
} from '../../data/semantics.js';
import { apiCreateCheckpoint } from '../api.js';
import { renderContextualBackupBar } from '../backup-menu.js';
import { esc } from '../exporters.js';
import { getGamificationStats } from '../gamification.js';
import { getSemanticClustersWithState, scanLexicalPairs } from '../matcher.js';
import { EVIDENCE_TYPES, isAnswered, isUsableAnswer, LEVELS, PRIORITIES, PROFILE_VIS, STATUSES } from '../migration.js';
import {
  allQuestions,
  answerStatus,
  confirmAnswerStep,
  endEditSession,
  nextRegisterId,
  questionInstances,
  scheduleSave,
  Store,
  updateResumeState
} from '../state.js';
import { openReferencePicker, showToast } from '../ui.js';

const SUB_TABS = [
  ['mission', 'Fokus-Mission'],
  ['values', 'Werte & Motivation'],
  ['skills', 'Kompetenzbaum'],
  ['preferences', 'Präferenzen'],
  ['archive', 'Fragen-Archiv (463)']
];

let missionFilterSkillGroup = 'Alle';
let missionSkillSearch = '';
let missionStepIndex = 0;

function getModeQueue() {
  const s = Store.state;
  const mode = s.v6.mode || 'Core Discovery (40)';
  const ins = questionInstances();
  const groupFilters = {
    'Guided Discovery': ['A', 'B', 'C', 'H', 'I', 'J', 'K', 'AA', 'AB', 'AC', 'AD', 'AE', 'AF'],
    'Creative Director': ['C', 'D', 'E', 'G', 'Q', 'R', 'S', 'U', 'V', 'W', 'X', 'Y', 'Z'],
    'Portfolio Discovery': ['K', 'L', 'M', 'O', 'P', 'U', 'Z'],
    'Technology Discovery': ['F', 'L', 'S', 'T', 'X']
  };

  let pool;
  if (mode === 'Core Discovery (40)') {
    pool = ins.filter(x => CORE_ID_SET.has(x.q.id));
  } else if (mode === 'Evidence Review') {
    pool = ins.filter(x => {
      const a = s.answers[x.key];
      return isUsableAnswer(a) && (!a.source?.trim() || !['Originalbeleg', 'Fremdbestätigung', 'Mess-/Testnachweis'].includes(a.evidence));
    });
  } else if (mode === 'Gap Discovery') {
    pool = ins.filter(x => !isAnswered(s.answers[x.key]) || ['Teilweise erfasst', 'Erfasst, aber ungeprüft'].includes(answerStatus(s.answers[x.key])));
  } else if (groupFilters[mode]) {
    pool = ins.filter(x => groupFilters[mode].includes(x.q.group));
  } else {
    pool = ins;
  }

  // Apply fixed branch prioritization (both group priority AND explicit question IDs)
  const prefGroups = new Set();
  const deferGroups = new Set();
  const prefIds = new Set();
  const deferIds = new Set();

  for (const rule of BRANCH_RULES) {
    const val = s.v6.branches?.[rule.id];
    if (val === 'yes') {
      rule.yesGroups.forEach(g => prefGroups.add(g));
      rule.noGroups.forEach(g => deferGroups.add(g));
      rule.yesIds.forEach(id => prefIds.add(id));
      rule.noIds.forEach(id => deferIds.add(id));
    } else if (val === 'no') {
      rule.noGroups.forEach(g => prefGroups.add(g));
      rule.yesGroups.forEach(g => deferGroups.add(g));
      rule.noIds.forEach(id => prefIds.add(id));
      rule.yesIds.forEach(id => deferIds.add(id));
    }
  }

  const eligible = pool.filter(x => mode === 'Evidence Review' || mode === 'Gap Discovery' || !isAnswered(s.answers[x.key]));
  const visits = s.v6.visits?.[mode] || {};
  const score = x => {
    let sc = 0;
    if (prefIds.has(x.q.id)) sc -= 30;
    else if (deferIds.has(x.q.id)) sc += 25;
    if (prefGroups.has(x.q.group)) sc -= 10;
    else if (deferGroups.has(x.q.group) && !prefGroups.has(x.q.group)) sc += 10;
    sc += (PRIORITIES.indexOf(x.q.priority) < 0 ? 2 : PRIORITIES.indexOf(x.q.priority)) * 2;
    return sc;
  };

  return eligible.sort((a, b) =>
    Number(Boolean(visits[a.key])) - Number(Boolean(visits[b.key])) ||
    score(a) - score(b)
  );
}

export function renderDiscover(container, subTab = 'mission') {
  const activeTab = SUB_TABS.some(([id]) => id === subTab) ? subTab : 'mission';
  const navHtml = `
    <div class="eyebrow">01 DISCOVER · PERSÖNLICHKEIT & REFLEXION</div>
    <h1>Verstehe, was dich antreibt.</h1>
    <div class="subnav" role="navigation" aria-label="Discover Bereiche">
      ${SUB_TABS.map(([id, label]) => `
        <button data-sub="${id}" ${activeTab === id ? 'aria-current="page"' : ''}>${esc(label)}</button>
      `).join('')}
    </div>
  `;

  container.innerHTML = navHtml + '<div id="discover-body"></div>';
  container.querySelectorAll('.subnav button').forEach(btn => {
    btn.addEventListener('click', () => {
      Store.route.sub = btn.dataset.sub;
      renderDiscover(container, btn.dataset.sub);
    });
  });

  const body = container.querySelector('#discover-body');
  if (activeTab === 'mission') renderMissionView(body);
  else if (activeTab === 'values') renderValuesView(body);
  else if (activeTab === 'skills') renderSkillsView(body);
  else if (activeTab === 'preferences') renderPreferencesView(body);
  else renderArchiveView(body);
}

function renderTailoredInput(item, ans) {
  const cfg = CORE_CONFIG_MAP[item.q.id];
  const inputType = item.q.kind === 'skill' ? 'skill' : item.q.kind === 'scale' ? 'scale' : (cfg?.inputType || 'text');
  const currentText = ans.answer || '';
  const selectedTokens = new Set(currentText.split(/[\n,;]+/).map(x => x.trim()).filter(Boolean));

  let html = '';

  if (inputType === 'chips' || inputType === 'multichoice' || inputType === 'aesthetic' || inputType === 'scenario') {
    const presets = cfg?.presets || [];
    if (presets.length) {
      html += `
        <div class="tiny" style="margin-top:4px">Schnellauswahl (klicken zum Übernehmen/Entfernen):</div>
        <div class="chip-picker">
          ${presets.map(p => `
            <button type="button" class="chip-toggle" data-chip-preset="${esc(p)}" aria-pressed="${selectedTokens.has(p) ? 'true' : 'false'}">${esc(p)}</button>
          `).join('')}
        </div>
      `;
    }
  }

  if (inputType === 'scale' && item.q.poles) {
    html += `
      <div class="field" style="margin-top:8px">
        <span>Deine Tendenz (beide Pole sind gleichwertig)</span>
        <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--muted)">
          <span>1 · ${esc(item.q.poles[0])}</span>
          <span>5 · ${esc(item.q.poles[1])}</span>
        </div>
        <div class="scale-track-ui">
          ${['1', '2', '3', '4', '5'].map(v => `
            <button type="button" class="scale-btn" data-scale-val="${v}" aria-pressed="${ans.level === v ? 'true' : 'false'}">${v}</button>
          `).join('')}
        </div>
        <div class="actions-row" style="margin-top:4px">
          <button type="button" class="sm ${ans.level === 'situationsabhängig' ? 'primary' : ''}" data-scale-val="situationsabhängig">Situationsabhängig / beide Pole</button>
          <button type="button" class="sm ${ans.level === 'keine passende Skala' ? 'primary' : ''}" data-scale-val="keine passende Skala">Keine passende Skala</button>
        </div>
      </div>
    `;
  }

  if (inputType === 'skill') {
    const skillExt = Store.state.v6.skills?.[item.key] || { passion: '', ambition: '' };
    html += `
      <div class="fields-grid" style="margin-top:8px">
        <label class="field">Erfahrungsstand
          <select id="missionSkillLevel">
            ${LEVELS.map(l => `<option value="${esc(l)}" ${ans.level === l ? 'selected' : ''}>${esc(l || 'Bitte auswählen')}</option>`).join('')}
          </select>
        </label>
        <label class="field">Letzte praktische Nutzung
          <input type="text" id="missionSkillLast" value="${esc(ans.last || '')}" placeholder="z. B. 2026 / laufend">
        </label>
        <label class="field">Leidenschaft / Freude (0–5)
          <select id="missionSkillPassion">
            ${['', '0', '1', '2', '3', '4', '5'].map(v => `<option value="${v}" ${skillExt.passion === v ? 'selected' : ''}>${v === '' ? 'Offen' : v + ' / 5'}</option>`).join('')}
          </select>
        </label>
        <label class="field">Zukunftswunsch / Ambition (0–5)
          <select id="missionSkillAmbition">
            ${['', '0', '1', '2', '3', '4', '5'].map(v => `<option value="${v}" ${skillExt.ambition === v ? 'selected' : ''}>${v === '' ? 'Offen' : v + ' / 5'}</option>`).join('')}
          </select>
        </label>
      </div>
    `;
  }

  if (inputType === 'timeline') {
    html += `
      <div class="notice" style="margin:8px 0">
        <b>Direkte Station anlegen:</b>
        <div class="fields-grid" style="margin-top:6px">
          <input type="text" id="quickTlOrg" placeholder="Unternehmen / Station">
          <input type="text" id="quickTlPeriod" placeholder="Zeitraum z. B. 03/2021 – laufend">
        </div>
        <button type="button" class="sm" id="quickTlAdd" style="margin-top:8px">+ Station zur Timeline hinzufügen</button>
      </div>
    `;
  }

  if (inputType === 'project-link') {
    const projects = [
      ...(Store.state.records['Berufliche Projekte'] || []),
      ...(Store.state.records['Unabhängige Projekte'] || [])
    ];
    if (projects.length) {
      html += `
        <div class="tiny" style="margin-top:6px">Vorhandene Projekte direkt verknüpfen:</div>
        <div class="chip-picker">
          ${projects.map(p => `<button type="button" class="chip-toggle" data-quick-ref="${esc(p.id)}">+ ${esc(p.id)} · ${esc(p.data?.Projektname || 'Unbenannt')}</button>`).join('')}
        </div>
      `;
    }
  }

  html += `
    <label class="field" style="margin-top:10px">
      <span>${inputType === 'scale' ? 'Warum / In welchem Kontext? (optional)' : inputType === 'skill' ? 'Konkretes Beispiel & eigener Beitrag' : 'Deine Antwort'}</span>
      <textarea id="missionAnswerText" placeholder="${esc(cfg?.placeholder || 'Erzähle frei in eigenen Worten oder Stichpunkten…')}">${esc(currentText)}</textarea>
    </label>
  `;

  if (cfg?.tip) {
    html += `<p class="tiny" style="margin-top:4px">${esc(cfg.tip)}</p>`;
  }
  return html;
}

function renderMissionView(body) {
  const s = Store.state;
  const mode = s.v6.mode || 'Core Discovery (40)';
  const queue = getModeQueue();
  if (s.v6.lastMissionKey && queue.length) {
    const savedIdx = queue.findIndex(x => x.key === s.v6.lastMissionKey);
    if (savedIdx >= 0) missionStepIndex = savedIdx;
  }
  if (missionStepIndex >= queue.length) missionStepIndex = 0;
  const item = queue[missionStepIndex] || null;
  if (item) {
    s.v6.lastMissionKey = item.key;
    updateResumeState({ area: 'discover', sub: 'mission', missionKey: item.key, missionMode: mode });
  }
  const stats = getGamificationStats(s);

  const branchesHtml = `
    <details class="card" style="margin-bottom:14px">
      <summary style="cursor:pointer;font-weight:650">Kontext & Modus anpassen (${esc(mode)} · ${queue.length} offen)</summary>
      <div class="fields-grid" style="margin-top:12px">
        <label class="field">Erfassungsmodus
          <select id="discMode">
            ${DISCOVERY_MODES.map(m => `<option value="${esc(m)}" ${mode === m ? 'selected' : ''}>${esc(m)}</option>`).join('')}
          </select>
        </label>
        <div class="field">
          <span>Aktueller Fortschritt</span>
          <div style="padding-top:8px" class="tiny">${stats.enabled ? `${stats.xp} XP · Level ${stats.level}` : 'Fokusmodus'}</div>
        </div>
      </div>
      <div style="margin-top:12px">
        ${BRANCH_RULES.map(r => `
          <div class="lineitem">
            <span style="font-size:13.5px">${esc(r.title)}</span>
            <select data-branch="${r.id}" style="padding:6px 10px;border-radius:8px;border:1px solid var(--line-strong)">
              ${[['', 'Offen'], ['yes', 'Ja'], ['no', 'Nein'], ['unknown', 'Situationsabhängig']].map(([v, l]) => `
                <option value="${v}" ${(s.v6.branches?.[r.id] || '') === v ? 'selected' : ''}>${l}</option>
              `).join('')}
            </select>
          </div>
        `).join('')}
      </div>
    </details>
  `;

  if (!item) {
    body.innerHTML = branchesHtml + `
      <div class="card empty-state">
        <h2>Alle offenen Schritte in „${esc(mode)}“ bearbeitet!</h2>
        <p class="muted">Wechsle oben den Modus (z. B. Guided Discovery oder Evidence Review), ergänze deine Werte oder lade unter Collect Arbeitsproben hoch.</p>
      </div>
    `;
    bindBranchListeners(body);
    return;
  }

  const ans = s.answers[item.key] || {};
  const followList = FOLLOWUP_RULES[item.q.kind] || FOLLOWUP_RULES.text;
  const existingFollows = Object.entries(s.v6.follow || {}).filter(([, f]) => f.parent === item.key);

  body.innerHTML = branchesHtml + `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
        <div>
          <span class="qid">${esc(item.key)}</span>
          <span class="chip neutral">${esc(item.q.priority)}</span>
          <span class="chip">${esc(mode)}</span>
          ${item.org ? `<span class="chip warn">${esc(item.org)}</span>` : ''}
        </div>
        <span class="tiny tabular">Schritt ${missionStepIndex + 1} von ${queue.length}</span>
      </div>

      <h2 style="font-size:1.35rem;margin:12px 0 8px">${esc(item.q.kind === 'skill' ? `Wie schätzt du deine Kompetenz ein? · ${item.q.title}` : item.q.title)}</h2>

      ${renderTailoredInput(item, ans)}

      <details style="margin-top:14px;border-top:1px solid var(--line);padding-top:10px">
        <summary style="cursor:pointer;font-size:13px;color:var(--muted);font-weight:600">Belege, Status, Vertiefung & Freigabe (optional)</summary>
        <div class="fields-grid" style="margin-top:12px">
          <label class="field">Bearbeitungsstatus
            <select id="missionStatus">
              ${STATUSES.map(st => `<option value="${esc(st)}" ${answerStatus(ans) === st ? 'selected' : ''}>${esc(st)}</option>`).join('')}
            </select>
          </label>
          <label class="field">Nachweisart
            <select id="missionEvidence">
              ${EVIDENCE_TYPES.map(ev => `<option value="${esc(ev)}" ${(ans.evidence || '') === ev ? 'selected' : ''}>${esc(ev || 'Bitte auswählen')}</option>`).join('')}
            </select>
          </label>
          <div class="field full">
            <span>Verknüpfte Projekte / Arbeitsproben / Quellen</span>
            <div style="display:flex;gap:8px">
              <input type="text" id="missionSource" value="${esc(ans.source || '')}" placeholder="z. B. PRJ-001, AST-002">
              <button type="button" id="missionPickRef">Auswählen…</button>
            </div>
          </div>
          <label class="field full">Sichtbarkeit / Vorläufige Markierung
            <select id="missionVis">
              ${PROFILE_VIS.map(v => `<option value="${esc(v)}" ${(ans.visibility || PROFILE_VIS[0]) === v ? 'selected' : ''}>${esc(v)}</option>`).join('')}
            </select>
          </label>
          <label class="field full">Notiz / Begründung bei N/A
            <textarea id="missionNote" class="short" placeholder="Offene Fragen oder Begründung…">${esc(ans.note || '')}</textarea>
          </label>
        </div>

        <div style="margin-top:12px">
          <div class="tiny" style="font-weight:650;margin-bottom:6px">Dynamische Vertiefungsfrage anlegen:</div>
          <div class="actions-row">
            ${followList.map(([rule, prompt]) => `
              <button type="button" class="sm" data-add-follow="${rule}" title="${esc(prompt)}">+ ${esc(rule === 'example' ? 'Konkretes Beispiel' : rule === 'evidence' ? 'Beleg prüfen' : rule === 'contrast' ? 'Gegenbeispiel' : rule === 'context' ? 'Anderer Pol' : 'Zukunftswunsch')}</button>
            `).join('')}
          </div>
          ${existingFollows.length ? `<div class="tiny" style="margin-top:6px">Angelegte Vertiefungen: ${existingFollows.map(([id]) => esc(id)).join(', ')}</div>` : ''}
        </div>
      </details>

      <div class="actions-row" style="justify-content:space-between;margin-top:18px;padding-top:14px;border-top:1px solid var(--line)">
        <div class="actions-row" style="margin:0">
          <button type="button" id="missionPrev" ${missionStepIndex === 0 ? 'disabled' : ''}>← Zurück</button>
          <button type="button" id="missionSkip">Später beantworten</button>
        </div>
        <button type="button" class="primary" id="missionConfirm">
          Bestätigen & Weiter ${stats.enabled ? '· +10 XP' : ''} →
        </button>
      </div>
    </div>
    <div id="missionBackupBar" style="margin-top:12px"></div>
  `;

  renderContextualBackupBar(body.querySelector('#missionBackupBar'), { scopeType: 'sequence', scopeId: mode, label: mode });
  bindBranchListeners(body);

  const ensureAns = () => (Store.state.answers[item.key] ??= {});

  body.querySelectorAll('[data-chip-preset]').forEach(btn => {
    btn.addEventListener('click', () => {
      const a = ensureAns();
      const preset = btn.dataset.chipPreset;
      const list = (a.answer || '').split(/\n/).map(x => x.trim()).filter(Boolean);
      const exists = list.includes(preset);
      const next = exists ? list.filter(x => x !== preset) : [...list, preset];
      a.answer = next.join('\n');
      if (!a.status || a.status === 'Nicht begonnen') a.status = 'In Bearbeitung';
      scheduleSave();
      renderMissionView(body);
    });
  });

  body.querySelectorAll('[data-scale-val]').forEach(btn => {
    btn.addEventListener('click', () => {
      const a = ensureAns();
      a.level = btn.dataset.scaleVal;
      if (!a.status || a.status === 'Nicht begonnen') a.status = 'In Bearbeitung';
      scheduleSave();
      renderMissionView(body);
    });
  });

  body.querySelectorAll('[data-quick-ref]').forEach(btn => {
    btn.addEventListener('click', () => {
      const a = ensureAns();
      const cur = (a.source || '').split(',').map(x => x.trim()).filter(Boolean);
      if (!cur.includes(btn.dataset.quickRef)) cur.push(btn.dataset.quickRef);
      a.source = cur.join(', ');
      scheduleSave();
      const srcEl = body.querySelector('#missionSource');
      if (srcEl) srcEl.value = a.source;
      showToast(`${btn.dataset.quickRef} verknüpft`);
    });
  });

  body.querySelector('#quickTlAdd')?.addEventListener('click', () => {
    const org = body.querySelector('#quickTlOrg').value.trim();
    const period = body.querySelector('#quickTlPeriod').value.trim();
    if (!org) { showToast('Bitte Unternehmen oder Station eingeben.', { type: 'warn' }); return; }
    const [start = '', end = ''] = period.split(/[–-]/).map(x => x.trim());
    const id = nextRegisterId('Timeline');
    (Store.state.records.Timeline ??= []).push({
      id,
      data: { 'Station / Abschluss': org, Organisation: org, 'Beginn (MM/JJJJ)': start, 'Ende (MM/JJJJ oder laufend)': end, Status: 'In Bearbeitung' }
    });
    const a = ensureAns();
    a.answer = `${a.answer ? a.answer + '\n' : ''}${period ? period + ' · ' : ''}${org}`;
    scheduleSave({ immediate: true });
    showToast(`Timeline-Station ${id} gespeichert`);
    renderMissionView(body);
  });

  const textEl = body.querySelector('#missionAnswerText');
  textEl?.addEventListener('input', e => {
    const a = ensureAns();
    a.answer = e.target.value;
    if (a.answer.trim() && (!a.status || a.status === 'Nicht begonnen')) a.status = 'In Bearbeitung';
    scheduleSave();
  });
  textEl?.addEventListener('blur', () => endEditSession());
  textEl?.addEventListener('keydown', e => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
      e.preventDefault();
      body.querySelector('#missionConfirm')?.click();
    }
  });

  body.querySelector('#missionSkillLevel')?.addEventListener('change', e => { ensureAns().level = e.target.value; scheduleSave(); });
  body.querySelector('#missionSkillLast')?.addEventListener('input', e => { ensureAns().last = e.target.value; scheduleSave(); });
  body.querySelector('#missionSkillPassion')?.addEventListener('change', e => {
    (Store.state.v6.skills[item.key] ??= { passion: '', ambition: '' }).passion = e.target.value;
    scheduleSave();
  });
  body.querySelector('#missionSkillAmbition')?.addEventListener('change', e => {
    (Store.state.v6.skills[item.key] ??= { passion: '', ambition: '' }).ambition = e.target.value;
    scheduleSave();
  });

  body.querySelector('#missionStatus')?.addEventListener('change', e => { ensureAns().status = e.target.value; scheduleSave(); });
  body.querySelector('#missionEvidence')?.addEventListener('change', e => { ensureAns().evidence = e.target.value; scheduleSave(); });
  body.querySelector('#missionSource')?.addEventListener('input', e => { ensureAns().source = e.target.value; scheduleSave(); });
  body.querySelector('#missionVis')?.addEventListener('change', e => { ensureAns().visibility = e.target.value; scheduleSave(); });
  body.querySelector('#missionNote')?.addEventListener('input', e => { ensureAns().note = e.target.value; scheduleSave(); });

  body.querySelector('#missionPickRef')?.addEventListener('click', () => {
    openReferencePicker({
      currentValue: ensureAns().source || '',
      onApply: val => {
        ensureAns().source = val;
        scheduleSave({ immediate: true });
        renderMissionView(body);
      }
    });
  });

  body.querySelectorAll('[data-add-follow]').forEach(btn => {
    btn.addEventListener('click', () => {
      if (!isUsableAnswer(ensureAns())) {
        showToast('Bitte erst eine inhaltliche Antwort erfassen.', { type: 'warn' });
        return;
      }
      const rule = btn.dataset.addFollow;
      const found = followList.find(r => r[0] === rule);
      if (!found) return;
      const existingIds = allQuestions().map(q => q.id);
      let n = 1;
      while (existingIds.includes(`Q-X-${String(n).padStart(3, '0')}`)) n++;
      const newId = `Q-X-${String(n).padStart(3, '0')}`;
      // Fix V6 bug: keep org context cleanly in parent group (not forced into P!)
      const targetGroup = item.q.group === 'C' ? 'B' : item.q.group;
      Store.state.customQuestions.push({
        id: newId,
        group: targetGroup,
        title: `${found[1]} (Bezug: ${item.q.title}${item.org ? ' · ' + item.org : ''})`,
        kind: 'text',
        priority: 'P2',
        origin: 'V7 · Vertiefung'
      });
      Store.state.v6.follow[newId] = { parent: item.key, rule };
      scheduleSave({ immediate: true });
      showToast(`Vertiefung ${newId} angelegt`);
      renderMissionView(body);
    });
  });

  body.querySelector('#missionPrev')?.addEventListener('click', () => {
    if (missionStepIndex > 0) {
      missionStepIndex--;
      Store.state.v6.lastMissionKey = queue[missionStepIndex]?.key || '';
      scheduleSave();
    }
    renderMissionView(body);
  });

  body.querySelector('#missionSkip')?.addEventListener('click', () => {
    (Store.state.v6.visits[mode] ??= {})[item.key] = new Date().toISOString();
    const nextQueue = getModeQueue();
    Store.state.v6.lastMissionKey = nextQueue[0]?.key || '';
    missionStepIndex = 0;
    scheduleSave({ immediate: true });
    renderMissionView(body);
  });

  body.querySelector('#missionConfirm')?.addEventListener('click', () => {
    const res = confirmAnswerStep(item.key);
    if (!res.ok) {
      showToast('Bitte eine Antwort, Kompetenzstufe oder einen begründeten Status erfassen.', { type: 'warn' });
      return;
    }
    const nextQueue = getModeQueue();
    Store.state.v6.lastMissionKey = nextQueue[0]?.key || '';
    missionStepIndex = 0;
    scheduleSave({ immediate: true });
    // Create automatic checkpoint every 5 answered steps (non-blocking)
    const answeredTotal = Object.keys(Store.state.answers || {}).length;
    if (answeredTotal > 0 && answeredTotal % 5 === 0) {
      apiCreateCheckpoint({ kind: 'auto', area: 'discover', scopeType: 'sequence', scopeId: mode, title: `Reflexion · ${answeredTotal} Antworten` }).catch(() => {});
    }
    if (res.xpAwarded) showToast('+10 XP · Schritt bestätigt');
    else showToast('Antwort aktualisiert');
    renderMissionView(body);
  });
}

function bindBranchListeners(body) {
  body.querySelector('#discMode')?.addEventListener('change', e => {
    Store.state.v6.mode = e.target.value;
    missionStepIndex = 0;
    Store.state.v6.lastMissionKey = '';
    scheduleSave({ immediate: true });
    renderMissionView(body);
  });
  body.querySelectorAll('[data-branch]').forEach(sel => {
    sel.addEventListener('change', e => {
      Store.state.v6.branches[sel.dataset.branch] = e.target.value;
      missionStepIndex = 0;
      Store.state.v6.lastMissionKey = '';
      scheduleSave({ immediate: true });
      renderMissionView(body);
    });
  });
}

function renderValuesView(body) {
  const s = Store.state;
  const vals = s.v6.values || [];
  const pubValSet = new Set(s.v7.documents.publicValues || []);
  const interests = s.v6.interests || [];

  const matrixInterests = interests.filter(i => i.motivation !== '' && i.ambition !== '');

  body.innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h2>Deine Kernwerte priorisieren</h2>
        <p class="muted">Wähle Werte und sortiere die wichtigsten 3–5 nach oben. Kein Persönlichkeits-Score.</p>
        <div class="chip-picker">
          ${DISCOVERY_VALUES.map(v => `
            <button type="button" class="chip-toggle" data-val-toggle="${esc(v)}" aria-pressed="${vals.includes(v) ? 'true' : 'false'}">${esc(v)}</button>
          `).join('')}
        </div>
        <div style="display:flex;gap:8px;margin-top:10px">
          <input type="text" id="v7CustomVal" placeholder="Eigenen Wert ergänzen…" style="flex:1;padding:8px 10px;border-radius:8px;border:1px solid var(--line-strong)">
          <button type="button" id="v7AddVal">Hinzufügen</button>
        </div>
      </div>

      <div class="card">
        <h2>Reihenfolge & Zielkonflikte</h2>
        ${vals.length ? vals.map((v, idx) => `
          <div class="lineitem">
            <div><span class="qid">${idx + 1}.</span> <b>${esc(v)}</b></div>
            <div class="actions-row" style="margin:0;align-items:center">
              <label class="tiny" style="display:flex;align-items:center;gap:4px;cursor:pointer" title="Im öffentlichen Profil-Pass anzeigen">
                <input type="checkbox" data-val-pub="${esc(v)}" ${pubValSet.has(v) ? 'checked' : ''}> Öffentlich
              </label>
              <button type="button" class="sm" data-val-move="${idx}" data-dir="-1" ${idx === 0 ? 'disabled' : ''}>↑</button>
              <button type="button" class="sm" data-val-move="${idx}" data-dir="1" ${idx === vals.length - 1 ? 'disabled' : ''}>↓</button>
              <button type="button" class="sm" data-val-del="${idx}">×</button>
            </div>
          </div>
        `).join('') : '<div class="empty-state">Noch keine Werte gewählt.</div>'}
        <label class="field" style="margin-top:12px">Zielkonflikte (z. B. Freiheit vs. Sicherheit · bleibt strikt privat)
          <textarea id="v7ValueNotes" class="short" placeholder="Wann wiegt ein Wert schwerer als ein anderer?">${esc(s.v6.valueNotes || '')}</textarea>
        </label>
      </div>
    </div>

    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
        <div>
          <h2>Interessen & Tätigkeiten</h2>
          <p class="muted" style="margin:0">Trenne Motivation (0–5), Erfahrung und Zukunftswunsch. Leer = offen; 0 = bewusst niedrig.</p>
        </div>
        <div style="display:flex;gap:8px">
          <input type="text" id="v7IntTitle" placeholder="Neues Interesse / Thema…" style="padding:8px 10px;border-radius:8px;border:1px solid var(--line-strong)">
          <button type="button" class="primary" id="v7AddInt">+ Interesse</button>
        </div>
      </div>

      <div style="margin-top:14px">
        ${interests.map(item => `
          <div class="card" style="background:var(--surface-alt);margin-bottom:10px">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
              <b>${esc(item.title)} <span class="qid">${esc(item.id)}</span></b>
              <div style="display:flex;align-items:center;gap:10px">
                <label class="tiny" style="display:flex;align-items:center;gap:4px;cursor:pointer">
                  <input type="checkbox" data-int-pub="${esc(item.id)}" ${item.publicApproved === true ? 'checked' : ''}> Im öffentlichen Profil-Pass freigeben
                </label>
                <button type="button" class="sm danger" data-int-del="${esc(item.id)}">Entfernen</button>
              </div>
            </div>
            <div class="fields-grid">
              <label class="field">Kontext
                <select data-int-id="${esc(item.id)}" data-int-field="context">
                  ${['Privat', 'Beruflich', 'Beides', 'Offen'].map(c => `<option value="${c}" ${item.context === c ? 'selected' : ''}>${c}</option>`).join('')}
                </select>
              </label>
              <label class="field">Motivation (0–5)
                <select data-int-id="${esc(item.id)}" data-int-field="motivation">
                  ${['', '0', '1', '2', '3', '4', '5'].map(v => `<option value="${v}" ${item.motivation === v ? 'selected' : ''}>${v === '' ? 'Offen' : v}</option>`).join('')}
                </select>
              </label>
              <label class="field">Erfahrung (0–5)
                <select data-int-id="${esc(item.id)}" data-int-field="experience">
                  ${['', '0', '1', '2', '3', '4', '5'].map(v => `<option value="${v}" ${item.experience === v ? 'selected' : ''}>${v === '' ? 'Offen' : v}</option>`).join('')}
                </select>
              </label>
              <label class="field">Zukunftswunsch (0–5)
                <select data-int-id="${esc(item.id)}" data-int-field="ambition">
                  ${['', '0', '1', '2', '3', '4', '5'].map(v => `<option value="${v}" ${item.ambition === v ? 'selected' : ''}>${v === '' ? 'Offen' : v}</option>`).join('')}
                </select>
              </label>
              <label class="field full">Notiz / Konkrete Beispiele
                <input type="text" data-int-id="${esc(item.id)}" data-int-field="note" value="${esc(item.note || '')}" placeholder="Was fasziniert dich daran?">
              </label>
            </div>
          </div>
        `).join('') || '<div class="empty-state">Noch keine Interessen eingetragen.</div>'}
      </div>
    </div>

    <div class="card">
      <h2>Motivationsmatrix (${matrixInterests.length} vollständig eingeordnet)</h2>
      <p class="tiny">Vertikal: Zukunftswunsch (5 oben → 0 unten) · Horizontal: Motivation (0 links → 5 rechts).</p>
      <div class="matrix-grid">
        ${[5, 4, 3, 2, 1, 0].map(y => `
          <div class="matrix-row">
            <span class="matrix-axis-num">${y}</span>
            ${[0, 1, 2, 3, 4, 5].map(x => `
              <div class="matrix-cell">
                ${matrixInterests.filter(i => Number(i.motivation) === x && Number(i.ambition) === y).map(i => `
                  <span class="matrix-dot">${esc(i.title)}</span>
                `).join('')}
              </div>
            `).join('')}
          </div>
        `).join('')}
        <div class="matrix-row">
          <span></span>
          ${[0, 1, 2, 3, 4, 5].map(x => `<span class="matrix-axis-num">${x}</span>`).join('')}
        </div>
      </div>
    </div>
  `;

  body.querySelectorAll('[data-val-toggle]').forEach(btn => {
    btn.addEventListener('click', () => {
      const v = btn.dataset.valToggle;
      if (s.v6.values.includes(v)) s.v6.values = s.v6.values.filter(x => x !== v);
      else s.v6.values.push(v);
      scheduleSave({ immediate: true });
      renderValuesView(body);
    });
  });

  body.querySelector('#v7AddVal')?.addEventListener('click', () => {
    const val = body.querySelector('#v7CustomVal').value.trim();
    if (!val) return;
    if (!s.v6.values.includes(val)) s.v6.values.push(val);
    scheduleSave({ immediate: true });
    renderValuesView(body);
  });

  body.querySelectorAll('[data-val-move]').forEach(btn => {
    btn.addEventListener('click', () => {
      const i = Number(btn.dataset.valMove);
      const j = i + Number(btn.dataset.dir);
      const arr = s.v6.values;
      if (j >= 0 && j < arr.length) {
        [arr[i], arr[j]] = [arr[j], arr[i]];
        scheduleSave({ immediate: true });
        renderValuesView(body);
      }
    });
  });

  body.querySelectorAll('[data-val-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      const removed = s.v6.values.splice(Number(btn.dataset.valDel), 1)[0];
      if (removed && Array.isArray(s.v7.documents.publicValues)) {
        s.v7.documents.publicValues = s.v7.documents.publicValues.filter(x => x !== removed);
      }
      scheduleSave({ immediate: true });
      renderValuesView(body);
    });
  });

  body.querySelectorAll('[data-val-pub]').forEach(cb => {
    cb.addEventListener('change', () => {
      const set = new Set(s.v7.documents.publicValues || []);
      if (cb.checked) set.add(cb.dataset.valPub);
      else set.delete(cb.dataset.valPub);
      s.v7.documents.publicValues = [...set];
      scheduleSave({ immediate: true });
    });
  });

  body.querySelectorAll('[data-int-pub]').forEach(cb => {
    cb.addEventListener('change', () => {
      const it = s.v6.interests.find(x => x.id === cb.dataset.intPub);
      if (it) {
        it.publicApproved = cb.checked;
        scheduleSave({ immediate: true });
      }
    });
  });

  body.querySelector('#v7ValueNotes')?.addEventListener('input', e => {
    s.v6.valueNotes = e.target.value;
    scheduleSave();
  });

  body.querySelector('#v7AddInt')?.addEventListener('click', () => {
    const title = body.querySelector('#v7IntTitle').value.trim();
    if (!title) { showToast('Bitte Interesse benennen.', { type: 'warn' }); return; }
    const id = `INT-${String(++s.v6.seq).padStart(6, '0')}`;
    s.v6.interests.push({ id, title, context: 'Offen', motivation: '', experience: '', ambition: '', note: '' });
    scheduleSave({ immediate: true });
    renderValuesView(body);
  });

  body.querySelectorAll('[data-int-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.v6.interests = s.v6.interests.filter(x => x.id !== btn.dataset.intDel);
      scheduleSave({ immediate: true });
      renderValuesView(body);
    });
  });

  body.querySelectorAll('[data-int-id]').forEach(el => {
    const evt = el.tagName === 'SELECT' ? 'change' : 'input';
    el.addEventListener(evt, () => {
      const item = s.v6.interests.find(x => x.id === el.dataset.intId);
      if (!item) return;
      item[el.dataset.intField] = el.value;
      scheduleSave();
      if (el.tagName === 'SELECT') renderValuesView(body);
    });
  });
}

function renderSkillsView(body) {
  const s = Store.state;
  const skillRows = questionInstances().filter(x => x.q.kind === 'skill');
  const groups = [...new Set(skillRows.map(x => x.q.group))];
  const qLower = missionSkillSearch.trim().toLowerCase();
  const filtered = skillRows.filter(x =>
    (missionFilterSkillGroup === 'Alle' || x.q.group === missionFilterSkillGroup) &&
    (!qLower || `${x.key} ${x.q.title}`.toLowerCase().includes(qLower))
  );

  const rated = skillRows.filter(x => LEVELS.slice(1).includes(s.answers[x.key]?.level)).length;
  const proven = skillRows.filter(x => s.answers[x.key]?.source?.trim() && ['Originalbeleg', 'Fremdbestätigung', 'Mess-/Testnachweis'].includes(s.answers[x.key]?.evidence)).length;

  body.innerHTML = `
    <div class="grid-3" style="margin-bottom:14px">
      <div class="metric-card"><strong>${skillRows.length}</strong><span>Kompetenzfelder gesamt</span></div>
      <div class="metric-card"><strong>${rated}</strong><span>Eingestufte Erfahrungen</span></div>
      <div class="metric-card"><strong>${proven}</strong><span>Mit Nachweis verknüpft (+20 XP)</span></div>
    </div>

    <div class="toolbar">
      <label class="field" style="min-width:200px">Kompetenzzweig
        <select id="skillGroupFilter">
          <option value="Alle">Alle Zweige</option>
          ${groups.map(g => `<option value="${esc(g)}" ${missionFilterSkillGroup === g ? 'selected' : ''}>${esc(g)} · ${esc(Store.catalog.groups.find(x => x.id === g)?.title || g)}</option>`).join('')}
        </select>
      </label>
      <label class="field" style="flex:1;min-width:200px">Kompetenz suchen
        <input type="search" id="skillSearchInput" value="${esc(missionSkillSearch)}" placeholder="z. B. Typografie, Figma, Führung…">
      </label>
      <span class="tiny">${filtered.length} Felder (max. 30 angezeigt)</span>
    </div>

    ${filtered.slice(0, 30).map(x => {
      const a = s.answers[x.key] || {};
      const ext = s.v6.skills?.[x.key] || { passion: '', ambition: '' };
      return `
        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;margin-bottom:10px">
            <div>
              <span class="qid">${esc(x.key)}</span>
              <h3 style="margin-top:4px">${esc(x.q.title)}</h3>
            </div>
            <button type="button" class="sm" data-skill-pick="${esc(x.key)}">${a.source ? `Beleg: ${esc(a.source)}` : '+ Beleg verknüpfen'}</button>
          </div>
          <div class="fields-grid">
            <label class="field">Erfahrungsstand
              <select data-sk-key="${esc(x.key)}" data-sk-field="level">
                ${LEVELS.map(l => `<option value="${esc(l)}" ${a.level === l ? 'selected' : ''}>${esc(l || 'Offen')}</option>`).join('')}
              </select>
            </label>
            <label class="field">Nachweisart
              <select data-sk-key="${esc(x.key)}" data-sk-field="evidence">
                ${EVIDENCE_TYPES.map(ev => `<option value="${esc(ev)}" ${(a.evidence || '') === ev ? 'selected' : ''}>${esc(ev || 'Unklassifiziert')}</option>`).join('')}
              </select>
            </label>
            <label class="field">Leidenschaft (0–5)
              <select data-sk-ext="${esc(x.key)}" data-sk-field="passion">
                ${['', '0', '1', '2', '3', '4', '5'].map(v => `<option value="${v}" ${ext.passion === v ? 'selected' : ''}>${v === '' ? 'Offen' : v + ' / 5'}</option>`).join('')}
              </select>
            </label>
            <label class="field">Ambition / Zukunft (0–5)
              <select data-sk-ext="${esc(x.key)}" data-sk-field="ambition">
                ${['', '0', '1', '2', '3', '4', '5'].map(v => `<option value="${v}" ${ext.ambition === v ? 'selected' : ''}>${v === '' ? 'Offen' : v + ' / 5'}</option>`).join('')}
              </select>
            </label>
          </div>
        </div>
      `;
    }).join('')}
  `;

  body.querySelector('#skillGroupFilter')?.addEventListener('change', e => {
    missionFilterSkillGroup = e.target.value;
    renderSkillsView(body);
  });

  let timer = null;
  const searchEl = body.querySelector('#skillSearchInput');
  searchEl?.addEventListener('input', e => {
    const pos = e.target.selectionStart;
    missionSkillSearch = e.target.value;
    clearTimeout(timer);
    timer = setTimeout(() => {
      renderSkillsView(body);
      const next = body.querySelector('#skillSearchInput');
      if (next) { next.focus(); next.setSelectionRange(pos, pos); }
    }, 150);
  });

  body.querySelectorAll('[data-sk-key]').forEach(sel => {
    sel.addEventListener('change', () => {
      const a = (s.answers[sel.dataset.skKey] ??= {});
      a[sel.dataset.skField] = sel.value;
      if (sel.value && (!a.status || a.status === 'Nicht begonnen')) a.status = 'In Bearbeitung';
      scheduleSave({ immediate: true });
    });
  });

  body.querySelectorAll('[data-sk-ext]').forEach(sel => {
    sel.addEventListener('change', () => {
      (s.v6.skills[sel.dataset.skExt] ??= { passion: '', ambition: '' })[sel.dataset.skField] = sel.value;
      scheduleSave({ immediate: true });
    });
  });

  body.querySelectorAll('[data-skill-pick]').forEach(btn => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.skillPick;
      const a = (s.answers[key] ??= {});
      openReferencePicker({
        currentValue: a.source || '',
        onApply: val => {
          a.source = val;
          if (val && !a.evidence) a.evidence = 'Originalbeleg';
          scheduleSave({ immediate: true });
          renderSkillsView(body);
        }
      });
    });
  });
}

function renderPreferencesView(body) {
  const s = Store.state;
  const scales = questionInstances().filter(x => x.q.kind === 'scale');
  body.innerHTML = `
    <div class="notice">Zwei gleichwertige Pole – keine psychologische Diagnostik. Wähle eine Tendenz (1–5) oder „Situationsabhängig“.</div>
    ${scales.map(x => {
      const a = s.answers[x.key] || {};
      return `
        <div class="card">
          <span class="qid">${esc(x.key)}</span>
          <h3 style="margin:4px 0 8px">${esc(x.q.title)}</h3>
          <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--muted)">
            <span>1 · ${esc(x.q.poles[0])}</span>
            <span>5 · ${esc(x.q.poles[1])}</span>
          </div>
          <div class="scale-track-ui">
            ${['1', '2', '3', '4', '5'].map(v => `
              <button type="button" class="scale-btn" data-pref-key="${esc(x.key)}" data-pref-val="${v}" aria-pressed="${a.level === v ? 'true' : 'false'}">${v}</button>
            `).join('')}
          </div>
          <div class="actions-row" style="margin-bottom:8px">
            <button type="button" class="sm ${a.level === 'situationsabhängig' ? 'primary' : ''}" data-pref-key="${esc(x.key)}" data-pref-val="situationsabhängig">Situationsabhängig</button>
            <input type="text" data-pref-note="${esc(x.key)}" value="${esc(a.answer || '')}" placeholder="Kontext / Wann passt welcher Pol?" style="flex:1;padding:7px 10px;border-radius:8px;border:1px solid var(--line-strong)">
          </div>
        </div>
      `;
    }).join('')}
  `;

  body.querySelectorAll('[data-pref-key]').forEach(btn => {
    btn.addEventListener('click', () => {
      const a = (s.answers[btn.dataset.prefKey] ??= {});
      a.level = btn.dataset.prefVal;
      if (!a.status || a.status === 'Nicht begonnen') a.status = 'In Bearbeitung';
      scheduleSave({ immediate: true });
      renderPreferencesView(body);
    });
  });

  body.querySelectorAll('[data-pref-note]').forEach(inp => {
    inp.addEventListener('input', () => {
      const a = (s.answers[inp.dataset.prefNote] ??= {});
      a.answer = inp.value;
      scheduleSave();
    });
  });
}

function renderArchiveView(body) {
  const s = Store.state;
  const ui = Store.ui;
  const all = allQuestions();
  const tierQs = ui.archiveTier === 'Core'
    ? all.filter(q => CORE_ID_SET.has(q.id))
    : ui.archiveTier === 'Guided'
      ? all.filter(q => q.priority === 'P1' || CORE_ID_SET.has(q.id))
      : all;

  const qLower = ui.archiveQuery.trim().toLowerCase();
  const filtered = tierQs.filter(q =>
    (ui.archiveGroup === 'Alle' || q.group === ui.archiveGroup) &&
    (!qLower || `${q.id} ${q.title} ${q.group}`.toLowerCase().includes(qLower))
  );

  const pageSize = 20;
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  if (ui.archivePage > totalPages) ui.archivePage = totalPages;
  const pageItems = filtered.slice((ui.archivePage - 1) * pageSize, ui.archivePage * pageSize);

  const clusters = getSemanticClustersWithState(s, Store.catalog);
  const lexicalPairs = scanLexicalPairs(all, 0.55).slice(0, 12);

  body.innerHTML = `
    <div class="toolbar">
      <label class="field">Ebene
        <select id="archTier">
          <option value="Core" ${ui.archiveTier === 'Core' ? 'selected' : ''}>Core Discovery (~42)</option>
          <option value="Guided" ${ui.archiveTier === 'Guided' ? 'selected' : ''}>Guided Discovery (P1 / Kern)</option>
          <option value="Expert" ${ui.archiveTier === 'Expert' ? 'selected' : ''}>Expert Archive (${all.length} Fragen)</option>
        </select>
      </label>
      <label class="field">Themenbereich
        <select id="archGroup">
          <option value="Alle">Alle 32 Bereiche</option>
          ${Store.catalog.groups.map(g => `<option value="${esc(g.id)}" ${ui.archiveGroup === g.id ? 'selected' : ''}>${esc(g.id)} · ${esc(g.title)}</option>`).join('')}
        </select>
      </label>
      <label class="field" style="min-width:190px">Unternehmen (Block C)
        <select id="archScope">
          ${Store.catalog.orgs.map((o, i) => `<option value="${i}" ${ui.archiveScope === i ? 'selected' : ''}>${esc(o)}</option>`).join('')}
        </select>
      </label>
      <label class="field" style="flex:1;min-width:200px">Suchen
        <input type="search" id="archSearch" value="${esc(ui.archiveQuery)}" placeholder="ID, Begriff oder Frage…">
      </label>
    </div>

    <details class="card" style="margin-bottom:14px">
      <summary style="cursor:pointer;font-weight:650">Semantische Themencluster (14) & Redundanz-Check (${lexicalPairs.length} echte Überschneidungen)</summary>
      <p class="tiny" style="margin-top:8px">Verwandte Fragen werden thematisch gebündelt, damit bereits beantwortete Punkte nicht doppelt erfasst werden müssen.</p>
      <div class="grid-2" style="margin-top:10px">
        ${clusters.map(c => `
          <div class="card" style="background:var(--surface-alt);margin:0">
            <div style="display:flex;justify-content:space-between"><b>${esc(c.title)}</b><span class="chip">${c.answeredCount}/${c.items.length}</span></div>
            <p class="tiny">${esc(c.description)}</p>
            <div class="tiny">${c.items.map(x => `<span class="qid" style="${x.answered ? 'text-decoration:underline' : 'opacity:0.65'}">${esc(x.id)}</span>`).join(' · ')}</div>
          </div>
        `).join('')}
      </div>
    </details>

    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
      <span class="tiny">${filtered.length} Fragen gefunden · Seite ${ui.archivePage} von ${totalPages}</span>
      <div class="actions-row" style="margin:0">
        <button type="button" class="sm" id="archPrevPage" ${ui.archivePage <= 1 ? 'disabled' : ''}>← Vorherige</button>
        <button type="button" class="sm" id="archNextPage" ${ui.archivePage >= totalPages ? 'disabled' : ''}>Nächste →</button>
      </div>
    </div>

    ${pageItems.map(q => {
      const slotIndex = (Store.catalog.orgSlots || []).filter(x => !x.hidden)[ui.archiveScope]?.index ?? 0;
      const key = q.group === 'C' ? `${q.id}@${slotIndex}` : q.id;
      const a = s.answers[key] || {};
      return `
        <div class="card">
          <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap">
            <div>
              <span class="qid">${esc(key)}</span>
              <span class="chip neutral">${esc(q.priority)}</span>
              <span class="chip">${esc(q.group)}</span>
              <h3 style="margin-top:5px">${esc(q.title)}</h3>
            </div>
            <select data-arch-key="${esc(key)}" data-arch-field="status" style="padding:6px 8px;border-radius:8px;border:1px solid var(--line-strong);height:fit-content">
              ${STATUSES.map(st => `<option value="${esc(st)}" ${answerStatus(a) === st ? 'selected' : ''}>${esc(st)}</option>`).join('')}
            </select>
          </div>
          ${q.kind === 'skill' ? `
            <label class="field" style="margin-top:8px">Erfahrungsstand
              <select data-arch-key="${esc(key)}" data-arch-field="level">
                ${LEVELS.map(l => `<option value="${esc(l)}" ${a.level === l ? 'selected' : ''}>${esc(l || 'Offen')}</option>`).join('')}
              </select>
            </label>
          ` : ''}
          <label class="field" style="margin-top:8px">Antwort
            <textarea class="short" data-arch-key="${esc(key)}" data-arch-field="answer" placeholder="Notiz oder Antwort…">${esc(a.answer || '')}</textarea>
          </label>
          <div class="actions-row" style="justify-content:space-between">
            <span class="tiny">${a.source ? `Belege: ${esc(a.source)}` : 'Noch keine Beleg-ID'}</span>
            <button type="button" class="sm" data-arch-pick="${esc(key)}">Beleg wählen…</button>
          </div>
        </div>
      `;
    }).join('') || '<div class="empty-state">Keine Fragen in dieser Auswahl.</div>'}
  `;

  body.querySelector('#archTier')?.addEventListener('change', e => { ui.archiveTier = e.target.value; ui.archivePage = 1; renderArchiveView(body); });
  body.querySelector('#archGroup')?.addEventListener('change', e => { ui.archiveGroup = e.target.value; ui.archivePage = 1; renderArchiveView(body); });
  body.querySelector('#archScope')?.addEventListener('change', e => { ui.archiveScope = Number(e.target.value); renderArchiveView(body); });
  body.querySelector('#archPrevPage')?.addEventListener('click', () => { ui.archivePage = Math.max(1, ui.archivePage - 1); renderArchiveView(body); });
  body.querySelector('#archNextPage')?.addEventListener('click', () => { ui.archivePage = Math.min(totalPages, ui.archivePage + 1); renderArchiveView(body); });

  let timer = null;
  body.querySelector('#archSearch')?.addEventListener('input', e => {
    const pos = e.target.selectionStart;
    ui.archiveQuery = e.target.value;
    ui.archivePage = 1;
    clearTimeout(timer);
    timer = setTimeout(() => {
      renderArchiveView(body);
      const next = body.querySelector('#archSearch');
      if (next) { next.focus(); next.setSelectionRange(pos, pos); }
    }, 160);
  });

  body.querySelectorAll('[data-arch-key]').forEach(el => {
    const evt = el.tagName === 'SELECT' ? 'change' : 'input';
    el.addEventListener(evt, () => {
      const a = (s.answers[el.dataset.archKey] ??= {});
      a[el.dataset.archField] = el.value;
      if (el.dataset.archField === 'answer' && el.value.trim() && (!a.status || a.status === 'Nicht begonnen')) {
        a.status = 'In Bearbeitung';
      }
      scheduleSave();
    });
  });

  body.querySelectorAll('[data-arch-pick]').forEach(btn => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.archPick;
      const a = (s.answers[key] ??= {});
      openReferencePicker({
        currentValue: a.source || '',
        onApply: val => { a.source = val; scheduleSave({ immediate: true }); renderArchiveView(body); }
      });
    });
  });
}
