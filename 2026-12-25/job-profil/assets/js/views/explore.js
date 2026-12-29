// Area 04 Explore:
// - Stellenabgleich & Akten (unified V4/V5 workflow + local requirement extractor & synonym matcher
//   + Stellenvergleich + Single Combined KI-Briefing export)
// - Bewerbungs-Tracker (synced with Bewerbungen & Feedback register)
// - Wissensdatenbank (V3 25 articles, 24 requirement clusters, 11 roles, 54 dated sources -> 1-click Job File)

import { renderContextualBackupBar } from '../backup-menu.js';
import {
  approvedExcerptsForScope,
  buildCombinedJobBriefing,
  esc,
  stamp,
  triggerFileDownload
} from '../exporters.js';
import { extractJobRequirements, matchRequirementLocally } from '../matcher.js';
import { cloneJson, STATUSES } from '../migration.js';
import { navigate, nextRegisterId, scheduleSave, Store } from '../state.js';
import { confirmDialog, openReferencePicker, showModal, showToast } from '../ui.js';

const SUB_TABS = [
  ['jobs', 'Stellenabgleich & Akten'],
  ['tracker', 'Bewerbungs-Tracker'],
  ['knowledge', 'Wissensdatenbank']
];

const CRIT_STATUSES = ['Offen', 'Vorhandener Nachweis', 'Zu prüfen', 'Erfüllt', 'Teilweise erfüllt', 'Nicht belegt', 'Nicht erfüllt', 'Nicht anwendbar'];

let compareMode = false;

export function renderExplore(container, subTab = 'jobs') {
  const activeTab = SUB_TABS.some(([id]) => id === subTab) ? subTab : 'jobs';
  container.innerHTML = `
    <div class="eyebrow">04 EXPLORE · STELLENABGLEICH & MARKTWISSEN</div>
    <h1>Stellenausschreibungen gezielt prüfen.</h1>
    <div class="subnav" role="navigation" aria-label="Explore Bereiche">
      ${SUB_TABS.map(([id, label]) => `
        <button data-sub="${id}" ${activeTab === id ? 'aria-current="page"' : ''}>${esc(label)}</button>
      `).join('')}
    </div>
    <div id="explore-body"></div>
    <div id="explore-backup-bar" style="margin-top:14px"></div>
  `;

  container.querySelectorAll('.subnav button').forEach(btn => {
    btn.addEventListener('click', () => {
      Store.route.sub = btn.dataset.sub;
      renderExplore(container, btn.dataset.sub);
    });
  });

  const body = container.querySelector('#explore-body');
  if (activeTab === 'jobs') renderJobsView(body);
  else if (activeTab === 'tracker') renderTrackerView(body);
  else renderKnowledgeView(body);

  renderContextualBackupBar(container.querySelector('#explore-backup-bar'), {
    scopeType: 'job',
    scopeId: Store.state.v5?.activeJob || '',
    label: 'Stellenakten & Tracker'
  });
}

function getOrEnsureActiveJob() {
  const s = Store.state;
  if (!s.v5.jobs.length) return null;
  const targetId = Store.ui.selectedJobId || s.v5.activeJob || s.v5.jobs[0].id;
  const found = s.v5.jobs.find(j => j.id === targetId) || s.v5.jobs[0];
  s.v5.activeJob = found.id;
  Store.ui.selectedJobId = found.id;
  return found;
}

function renderJobsView(body) {
  const s = Store.state;
  const jobs = s.v5.jobs || [];
  const activeJob = getOrEnsureActiveJob();
  const approvedCount = approvedExcerptsForScope('Stellenabgleich', s, Store.catalog).length;

  body.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
        <div>
          <h2>Stellenakten (${jobs.length})</h2>
          <p class="muted" style="margin:0">Anzeige einfügen, Kriterien automatisch vorprüfen, Belege verknüpfen und als kombiniertes Briefing exportieren.</p>
        </div>
        <div class="actions-row" style="margin:0">
          ${jobs.length >= 2 ? `<button type="button" id="toggleJobCompare">${compareMode ? 'Einzelansicht' : 'Stellen vergleichen'}</button>` : ''}
          <button type="button" class="primary" id="addNewJobBtn">+ Neue Stelle</button>
        </div>
      </div>

      ${jobs.length ? `
        <div class="actions-row" style="margin-top:12px">
          ${jobs.map(j => `
            <button type="button" class="sm ${activeJob?.id === j.id && !compareMode ? 'primary' : ''}" data-sel-job="${esc(j.id)}">
              ${esc(j.title || 'Unbenannte Stelle')} · <span class="tiny">${esc(j.meta?.decision || 'Offen')}</span>
            </button>
          `).join('')}
        </div>
      ` : ''}
    </div>

    ${compareMode && jobs.length >= 2 ? renderJobCompareTable(jobs) : activeJob ? renderActiveJobEditor(activeJob, approvedCount) : `
      <div class="empty-state">
        Noch keine Stellenakte vorhanden. Klicke auf „+ Neue Stelle“ oder übernimm eine Anzeige aus der Wissensdatenbank.
      </div>
    `}
  `;

  body.querySelector('#addNewJobBtn')?.addEventListener('click', () => {
    const id = `JOB-${String(++s.v5.seq).padStart(4, '0')}`;
    const job = {
      id,
      title: '',
      ad: '',
      saved: new Date().toISOString(),
      meta: { url: '', date: new Date().toISOString().slice(0, 10), conditions: '', decision: 'Offen' },
      criteria: []
    };
    s.v5.jobs.unshift(job);
    s.v5.activeJob = id;
    Store.ui.selectedJobId = id;
    compareMode = false;
    scheduleSave({ immediate: true });
    renderJobsView(body);
  });

  body.querySelector('#toggleJobCompare')?.addEventListener('click', () => {
    compareMode = !compareMode;
    renderJobsView(body);
  });

  body.querySelectorAll('[data-sel-job]').forEach(btn => {
    btn.addEventListener('click', () => {
      compareMode = false;
      Store.ui.selectedJobId = btn.dataset.selJob;
      s.v5.activeJob = btn.dataset.selJob;
      renderJobsView(body);
    });
  });

  if (!compareMode && activeJob) bindActiveJobListeners(body, activeJob);
}

function renderJobCompareTable(jobs) {
  return `
    <div class="card tablewrap">
      <h2>Stellenvergleich (${jobs.length})</h2>
      <table class="v7table">
        <thead><tr><th>Stelle</th><th>Entscheidung</th><th>Muss-Kriterien</th><th>Nachweis vorhanden</th><th>Offen / Nicht belegt</th><th>Abrufdatum</th></tr></thead>
        <tbody>
          ${jobs.map(j => {
            const musts = (j.criteria || []).filter(c => c.priority === 'Muss');
            const proven = (j.criteria || []).filter(c => ['Vorhandener Nachweis', 'Erfüllt'].includes(c.status));
            const open = (j.criteria || []).filter(c => ['Offen', 'Nicht belegt', 'Zu prüfen'].includes(c.status));
            return `
              <tr>
                <td><b>${esc(j.title || j.id)}</b><div class="tiny">${esc(j.meta?.conditions || '')}</div></td>
                <td><span class="chip neutral">${esc(j.meta?.decision || 'Offen')}</span></td>
                <td class="tabular">${musts.length}</td>
                <td class="tabular">${proven.length}</td>
                <td class="tabular">${open.length}</td>
                <td>${esc(j.meta?.date || '—')}</td>
              </tr>
            `;
          }).join('')}
        </tbody>
      </table>
    </div>
  `;
}

function renderActiveJobEditor(job, approvedCount) {
  const crits = job.criteria || [];
  const provenCount = crits.filter(c => ['Vorhandener Nachweis', 'Erfüllt'].includes(c.status)).length;
  const checkCount = crits.filter(c => c.status === 'Zu prüfen').length;
  const missingCount = crits.filter(c => ['Nicht belegt', 'Nicht erfüllt', 'Offen'].includes(c.status)).length;

  return `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px">
        <span class="qid">${esc(job.id)}</span>
        <div class="actions-row" style="margin:0">
          <button type="button" class="sm" id="jobCreateAppBtn">→ In Bewerbungs-Tracker übernehmen</button>
          <button type="button" class="sm danger" id="jobDeleteBtn">Akte löschen</button>
        </div>
      </div>

      <div class="fields-grid">
        <label class="field">Zielrolle & Unternehmen *
          <input type="text" id="jobTitleInput" value="${esc(job.title || '')}" placeholder="z. B. Creative Director · Studio XYZ">
        </label>
        <label class="field">Eigene Entscheidung
          <select id="jobDecisionInput">
            ${['Offen', 'Weiter recherchieren', 'Bewerben', 'Zurückstellen', 'Nicht bewerben'].map(d => `<option value="${esc(d)}" ${(job.meta?.decision || 'Offen') === d ? 'selected' : ''}>${esc(d)}</option>`).join('')}
          </select>
        </label>
        <label class="field">Stellen-URL / Quelle
          <input type="text" id="jobUrlInput" value="${esc(job.meta?.url || '')}" placeholder="https://…">
        </label>
        <label class="field">Abrufdatum
          <input type="text" id="jobDateInput" value="${esc(job.meta?.date || '')}">
        </label>
        <label class="field full">Stellenanzeige (Originaltext einfügen)
          <textarea id="jobAdInput" placeholder="Füge hier den kompletten Anzeigentext ein…">${esc(job.ad || '')}</textarea>
        </label>
        <label class="field full">Persönlicher Fit & Rahmenbedingungen (Gehalt, Team, Arbeitsmodell, Bauchgefühl)
          <textarea class="short" id="jobCondInput" placeholder="Passt die Rolle zu deinen Werten und No-Gos?">${esc(job.meta?.conditions || '')}</textarea>
        </label>
      </div>

      <div class="actions-row" style="margin-top:12px">
        <button type="button" class="primary" id="jobExtractBtn">Anforderungen extrahieren & lokal vorprüfen</button>
        <button type="button" id="jobExportBriefBtn">Kombiniertes KI-Briefing .md ↓</button>
        <label class="tiny" style="display:flex;align-items:center;gap:5px;cursor:pointer">
          <input type="checkbox" id="jobBriefCondToggle"> Persönliche Rahmenbedingungen (Gehalt/Fit) einbeziehen
        </label>
        <span class="tiny">${approvedCount} freigegebene Profil-Auszüge für „Stellenabgleich“ · ${approvedCount === 0 ? '<a href="#freigaben" id="jumpToFreigaben">Unter Create freigeben</a>' : ''}</span>
      </div>
    </div>

    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px">
        <div>
          <h2>Anforderungs- & Evidenzmatrix (${crits.length})</h2>
          <p class="tiny" style="margin:0">${provenCount} mit Nachweis · ${checkCount} zu prüfen · ${missingCount} offen/nicht belegt (kein künstlicher Match-Prozentsatz)</p>
        </div>
        <button type="button" class="sm" id="jobAddCritBtn">+ Kriterium manuell</button>
      </div>

      ${crits.map((c, idx) => `
        <div class="card" style="background:var(--surface-alt);margin-bottom:10px">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px">
            <span class="qid">Anforderung ${idx + 1}</span>
            <button type="button" class="sm danger" data-crit-del="${idx}">Entfernen</button>
          </div>
          <div class="fields-grid">
            <label class="field full">Wortlaut / Anforderung
              <input type="text" data-crit-idx="${idx}" data-crit-f="requirement" value="${esc(c.requirement || '')}">
            </label>
            <label class="field">Priorität
              <select data-crit-idx="${idx}" data-crit-f="priority">
                ${['Ungeklärt', 'Muss', 'Kann'].map(p => `<option value="${p}" ${(c.priority || 'Ungeklärt') === p ? 'selected' : ''}>${p}</option>`).join('')}
              </select>
            </label>
            <label class="field">Prüfstatus
              <select data-crit-idx="${idx}" data-crit-f="status">
                ${CRIT_STATUSES.map(st => `<option value="${esc(st)}" ${(c.status || 'Offen') === st ? 'selected' : ''}>${esc(st)}</option>`).join('')}
              </select>
            </label>
            <div class="field full">
              <span>Verknüpfte Nachweis-IDs</span>
              <div style="display:flex;gap:8px">
                <input type="text" data-crit-idx="${idx}" data-crit-f="evidence" value="${esc(c.evidence || '')}" placeholder="Q-…, PRJ-…, AST-…">
                <button type="button" class="sm" data-crit-pick="${idx}">Wählen…</button>
              </div>
            </div>
            <label class="field full">Begründung / Rückfrage
              <input type="text" data-crit-idx="${idx}" data-crit-f="note" value="${esc(c.note || '')}">
            </label>
          </div>
        </div>
      `).join('') || '<div class="empty-state">Noch keine Kriterien. Füge oben den Anzeigentext ein und klicke auf „Anforderungen extrahieren & lokal vorprüfen“.</div>'}
    </div>
  `;
}

function bindActiveJobListeners(body, job) {
  const s = Store.state;
  const syncLegacyMirror = () => {
    s.profile.jobTitle = job.title;
    s.profile.job = job.ad;
    s.profile.criteria = cloneJson(job.criteria || []);
    s.v5.jobMeta = cloneJson(job.meta || {});
    job.saved = new Date().toISOString();
  };

  body.querySelector('#jobTitleInput')?.addEventListener('input', e => { job.title = e.target.value; syncLegacyMirror(); scheduleSave(); });
  body.querySelector('#jobDecisionInput')?.addEventListener('change', e => { job.meta.decision = e.target.value; syncLegacyMirror(); scheduleSave({ immediate: true }); });
  body.querySelector('#jobUrlInput')?.addEventListener('input', e => { job.meta.url = e.target.value; syncLegacyMirror(); scheduleSave(); });
  body.querySelector('#jobDateInput')?.addEventListener('input', e => { job.meta.date = e.target.value; syncLegacyMirror(); scheduleSave(); });
  body.querySelector('#jobAdInput')?.addEventListener('input', e => { job.ad = e.target.value; syncLegacyMirror(); scheduleSave(); });
  body.querySelector('#jobCondInput')?.addEventListener('input', e => { job.meta.conditions = e.target.value; syncLegacyMirror(); scheduleSave(); });

  body.querySelector('#jumpToFreigaben')?.addEventListener('click', e => {
    e.preventDefault();
    navigate('create', 'workshop');
  });

  body.querySelector('#jobExtractBtn')?.addEventListener('click', () => {
    if (!job.ad.trim()) {
      showToast('Bitte zuerst einen Anzeigentext einfügen.', { type: 'warn' });
      return;
    }
    const extracted = extractJobRequirements(job.ad);
    if (!extracted.length) {
      showToast('Keine klaren Anforderungszeilen erkannt – füge Zeilen oder Bullets mit Stichpunkten ein.', { type: 'warn' });
      return;
    }
    job.criteria = extracted.map(item => {
      const match = matchRequirementLocally(item.requirement, s, Store.catalog);
      return {
        requirement: item.requirement,
        priority: item.priority,
        status: match.status,
        evidence: match.evidence,
        note: match.note
      };
    });
    syncLegacyMirror();
    scheduleSave({ immediate: true });
    showToast(`${job.criteria.length} Anforderungen lokal vorab geprüft`);
    renderJobsView(body);
  });

  body.querySelector('#jobExportBriefBtn')?.addEventListener('click', () => {
    const includeConditions = Boolean(body.querySelector('#jobBriefCondToggle')?.checked);
    const md = buildCombinedJobBriefing(job, s, Store.catalog, { includeConditions });
    triggerFileDownload(`Stellenbriefing_${(job.title || job.id).replace(/\s+/g, '_')}_${stamp()}.md`, md, 'text/markdown;charset=utf-8');
    showToast('Kombiniertes KI-Briefing heruntergeladen');
  });

  body.querySelector('#jobAddCritBtn')?.addEventListener('click', () => {
    job.criteria.push({ requirement: '', priority: 'Muss', status: 'Offen', evidence: '', note: '' });
    syncLegacyMirror();
    scheduleSave({ immediate: true });
    renderJobsView(body);
  });

  body.querySelectorAll('[data-crit-idx]').forEach(el => {
    const evt = el.tagName === 'SELECT' ? 'change' : 'input';
    el.addEventListener(evt, () => {
      const c = job.criteria[Number(el.dataset.critIdx)];
      if (!c) return;
      c[el.dataset.critF] = el.value;
      syncLegacyMirror();
      scheduleSave();
    });
  });

  body.querySelectorAll('[data-crit-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      job.criteria.splice(Number(btn.dataset.critDel), 1);
      syncLegacyMirror();
      scheduleSave({ immediate: true });
      renderJobsView(body);
    });
  });

  body.querySelectorAll('[data-crit-pick]').forEach(btn => {
    btn.addEventListener('click', () => {
      const c = job.criteria[Number(btn.dataset.critPick)];
      if (!c) return;
      openReferencePicker({
        currentValue: c.evidence || '',
        onApply: val => { c.evidence = val; syncLegacyMirror(); scheduleSave({ immediate: true }); renderJobsView(body); }
      });
    });
  });

  body.querySelector('#jobCreateAppBtn')?.addEventListener('click', () => {
    const id = nextRegisterId('Bewerbungen & Feedback');
    (s.records['Bewerbungen & Feedback'] ??= []).unshift({
      id,
      data: {
        'Unternehmen / Zielrolle': job.title || 'Neue Bewerbung',
        'Stellen-URL / Marktbeleg-ID': job.meta?.url || job.id,
        'Datum / Frist': new Date().toISOString().slice(0, 10),
        'Status': 'In Bearbeitung'
      }
    });
    scheduleSave({ immediate: true });
    showToast(`In Bewerbungs-Tracker übernommen (${id})`);
    navigate('explore', 'tracker');
  });

  body.querySelector('#jobDeleteBtn')?.addEventListener('click', async () => {
    const ok = await confirmDialog({ title: 'Stellenakte löschen?', message: `${job.title || job.id} entfernen.`, confirmLabel: 'Löschen', danger: true });
    if (!ok) return;
    s.v5.jobs = s.v5.jobs.filter(j => j.id !== job.id);
    Store.ui.selectedJobId = s.v5.jobs[0]?.id || '';
    s.v5.activeJob = Store.ui.selectedJobId;
    scheduleSave({ immediate: true });
    renderJobsView(body);
  });
}

// --- 2. Bewerbungs-Tracker ---
function renderTrackerView(body) {
  const s = Store.state;
  const rows = s.records['Bewerbungen & Feedback'] || [];
  body.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
        <div>
          <h2>Bewerbungs- & Feedback-Tracker (${rows.length})</h2>
          <p class="muted" style="margin:0">Verfolge aktive Bewerbungen, verknüpfte Portfolios und Interview-Erkenntnisse.</p>
        </div>
        <button type="button" class="primary" id="trkAddBtn">+ Neue Bewerbung</button>
      </div>
    </div>

    ${rows.map(r => {
      const d = r.data || {};
      return `
        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px">
            <span><span class="qid">${esc(r.id)}</span> <b>${esc(d['Unternehmen / Zielrolle'] || 'Unbenannt')}</b></span>
            <button type="button" class="sm danger" data-trk-del="${esc(r.id)}">Löschen</button>
          </div>
          <div class="fields-grid">
            <label class="field">Unternehmen / Zielrolle<input type="text" data-trk-id="${esc(r.id)}" data-f="Unternehmen / Zielrolle" value="${esc(d['Unternehmen / Zielrolle'] || '')}"></label>
            <label class="field">Status
              <select data-trk-id="${esc(r.id)}" data-f="Status">
                ${STATUSES.map(st => `<option value="${esc(st)}" ${(d.Status || 'Nicht begonnen') === st ? 'selected' : ''}>${esc(st)}</option>`).join('')}
              </select>
            </label>
            <label class="field">Portfolio-Projekt-IDs<input type="text" data-trk-id="${esc(r.id)}" data-f="Portfolio-Projekt-IDs" value="${esc(d['Portfolio-Projekt-IDs'] || '')}"></label>
            <label class="field">Datum / Frist<input type="text" data-trk-id="${esc(r.id)}" data-f="Datum / Frist" value="${esc(d['Datum / Frist'] || '')}"></label>
            <label class="field full">Nächster Schritt / Rückmeldung<input type="text" data-trk-id="${esc(r.id)}" data-f="Nächster Schritt / Rückmeldung" value="${esc(d['Nächster Schritt / Rückmeldung'] || '')}"></label>
            <label class="field full">Interview-Lernpunkte<textarea class="short" data-trk-id="${esc(r.id)}" data-f="Interview-Lernpunkte">${esc(d['Interview-Lernpunkte'] || '')}</textarea></label>
          </div>
        </div>
      `;
    }).join('') || '<div class="empty-state">Noch keine Bewerbungen eingetragen.</div>'}
  `;

  body.querySelector('#trkAddBtn')?.addEventListener('click', () => {
    const id = nextRegisterId('Bewerbungen & Feedback');
    (s.records['Bewerbungen & Feedback'] ??= []).unshift({ id, data: { Status: 'In Bearbeitung' } });
    scheduleSave({ immediate: true });
    renderTrackerView(body);
  });
  body.querySelectorAll('[data-trk-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.records['Bewerbungen & Feedback'] = s.records['Bewerbungen & Feedback'].filter(r => r.id !== btn.dataset.trkDel);
      scheduleSave({ immediate: true });
      renderTrackerView(body);
    });
  });
  body.querySelectorAll('[data-trk-id]').forEach(el => {
    const evt = el.tagName === 'SELECT' ? 'change' : 'input';
    el.addEventListener(evt, () => {
      const rec = s.records['Bewerbungen & Feedback'].find(r => r.id === el.dataset.trkId);
      if (rec) { rec.data[el.dataset.f] = el.value; scheduleSave(); }
    });
  });
}

// --- 3. Wissensdatenbank (V3) ---
function renderKnowledgeView(body) {
  const k = Store.catalog.knowledge;
  const s = Store.state;
  const ui = Store.ui;
  const terms = ui.kbQuery.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const matches = x => !terms.length || terms.every(t => JSON.stringify(x).toLowerCase().includes(t));

  body.innerHTML = `
    <div class="toolbar">
      <label class="field" style="flex:1;min-width:200px">Wissen durchsuchen
        <input type="search" id="kbSearchInp" value="${esc(ui.kbQuery)}" placeholder="z. B. Führung, WCAG, Packaging, J02…">
      </label>
      <div class="subnav" style="margin:0">
        ${['Überblick', 'Anforderungen', 'Rollenvergleich', 'Quellen'].map(t => `
          <button type="button" data-kb-tab="${t}" ${ui.kbTab === t ? 'aria-current="page"' : ''}>${t}</button>
        `).join('')}
      </div>
    </div>
    <div id="kb-inner"></div>
  `;

  let timer = null;
  body.querySelector('#kbSearchInp')?.addEventListener('input', e => {
    const pos = e.target.selectionStart;
    ui.kbQuery = e.target.value;
    clearTimeout(timer);
    timer = setTimeout(() => {
      renderKnowledgeView(body);
      const next = body.querySelector('#kbSearchInp');
      if (next) { next.focus(); next.setSelectionRange(pos, pos); }
    }, 150);
  });

  body.querySelectorAll('[data-kb-tab]').forEach(btn => {
    btn.addEventListener('click', () => { ui.kbTab = btn.dataset.kbTab; renderKnowledgeView(body); });
  });

  const inner = body.querySelector('#kb-inner');
  if (ui.kbTab === 'Überblick') {
    inner.innerHTML = k.articles.filter(matches).map(a => `
      <details class="card" ${a.id === 'K01' || terms.length ? 'open' : ''}>
        <summary style="cursor:pointer"><span class="qid">${esc(a.id)} · ${esc(a.category)}</span> <b>${esc(a.title)}</b></summary>
        <p style="margin-top:8px">${esc(a.body)}</p>
        <div class="notice"><b>Praxis-Umsetzung:</b> ${esc(a.action)}</div>
      </details>
    `).join('');
  } else if (ui.kbTab === 'Anforderungen') {
    inner.innerHTML = k.requirements.filter(matches).map(req => {
      const note = s.knowledgeNotes?.[req.id] || {};
      return `
        <details class="card" ${terms.length ? 'open' : ''}>
          <summary style="cursor:pointer"><span class="qid">${esc(req.id)}</span> <span class="chip neutral">${esc(req.tier)}</span> <b>${esc(req.title)}</b> <span class="tiny">${esc(note.status || 'Noch nicht bewertet')}</span></summary>
          <p style="margin-top:8px">${esc(req.why)}</p>
          <p class="tiny"><b>Geeigneter Nachweis:</b> ${esc(req.proof)}</p>
          <div class="fields-grid">
            <label class="field">Eigener Status
              <select data-kb-id="${esc(req.id)}" data-f="status">
                ${['Noch nicht bewertet', 'Zu klären', 'Beispiel vorhanden', 'Belegt', 'Lücke', 'Nicht relevant'].map(st => `<option value="${st}" ${(note.status || 'Noch nicht bewertet') === st ? 'selected' : ''}>${st}</option>`).join('')}
              </select>
            </label>
            <label class="field">Eigene Notiz / IDs
              <input type="text" data-kb-id="${esc(req.id)}" data-f="note" value="${esc(note.note || '')}" placeholder="PRJ-…, Q-…">
            </label>
          </div>
        </details>
      `;
    }).join('');
    inner.querySelectorAll('[data-kb-id]').forEach(el => {
      const evt = el.tagName === 'SELECT' ? 'change' : 'input';
      el.addEventListener(evt, () => {
        (s.knowledgeNotes[el.dataset.kbId] ??= {})[el.dataset.f] = el.value;
        scheduleSave();
      });
    });
  } else if (ui.kbTab === 'Rollenvergleich') {
    inner.innerHTML = k.roles.filter(matches).map(r => `
      <div class="card">
        <h3>${esc(r.title)}</h3>
        <p>${esc(r.note)}</p>
        <p class="tiny">Prüfcluster: ${r.requirements.map(esc).join(', ')}</p>
      </div>
    `).join('');
  } else {
    inner.innerHTML = k.sources.filter(matches).map(src => `
      <div class="card">
        <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap">
          <div>
            <span class="qid">${esc(src.id)} · ${esc(src.kind)}</span>
            <h3 style="margin-top:4px">${esc(src.title)}</h3>
          </div>
          ${/^J/.test(src.id) ? `<button type="button" class="sm primary" data-kb-to-job="${esc(src.id)}">Als Stellenakte übernehmen →</button>` : ''}
        </div>
        <p class="tiny">${esc(src.scope)} · Datum: ${esc(src.date)} · Abruf: ${esc(src.access)}</p>
        <p>${esc(src.summary)}</p>
        <a href="${esc(src.url)}" target="_blank" rel="noopener noreferrer" class="tiny">Originalquelle öffnen ↗</a>
      </div>
    `).join('');

    inner.querySelectorAll('[data-kb-to-job]').forEach(btn => {
      btn.addEventListener('click', () => {
        const src = k.sources.find(x => x.id === btn.dataset.kbToJob);
        if (!src) return;
        const id = `JOB-${String(++s.v5.seq).padStart(4, '0')}`;
        s.v5.jobs.unshift({
          id,
          title: src.title,
          ad: `${src.summary}\n\nEinschränkung / Hinweis: ${src.limit}`,
          saved: new Date().toISOString(),
          meta: { url: src.url, date: src.access || src.date, conditions: '', decision: 'Weiter recherchieren' },
          criteria: []
        });
        s.v5.activeJob = id;
        Store.ui.selectedJobId = id;
        scheduleSave({ immediate: true });
        showToast('Stellenakte erstellt');
        navigate('explore', 'jobs');
      });
    });
  }
}
