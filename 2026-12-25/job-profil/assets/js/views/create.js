// Area 03 Create:
// - Visueller Profil-Pass (Privat vs Öffentlich-Entwurf, live preview + HTML/PDF export)
// - Lebenslauf-Generator (ATS / Visual / Master, editable profile header, item toggles, live preview + HTML/PDF)
// - Portfolio-Sammlungen (kuratierte Arbeitsproben, Rechte-Filter, Reihenfolge, Standalone-HTML/PDF mit Bildern)
// - Case Studies (einzelne Projekte inkl. verknüpfter Bilder & Wirkung als PDF/HTML/MD)
// - Über mich & LinkedIn (Kurz/Mittel/Philosophie + LinkedIn Headline/About + Briefing Export)
// - Anschreiben (verknüpft mit Stellenakte aus Explore, editierbare Textblöcke, Print/TXT)
// - KI-Werkstatt & Freigaben (Freigabe-Werkstatt, KI-Rücklauf JSON, KI-Analysearchiv, Privates Master-Dokument)

import { renderContextualBackupBar } from '../backup-menu.js';
import {
  approvedExcerptsForScope,
  buildCaseStudyHtml,
  buildCvHtml,
  buildFullMasterHtml,
  buildFullMasterMarkdown,
  buildFullSnapshot,
  buildPortfolioCollectionHtml,
  buildSourceMap,
  buildVisualProfilePassHtml,
  esc,
  isClaimCurrent,
  isExcerptAllowed,
  isExcerptCurrent,
  refSnapshot,
  sharePrompt,
  stamp,
  triggerFileDownload
} from '../exporters.js';
import { getMediaDisplayUrls } from '../media.js';
import { isUsableAnswer, LEVELS, PROFILE_VIS, safeKeys, WS_SCOPES } from '../migration.js';
import {
  claimPublicApprovalKey,
  getPublicProfileFields,
  isAssetAllowedExternal,
  isProjectAllowedExternal,
  isPublicAnswerVisibility,
  isRefPubliclyEligible,
  isTimelineAllowedExternal,
  resolveAssetRights,
  resolveProjectRights,
  RIGHTS_BLOCKED,
  RIGHTS_PUBLIC
} from '../privacy.js';
import { allQuestions, nextSeqId, questionInstances, scheduleSave, Store } from '../state.js';
import { confirmDialog, showToast } from '../ui.js';

const SUB_TABS = [
  ['pass', 'Profil-Pass'],
  ['cv', 'Lebenslauf'],
  ['portfolio', 'Portfolio'],
  ['cases', 'Case Studies'],
  ['about', 'Über mich & LinkedIn'],
  ['cover', 'Anschreiben'],
  ['workshop', 'KI-Werkstatt & Freigaben']
];

let passPublicOnly = false;
let portfolioIncludeConf = false;
let selectedPortfolioId = '';
let selectedCaseId = '';
let workshopSub = 'excerpts'; // 'excerpts' | 'claims' | 'archive' | 'master'
let excerptQuery = '';
let claimInputDraft = '';
let claimInputError = '';

export function renderCreate(container, subTab = 'pass') {
  const activeTab = SUB_TABS.some(([id]) => id === subTab) ? subTab : 'pass';
  container.innerHTML = `
    <div class="eyebrow">03 CREATE · DOKUMENTE & AUSSENDARSTELLUNG</div>
    <h1>Erstelle deine Unterlagen.</h1>
    <div class="subnav" role="navigation" aria-label="Create Bereiche">
      ${SUB_TABS.map(([id, label]) => `
        <button data-sub="${id}" ${activeTab === id ? 'aria-current="page"' : ''}>${esc(label)}</button>
      `).join('')}
    </div>
    <div id="create-body"></div>
    <div id="create-backup-bar" style="margin-top:14px"></div>
  `;

  container.querySelectorAll('.subnav button').forEach(btn => {
    btn.addEventListener('click', () => {
      Store.route.sub = btn.dataset.sub;
      renderCreate(container, btn.dataset.sub);
    });
  });

  const body = container.querySelector('#create-body');
  if (activeTab === 'pass') renderPassView(body);
  else if (activeTab === 'cv') renderCvView(body);
  else if (activeTab === 'portfolio') renderPortfolioView(body);
  else if (activeTab === 'cases') renderCasesView(body);
  else if (activeTab === 'about') renderAboutView(body);
  else if (activeTab === 'cover') renderCoverView(body);
  else renderWorkshopView(body);

  renderContextualBackupBar(container.querySelector('#create-backup-bar'), {
    scopeType: activeTab === 'workshop' ? 'ai' : activeTab === 'portfolio' ? 'portfolio' : 'document',
    label: activeTab === 'workshop' ? 'KI-Auswertungen & Aussagen' : activeTab === 'portfolio' ? 'Portfolio-Sammlungen' : 'Dokumentenentwürfe',
    includeMedia: activeTab === 'portfolio'
  });
}

// --- 1. Visueller Profil-Pass ---
function renderPassView(body) {
  const html = buildVisualProfilePassHtml(Store.state, Store.catalog, passPublicOnly);
  body.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
        <div>
          <h2>Visueller Profil-Pass</h2>
          <p class="muted" style="margin:0">Verbindet Werte, Interessen, Kompetenzen, Präferenzen, Timeline und geprüfte Aussagen.</p>
        </div>
        <div class="actions-row" style="margin:0">
          <button type="button" class="${!passPublicOnly ? 'primary' : ''}" id="passPrivateBtn">Privat (Vollständig)</button>
          <button type="button" class="${passPublicOnly ? 'primary' : ''}" id="passPublicBtn">Öffentlich-Entwurf (gefiltert)</button>
          <button type="button" class="primary" id="passDownloadHtml">HTML / PDF laden ↓</button>
        </div>
      </div>
    </div>
    <iframe class="preview-frame" id="passPreviewFrame" title="Vorschau Profil-Pass"></iframe>
  `;
  body.querySelector('#passPreviewFrame').srcdoc = html;
  body.querySelector('#passPrivateBtn').onclick = () => { passPublicOnly = false; renderPassView(body); };
  body.querySelector('#passPublicBtn').onclick = () => { passPublicOnly = true; renderPassView(body); };
  body.querySelector('#passDownloadHtml').onclick = () => {
    triggerFileDownload(`Career_Profil-Pass_${passPublicOnly ? 'Oeffentlich' : 'Privat'}_${stamp()}.html`, html, 'text/html;charset=utf-8');
    showToast('Profil-Pass heruntergeladen (im Browser öffnen & als PDF drucken)');
  };
}

// --- 2. Lebenslauf-Generator ---
function renderCvView(body) {
  const s = Store.state;
  const id = s.identity;
  const docs = s.v7.documents;
  const tpl = docs.cvTemplate || 'visual';
  const isMaster = tpl === 'master';
  const incConf = Boolean(docs.cvIncludeConfidential);
  const allStations = s.records.Timeline || [];
  const allProjects = [...(s.records['Berufliche Projekte'] || []), ...(s.records['Unabhängige Projekte'] || [])];
  const allSkills = allQuestions().filter(q => q.kind === 'skill' && isUsableAnswer(s.answers[q.id]));

  const stationActive = Boolean(docs.cvStationFilterActive) || (docs.cvSelectedStations?.length > 0);
  const projectActive = Boolean(docs.cvProjectFilterActive) || (docs.cvSelectedProjects?.length > 0);
  const skillActive = Boolean(docs.cvSkillFilterActive) || (docs.cvSelectedSkills?.length > 0);

  const html = buildCvHtml(s, tpl);

  body.innerHTML = `
    <div class="grid-2" style="align-items:start">
      <div class="card">
        <h2>Lebenslauf-Editor</h2>
        <div class="fields-grid">
          <label class="field">Vollständiger Name
            <input type="text" data-id-field="fullName" value="${esc(id.fullName || '')}" placeholder="Vorname Nachname">
          </label>
          <label class="field">Positionierung / Headline
            <input type="text" data-id-field="headline" value="${esc(id.headline || '')}" placeholder="Creative Director · Brand & Digital">
          </label>
          <label class="field">Ort / Region
            <input type="text" data-id-field="location" value="${esc(id.location || '')}" placeholder="Stuttgart · Hybrid/Remote">
          </label>
          <label class="field">E-Mail
            <input type="text" data-id-field="email" value="${esc(id.email || '')}">
          </label>
          <label class="field">Website / Portfolio-URL
            <input type="text" data-id-field="website" value="${esc(id.website || '')}">
          </label>
          <label class="field">Sprachen
            <input type="text" data-id-field="languages" value="${esc(id.languages || '')}" placeholder="Deutsch (Muttersprache), Englisch (C1)">
          </label>
          <label class="field full">Kurzprofil (Summary)
            <textarea class="short" data-id-field="summary" placeholder="2–3 Sätze zu Fokus und Wirkung…">${esc(id.summary || '')}</textarea>
          </label>
          <label class="field full">Vorlage
            <select id="cvTplSelect">
              <option value="visual" ${tpl === 'visual' ? 'selected' : ''}>Visual Designer (Modern & strukturiert)</option>
              <option value="ats" ${tpl === 'ats' ? 'selected' : ''}>ATS-Freundlich (Minimal, maschinenlesbar)</option>
              <option value="master" ${tpl === 'master' ? 'selected' : ''}>Master-CV (Ausführlich, bis 20 Projekte & 40 Skills)</option>
            </select>
          </label>
        </div>

        ${!isMaster ? `
          <label style="display:flex;align-items:center;gap:8px;font-size:13px;margin-top:10px;cursor:pointer">
            <input type="checkbox" id="cvConfToggle" ${incConf ? 'checked' : ''}>
            Auch als „Vertraulich im Gespräch“ markierte Projekte in Gesprächs-CV aufnehmen (Gesperrt/Ungeklärt bleiben blockiert)
          </label>
        ` : '<div class="notice warn" style="margin-top:10px">Master-CV ist ein interner Arbeitsstand inkl. vertraulicher Daten.</div>'}

        <details style="margin-top:12px">
          <summary style="cursor:pointer;font-weight:650">Inhalte gezielt auswählen (Stationen, Projekte, Kompetenzen)</summary>
          <div style="margin-top:10px">
            <b class="tiny">Stationen (${allStations.length})</b>
            <div style="max-height:140px;overflow:auto;border:1px solid var(--line);border-radius:8px;padding:6px;margin:4px 0 10px">
              ${allStations.map(r => {
                const allowed = isMaster || isTimelineAllowedExternal(r, s, incConf);
                const checked = allowed && (!stationActive || (docs.cvSelectedStations || []).includes(r.id));
                return `<label style="display:flex;align-items:center;gap:6px;font-size:12.5px;padding:2px 0;${!allowed ? 'opacity:0.55' : ''}"><input type="checkbox" data-cv-station="${esc(r.id)}" ${checked ? 'checked' : ''} ${!allowed ? 'disabled' : ''}> ${esc(r.data?.['Station / Abschluss'] || r.id)} (${esc(r.data?.Organisation || '')})</label>`;
              }).join('') || '<span class="tiny">Keine Stationen erfasst.</span>'}
            </div>

            <b class="tiny">Projekte (${allProjects.length} · Gesperrt/Ungeklärt in ATS/Visual gesperrt)</b>
            <div style="max-height:160px;overflow:auto;border:1px solid var(--line);border-radius:8px;padding:6px;margin:4px 0 10px">
              ${allProjects.map(p => {
                const rights = resolveProjectRights(p, s);
                const allowed = isMaster || isProjectAllowedExternal(p, s, incConf);
                const checked = allowed && (!projectActive || (docs.cvSelectedProjects || []).includes(p.id));
                return `<label style="display:flex;align-items:center;gap:6px;font-size:12.5px;padding:2px 0;${!allowed ? 'opacity:0.55' : ''}">
                  <input type="checkbox" data-cv-project="${esc(p.id)}" ${checked ? 'checked' : ''} ${!allowed ? 'disabled' : ''}>
                  <span>${esc(p.data?.Projektname || p.id)}</span>
                  <span class="chip ${rights === RIGHTS_PUBLIC ? '' : 'neutral'}">${esc(rights)}</span>
                </label>`;
              }).join('') || '<span class="tiny">Keine Projekte erfasst.</span>'}
            </div>

            <b class="tiny">Kompetenzen (${allSkills.length} · In ATS/Visual nur „Öffentliche Verwendung prüfen“)</b>
            <div style="max-height:150px;overflow:auto;border:1px solid var(--line);border-radius:8px;padding:6px;margin-top:4px">
              ${allSkills.map(q => {
                const vis = s.answers[q.id]?.visibility || 'Nicht geprüft / intern';
                const allowed = isMaster || isPublicAnswerVisibility(vis);
                const checked = allowed && (!skillActive || (docs.cvSelectedSkills || []).includes(q.id));
                return `<label style="display:flex;align-items:center;gap:6px;font-size:12.5px;padding:2px 0;${!allowed ? 'opacity:0.55' : ''}">
                  <input type="checkbox" data-cv-skill="${esc(q.id)}" ${checked ? 'checked' : ''} ${!allowed ? 'disabled' : ''}>
                  <span>${esc(q.title)}</span>
                  <span class="tiny">(${esc(vis)})</span>
                </label>`;
              }).join('') || '<span class="tiny">Keine bewerteten Kompetenzen.</span>'}
            </div>
          </div>
        </details>

        <div class="actions-row" style="margin-top:14px">
          <button type="button" class="primary" id="cvDownloadHtml">Lebenslauf .html / PDF ↓</button>
          <button type="button" id="cvPrintDirect">Vorschau drucken</button>
        </div>
      </div>

      <div>
        <iframe class="preview-frame" id="cvPreviewFrame" title="Lebenslauf Vorschau"></iframe>
      </div>
    </div>
  `;

  const frame = body.querySelector('#cvPreviewFrame');
  frame.srcdoc = html;
  const refreshCv = () => { frame.srcdoc = buildCvHtml(s, docs.cvTemplate || 'visual'); };

  let timer = null;
  body.querySelectorAll('[data-id-field]').forEach(el => {
    el.addEventListener('input', () => {
      id[el.dataset.idField] = el.value;
      scheduleSave();
      clearTimeout(timer);
      timer = setTimeout(refreshCv, 220);
    });
  });

  body.querySelector('#cvTplSelect')?.addEventListener('change', e => {
    docs.cvTemplate = e.target.value;
    scheduleSave({ immediate: true });
    renderCvView(body);
  });

  body.querySelector('#cvConfToggle')?.addEventListener('change', e => {
    docs.cvIncludeConfidential = e.target.checked;
    scheduleSave({ immediate: true });
    renderCvView(body);
  });

  const bindSelectionList = (attr, activeKey, listKey, allIds) => {
    body.querySelectorAll(`[${attr}]`).forEach(cb => {
      cb.addEventListener('change', () => {
        if (!docs[activeKey]) {
          docs[activeKey] = true;
          docs[listKey] = [...allIds];
        }
        const val = cb.dataset[attr.replace(/^data-/, '').replace(/-([a-z])/g, (_, c) => c.toUpperCase())];
        const set = new Set(docs[listKey] || []);
        if (cb.checked) set.add(val);
        else set.delete(val);
        docs[listKey] = [...set];
        scheduleSave({ immediate: true });
        refreshCv();
      });
    });
  };
  bindSelectionList('data-cv-station', 'cvStationFilterActive', 'cvSelectedStations', allStations.filter(r => isMaster || isTimelineAllowedExternal(r, s, incConf)).map(r => r.id));
  bindSelectionList('data-cv-project', 'cvProjectFilterActive', 'cvSelectedProjects', allProjects.filter(p => isMaster || isProjectAllowedExternal(p, s, incConf)).map(p => p.id));
  bindSelectionList('data-cv-skill', 'cvSkillFilterActive', 'cvSelectedSkills', allSkills.filter(q => isMaster || isPublicAnswerVisibility(s.answers[q.id]?.visibility)).map(q => q.id));

  body.querySelector('#cvDownloadHtml')?.addEventListener('click', () => {
    triggerFileDownload(`Lebenslauf_${docs.cvTemplate}_${stamp()}.html`, buildCvHtml(s, docs.cvTemplate), 'text/html;charset=utf-8');
    showToast('Lebenslauf heruntergeladen');
  });

  body.querySelector('#cvPrintDirect')?.addEventListener('click', () => {
    frame.contentWindow?.focus();
    frame.contentWindow?.print();
  });
}

// --- 3. Portfolio-Sammlungen ---
function renderPortfolioView(body) {
  const s = Store.state;
  const cols = s.v7.portfolioCollections || [];
  const media = s.v7.mediaAssets || [];
  if (!selectedPortfolioId && cols.length) selectedPortfolioId = cols[0].id;
  const active = cols.find(c => c.id === selectedPortfolioId) || null;

  body.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
        <div>
          <h2>Kuratierte Portfolio-Sammlungen (${cols.length})</h2>
          <p class="muted" style="margin:0">Stelle zielgerichtete Portfolios zusammen. Dateien mit Status „Gesperrt“ werden im Export strikt blockiert.</p>
        </div>
        <button type="button" class="primary" id="newPortCol">+ Neue Sammlung</button>
      </div>
      ${cols.length ? `
        <div class="actions-row" style="margin-top:12px">
          ${cols.map(c => `
            <button type="button" class="sm ${active?.id === c.id ? 'primary' : ''}" data-port-sel="${esc(c.id)}">${esc(c.title || 'Unbenannt')} (${c.assetIds?.length || 0})</button>
          `).join('')}
        </div>
      ` : ''}
    </div>

    ${active ? `
      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px">
          <span class="qid">${esc(active.id)}</span>
          <button type="button" class="sm danger" id="delPortCol">Sammlung löschen</button>
        </div>
        <div class="fields-grid">
          <label class="field">Titel der Sammlung
            <input type="text" id="portTitle" value="${esc(active.title || '')}" placeholder="z. B. Branding & Corporate Design Portfolio">
          </label>
          <label class="field">Zielrolle / Fokus
            <input type="text" id="portRole" value="${esc(active.targetRole || '')}" placeholder="z. B. Creative Director">
          </label>
          <label class="field full">Einleitungstext
            <textarea class="short" id="portIntro" placeholder="Kurze Einführung in diese Werkauswahl…">${esc(active.intro || '')}</textarea>
          </label>
        </div>

        <h3 style="margin-top:14px">Arbeitsproben auswählen (${active.assetIds.length} gewählt)</h3>
        <div class="asset-grid" style="margin-top:8px">
          ${media.map(a => {
            const effRights = resolveAssetRights(a, s);
            const checked = active.assetIds.includes(a.id) && effRights !== RIGHTS_BLOCKED;
            const disabled = !isAssetAllowedExternal(a, s, portfolioIncludeConf);
            return `
              <label class="asset-card ${checked ? 'selected' : ''}" style="cursor:pointer;padding:10px;${disabled ? 'opacity:0.6' : ''}">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
                  <input type="checkbox" data-port-asset="${esc(a.id)}" ${checked ? 'checked' : ''} ${disabled ? 'disabled' : ''}>
                  <span class="chip ${effRights === RIGHTS_PUBLIC ? '' : effRights === RIGHTS_BLOCKED ? 'danger' : 'neutral'}">${esc(effRights)}</span>
                </div>
                <div class="asset-thumb" data-port-thumb="${esc(a.id)}" style="margin-top:6px;border-radius:8px"></div>
                <b style="font-size:13px;margin-top:6px">${esc(a.title)}</b>
                <span class="tiny">${esc(a.collection)}</span>
              </label>
            `;
          }).join('') || '<div class="empty-state">Bitte erst unter 02 Collect Arbeitsproben hochladen.</div>'}
        </div>

        <div class="actions-row" style="margin-top:16px;justify-content:space-between">
          <label style="display:flex;align-items:center;gap:6px;font-size:13px">
            <input type="checkbox" id="portConfToggle" ${portfolioIncludeConf ? 'checked' : ''}>
            Auch ausdrücklich „Vertraulich im Gespräch“ markierte Proben zulassen (Gesperrt/Ungeklärt bleiben blockiert)
          </label>
          <button type="button" class="primary" id="portExportBtn">Portfolio-HTML / PDF exportieren ↓</button>
        </div>
      </div>
    ` : ''}
  `;

  media.forEach(async a => {
    const slot = body.querySelector(`[data-port-thumb="${CSS.escape(a.id)}"]`);
    if (!slot) return;
    const urls = await getMediaDisplayUrls(a);
    if (urls.thumbUrl) slot.innerHTML = `<img src="${urls.thumbUrl}" alt="${esc(a.title)}">`;
    else slot.innerHTML = `<span class="tiny">${esc(a.kind.toUpperCase())}</span>`;
  });

  body.querySelector('#newPortCol')?.addEventListener('click', () => {
    const id = nextSeqId('PRT', cols.map(c => c.id));
    cols.unshift({ id, title: 'Neue Werkauswahl', targetRole: '', intro: '', assetIds: [] });
    selectedPortfolioId = id;
    scheduleSave({ immediate: true });
    renderPortfolioView(body);
  });

  body.querySelectorAll('[data-port-sel]').forEach(btn => {
    btn.addEventListener('click', () => { selectedPortfolioId = btn.dataset.portSel; renderPortfolioView(body); });
  });

  if (active) {
    body.querySelector('#portTitle').addEventListener('input', e => { active.title = e.target.value; scheduleSave(); });
    body.querySelector('#portRole').addEventListener('input', e => { active.targetRole = e.target.value; scheduleSave(); });
    body.querySelector('#portIntro').addEventListener('input', e => { active.intro = e.target.value; scheduleSave(); });
    body.querySelector('#portConfToggle').addEventListener('change', e => {
      portfolioIncludeConf = e.target.checked;
      renderPortfolioView(body);
    });
    body.querySelectorAll('[data-port-asset]').forEach(cb => {
      cb.addEventListener('change', () => {
        if (cb.checked && !active.assetIds.includes(cb.dataset.portAsset)) active.assetIds.push(cb.dataset.portAsset);
        else active.assetIds = active.assetIds.filter(x => x !== cb.dataset.portAsset);
        scheduleSave({ immediate: true });
        renderPortfolioView(body);
      });
    });
    body.querySelector('#delPortCol').addEventListener('click', () => {
      s.v7.portfolioCollections = cols.filter(c => c.id !== active.id);
      selectedPortfolioId = s.v7.portfolioCollections[0]?.id || '';
      scheduleSave({ immediate: true });
      renderPortfolioView(body);
    });
    body.querySelector('#portExportBtn').addEventListener('click', async () => {
      const html = await buildPortfolioCollectionHtml(active, s, portfolioIncludeConf);
      triggerFileDownload(`Portfolio_${(active.title || active.id).replace(/\s+/g, '_')}_${stamp()}.html`, html, 'text/html;charset=utf-8');
      showToast('Portfolio exportiert');
    });
  }
}

// --- 4. Case Studies ---
function renderCasesView(body) {
  const s = Store.state;
  const docs = s.v7.documents;
  const projects = [...(s.records['Berufliche Projekte'] || []), ...(s.records['Unabhängige Projekte'] || [])];
  if (!selectedCaseId && projects.length) selectedCaseId = projects[0].id;
  const active = projects.find(p => p.id === selectedCaseId) || null;
  const incConf = Boolean(docs.caseIncludeConfidential);
  const activeAllowed = active ? isProjectAllowedExternal(active, s, incConf) : false;

  body.innerHTML = `
    <div class="card">
      <h2>Case Study Generator</h2>
      <p class="muted">Exportiert ausschließlich Projekte und verknüpfte Medien/Nachweise mit ausdrücklicher Freigabe (Gesperrt/Ungeklärt bleiben geschützt).</p>
      ${projects.length ? `
        <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
          <select id="caseProjectSelect" style="flex:1;min-width:240px;padding:9px;border-radius:8px;border:1px solid var(--line-strong)">
            ${projects.map(p => `<option value="${esc(p.id)}" ${active?.id === p.id ? 'selected' : ''}>${esc(p.id)} · ${esc(p.data?.Projektname || 'Unbenannt')} (${esc(resolveProjectRights(p, s))})</option>`).join('')}
          </select>
          <button type="button" class="primary" id="caseDownloadBtn" ${!activeAllowed ? 'disabled' : ''}>Case Study als HTML ↓ (PDF über Drucken)</button>
        </div>
        <label style="display:flex;align-items:center;gap:8px;font-size:13px;margin-top:10px;cursor:pointer">
          <input type="checkbox" id="caseConfToggle" ${incConf ? 'checked' : ''}>
          Vertrauliche Gesprächs-Case-Study erlauben (nur „Vertraulich im Gespräch“; „Gesperrt“ & „Ungeklärt“ bleiben blockiert)
        </label>
      ` : '<div class="empty-state">Noch keine Projekte angelegt. Starte unter „02 Collect → Projekte“.</div>'}
    </div>
    ${active ? '<iframe class="preview-frame" id="casePreviewFrame" title="Case Study Vorschau"></iframe>' : ''}
  `;

  if (active) {
    const frame = body.querySelector('#casePreviewFrame');
    buildCaseStudyHtml(active, s, { includeConfidential: incConf }).then(html => { frame.srcdoc = html; });
    body.querySelector('#caseProjectSelect').addEventListener('change', e => {
      selectedCaseId = e.target.value;
      renderCasesView(body);
    });
    body.querySelector('#caseConfToggle')?.addEventListener('change', e => {
      docs.caseIncludeConfidential = e.target.checked;
      scheduleSave({ immediate: true });
      renderCasesView(body);
    });
    body.querySelector('#caseDownloadBtn').addEventListener('click', async () => {
      if (!isProjectAllowedExternal(active, s, incConf)) return;
      const html = await buildCaseStudyHtml(active, s, { includeConfidential: incConf });
      triggerFileDownload(`CaseStudy_${active.id}_${stamp()}.html`, html, 'text/html;charset=utf-8');
      showToast('Case Study heruntergeladen');
    });
  }
}

// --- 5. Über mich & LinkedIn ---
function renderAboutView(body) {
  const s = Store.state;
  const docs = s.v7.documents;
  const publicQuotes = questionInstances().filter(x => isUsableAnswer(s.answers[x.key]) && isPublicAnswerVisibility(s.answers[x.key]?.visibility));

  body.innerHTML = `
    <div class="grid-2" style="align-items:start">
      <div class="card">
        <h2>Über-mich & Designphilosophie</h2>
        <label class="field">Kurz-Bio (40–70 Wörter, für Portfolio-Header)
          <textarea class="short" data-doc-field="aboutShort" placeholder="Prägnanter Einstieg…">${esc(docs.aboutShort || '')}</textarea>
        </label>
        <label class="field" style="margin-top:10px">Ausführliche Bio (120–180 Wörter)
          <textarea data-doc-field="aboutMedium" placeholder="Deine Geschichte, Haltung und Schwerpunkte…">${esc(docs.aboutMedium || '')}</textarea>
        </label>
        <label class="field" style="margin-top:10px">Designphilosophie
          <textarea class="short" data-doc-field="designPhilosophy" placeholder="Was macht für dich gute Gestaltung aus?">${esc(docs.designPhilosophy || '')}</textarea>
        </label>
        <div style="margin-top:10px;display:flex;flex-direction:column;gap:6px;font-size:13px">
          <label style="display:flex;align-items:center;gap:8px;cursor:pointer">
            <input type="checkbox" data-doc-bool="designPhilosophyPublic" ${docs.designPhilosophyPublic ? 'checked' : ''}>
            Designphilosophie im öffentlichen Profil-Pass & Export freigeben
          </label>
          <label style="display:flex;align-items:center;gap:8px;cursor:pointer">
            <input type="checkbox" data-doc-bool="publicIdentityHeadline" ${docs.publicIdentityHeadline ? 'checked' : ''}>
            Headline aus CV-Editor öffentlich im Profil-Pass zeigen
          </label>
          <label style="display:flex;align-items:center;gap:8px;cursor:pointer">
            <input type="checkbox" data-doc-bool="publicIdentitySummary" ${docs.publicIdentitySummary ? 'checked' : ''}>
            Kurzprofil-Summary öffentlich im Profil-Pass zeigen
          </label>
        </div>
      </div>

      <div class="card">
        <h2>LinkedIn-Profil Baukasten</h2>
        <label class="field">LinkedIn Headline
          <input type="text" data-doc-field="linkedinHeadline" value="${esc(docs.linkedinHeadline || '')}" placeholder="Creative Director | Brand Systems & Digital Products">
        </label>
        <label class="field" style="margin-top:10px">LinkedIn Info / About
          <textarea data-doc-field="linkedinAbout" placeholder="Strukturierter About-Text mit Fokus, Kompetenzen und Kontakt…">${esc(docs.linkedinAbout || '')}</textarea>
        </label>
        <label class="field" style="margin-top:10px">Berufserfahrung · Highlights
          <textarea class="short" data-doc-field="linkedinExperience" placeholder="Stichpunkte für aktuelle Station…">${esc(docs.linkedinExperience || '')}</textarea>
        </label>
        <div class="actions-row" style="margin-top:12px">
          <button type="button" class="primary" id="aboutExportMd">Freigegebene Texte .md ↓</button>
        </div>
      </div>
    </div>

    <div class="card">
      <h3>Freigegebene Zitate als Inspiration (${publicQuotes.length})</h3>
      ${publicQuotes.map(x => `<div class="lineitem"><div><span class="qid">${esc(x.key)}</span> <b>${esc(x.q.title)}</b><div class="muted">${esc(s.answers[x.key].answer)}</div></div></div>`).join('') || '<p class="tiny">Tipp: Markiere Antworten in Discover mit „Öffentliche Verwendung prüfen“, um sie hier griffbereit zu sehen.</p>'}
    </div>
  `;

  body.querySelectorAll('[data-doc-field]').forEach(el => {
    el.addEventListener('input', () => {
      docs[el.dataset.docField] = el.value;
      if (el.dataset.docField === 'aboutMedium') s.profile.aboutDraft = el.value;
      scheduleSave();
    });
  });

  body.querySelectorAll('[data-doc-bool]').forEach(cb => {
    cb.addEventListener('change', () => {
      docs[cb.dataset.docBool] = cb.checked;
      scheduleSave({ immediate: true });
    });
  });

  body.querySelector('#aboutExportMd')?.addEventListener('click', () => {
    const pubFields = getPublicProfileFields(s);
    const md = [
      '# Über mich & Profil-Entwürfe (Ausschließlich freigegebene Zitate & bestätigte Felder)',
      `## Positionierung (freigegeben)\n${pubFields.tagline || '—'}`,
      `## Designphilosophie (freigegeben)\n${pubFields.philosophy || '—'}`,
      `## Öffentlich markierte Originalaussagen (${publicQuotes.length})`,
      ...publicQuotes.map(x => `- ${x.key}: ${s.answers[x.key].answer}`)
    ].join('\n\n');
    triggerFileDownload(`Ueber-mich_Freigegeben_${stamp()}.md`, md, 'text/markdown;charset=utf-8');
    showToast('Freigegebene Über-mich-Inhalte exportiert');
  });
}

// --- 6. Anschreiben ---
function renderCoverView(body) {
  const s = Store.state;
  const docs = s.v7.documents;
  const jobs = s.v5.jobs || [];
  const selectedJob = jobs.find(j => j.id === docs.coverLetterJobId) || null;

  body.innerHTML = `
    <div class="grid-2" style="align-items:start">
      <div class="card">
        <h2>Bewerbungsanschreiben</h2>
        <label class="field">Bezug zu Stellenakte (aus Explore)
          <select id="covJobSel">
            <option value="">Ohne konkrete Stellenakte</option>
            ${jobs.map(j => `<option value="${esc(j.id)}" ${docs.coverLetterJobId === j.id ? 'selected' : ''}>${esc(j.id)} · ${esc(j.title || 'Unbenannt')}</option>`).join('')}
          </select>
        </label>
        <label class="field" style="margin-top:10px">Betreff
          <input type="text" data-cov-field="coverLetterTitle" value="${esc(docs.coverLetterTitle || '')}" placeholder="Bewerbung als Creative Director">
        </label>
        <label class="field" style="margin-top:10px">Empfänger / Unternehmen
          <textarea class="short" data-cov-field="coverLetterRecipient" placeholder="Musterfirma GmbH&#10;z. Hd. …">${esc(docs.coverLetterRecipient || '')}</textarea>
        </label>
        <label class="field" style="margin-top:10px">Anschreiben-Text
          <textarea style="min-height:220px" data-cov-field="coverLetterBody" placeholder="Einstieg -> Kern-Fit -> Projektbeleg -> Abschluss…">${esc(docs.coverLetterBody || '')}</textarea>
        </label>
        <div class="actions-row" style="margin-top:10px">
          <button type="button" class="sm" id="covInsertSkeleton">Strukturvorlage einfügen</button>
          <button type="button" class="primary" id="covExportBtn">Anschreiben .txt ↓</button>
        </div>
      </div>

      <div class="card">
        <h2>Anforderungen der gewählten Stelle</h2>
        ${selectedJob ? `
          <b>${esc(selectedJob.title)}</b>
          <div style="margin-top:10px">
            ${(selectedJob.criteria || []).map(c => `
              <div class="lineitem">
                <div><span class="chip neutral">${esc(c.priority)}</span> ${esc(c.requirement)}</div>
                <span class="tiny">${esc(c.status)}</span>
              </div>
            `).join('') || '<p class="tiny">Noch keine Kriterien in dieser Stellenakte.</p>'}
          </div>
        ` : '<p class="muted">Wähle links eine Stellenakte aus „04 Explore“, um deren Muss-Kriterien beim Schreiben direkt neben dir zu sehen.</p>'}
      </div>
    </div>
  `;

  body.querySelector('#covJobSel').addEventListener('change', e => {
    docs.coverLetterJobId = e.target.value;
    scheduleSave({ immediate: true });
    renderCoverView(body);
  });
  body.querySelectorAll('[data-cov-field]').forEach(el => {
    el.addEventListener('input', () => { docs[el.dataset.covField] = el.value; scheduleSave(); });
  });
  body.querySelector('#covInsertSkeleton').addEventListener('click', () => {
    const title = selectedJob?.title || docs.coverLetterTitle || '[Zielrolle]';
    docs.coverLetterBody = `Sehr geehrte Damen und Herren,\n\n[Einstieg: Warum genau diese Rolle (${title}) und dieses Unternehmen]\n\n[Kern-Fit: 2 konkrete Nachweise aus meinen Projekten mit Wirkung]\n\n[Arbeitsweise & Führung: Wie ich Teams und Designsysteme weiterentwickle]\n\nIch freue mich auf ein persönliches Gespräch.\n\nMit freundlichen Grüßen\n${s.identity?.fullName || ''}`;
    scheduleSave({ immediate: true });
    renderCoverView(body);
  });
  body.querySelector('#covExportBtn').addEventListener('click', () => {
    const out = [docs.coverLetterRecipient, docs.coverLetterTitle, docs.coverLetterBody].filter(Boolean).join('\n\n');
    triggerFileDownload(`Anschreiben_${stamp()}.txt`, out, 'text/plain;charset=utf-8');
    showToast('Anschreiben gespeichert');
  });
}

// --- 7. KI-Werkstatt & Freigaben (V5/V6 Privacy Workbench cleanly unified) ---
function renderWorkshopView(body) {
  const s = Store.state;
  const tabs = [
    ['excerpts', 'Freigabe-Werkstatt'],
    ['claims', `KI-Rücklauf (${(s.v5.claims || []).length})`],
    ['archive', `KI-Analysearchiv (${(s.v6.analyses || []).length})`],
    ['master', 'Privates Master-Dokument']
  ];

  body.innerHTML = `
    <div class="subnav" style="margin-top:0">
      ${tabs.map(([id, lbl]) => `<button type="button" data-ws-sub="${id}" ${workshopSub === id ? 'aria-current="page"' : ''}>${esc(lbl)}</button>`).join('')}
    </div>
    <div id="ws-inner"></div>
  `;

  body.querySelectorAll('[data-ws-sub]').forEach(btn => {
    btn.addEventListener('click', () => { workshopSub = btn.dataset.wsSub; renderWorkshopView(body); });
  });

  const inner = body.querySelector('#ws-inner');
  if (workshopSub === 'excerpts') renderWsExcerpts(inner);
  else if (workshopSub === 'claims') renderWsClaims(inner);
  else if (workshopSub === 'archive') renderWsArchive(inner);
  else renderWsMaster(inner);
}

function renderWsExcerpts(inner) {
  const s = Store.state;
  const map = buildSourceMap(s, Store.catalog);
  const available = [...map.values()].filter(r => !r.blocked && r.text.trim() && (!excerptQuery || `${r.id} ${r.label} ${r.text}`.toLowerCase().includes(excerptQuery.toLowerCase())));
  const scope = Store.ui.excerptsScope || 'KI-Profil';
  const approved = approvedExcerptsForScope(scope, s, Store.catalog);

  inner.innerHTML = `
    <div class="notice">Nur manuell redigierte und explizit je Verwendungszweck freigegebene Auszüge verlassen die App. Jede Änderung am Original oder Text hebt die alte Freigabe automatisch auf.</div>

    <div class="grid-2" style="align-items:start">
      <div class="card">
        <h3>1. Quelle als Auszug übernehmen</h3>
        <input type="search" id="extQuery" value="${esc(excerptQuery)}" placeholder="Antwort, Projekt, Wert oder Arbeitsprobe suchen…" style="width:100%;padding:8px 10px;border-radius:8px;border:1px solid var(--line-strong);margin-bottom:8px">
        <div style="max-height:320px;overflow-y:auto">
          ${available.slice(0, 40).map(r => `
            <div class="lineitem">
              <div>
                <span class="qid">${esc(r.id)}</span> <span class="chip neutral">${esc(r.type)}</span>
                <div style="font-size:13px"><b>${esc(r.label)}</b></div>
              </div>
              <button type="button" class="sm" data-ext-add="${esc(r.id)}">+ Auszug</button>
            </div>
          `).join('') || '<p class="tiny">Keine passenden freigebaren Quellen.</p>'}
        </div>
      </div>

      <div class="card">
        <h3>3. Export-Vorschau (${approved.length} freigegeben)</h3>
        <label class="field">Verwendungszweck
          <select id="extScopeSel">
            ${WS_SCOPES.map(sc => `<option value="${esc(sc)}" ${scope === sc ? 'selected' : ''}>${esc(sc)}</option>`).join('')}
          </select>
        </label>
        <div class="actions-row">
          <button type="button" class="primary" id="extExportMd" ${!approved.length ? 'disabled' : ''}>Freigegebene Auswahl .md ↓</button>
          <button type="button" id="extExportJson" ${!approved.length ? 'disabled' : ''}>Auswahl .json ↓</button>
        </div>
        <pre style="white-space:pre-wrap;font-size:12px;background:var(--surface-alt);padding:10px;border-radius:8px;max-height:240px;overflow:auto;margin-top:10px">${esc(approved.map(e => `### ${e.id} · ${e.label}\n${e.text}`).join('\n\n') || 'Noch keine Auszüge für diesen Zweck bestätigt.')}</pre>
      </div>
    </div>

    <div class="card">
      <h3>2. Redigierte Auszüge (${s.v5.excerpts.length})</h3>
      ${s.v5.excerpts.map(e => {
        const cur = isExcerptCurrent(e, s, map);
        return `
          <div class="card" style="background:var(--surface-alt);border-left:4px solid ${cur ? 'var(--accent)' : 'var(--warn)'}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
              <b>${esc(e.id)} · Quell-ID: ${esc(e.source)}</b>
              <button type="button" class="sm danger" data-ext-del="${esc(e.id)}">Löschen</button>
            </div>
            ${!cur ? '<div class="notice warn" style="margin:8px 0">Originalquelle geändert oder gesperrt – Freigaben automatisch deaktiviert.</div>' : ''}
            <div class="fields-grid" style="margin-top:8px">
              <label class="field full">Neutrale Bezeichnung im Export
                <input type="text" data-ext-edit="${esc(e.id)}" data-ext-f="label" value="${esc(e.label || '')}">
              </label>
              <label class="field full">Redigierter Text
                <textarea class="short" data-ext-edit="${esc(e.id)}" data-ext-f="text">${esc(e.text || '')}</textarea>
              </label>
            </div>
            <div class="actions-row">
              ${WS_SCOPES.map(sc => `
                <label style="display:flex;align-items:center;gap:6px;font-size:13px;cursor:pointer">
                  <input type="checkbox" data-ext-scope="${esc(e.id)}" value="${esc(sc)}" ${isExcerptAllowed(e, sc, s, map) ? 'checked' : ''} ${!cur ? 'disabled' : ''}>
                  ${esc(sc)} freigeben
                </label>
              `).join('')}
            </div>
          </div>
        `;
      }).join('') || '<div class="empty-state">Noch keine Auszüge erstellt.</div>'}
    </div>
  `;

  inner.querySelector('#extQuery')?.addEventListener('input', e => { excerptQuery = e.target.value; renderWsExcerpts(inner); });
  inner.querySelector('#extScopeSel')?.addEventListener('change', e => { Store.ui.excerptsScope = e.target.value; renderWsExcerpts(inner); });

  inner.querySelectorAll('[data-ext-add]').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.extAdd;
      if (s.v5.excerpts.some(e => e.source === id)) { showToast('Auszug existiert bereits.'); return; }
      const r = map.get(id);
      if (!r || r.blocked) return;
      const eid = `EXT-${String(++s.v5.seq).padStart(4, '0')}`;
      s.v5.excerpts.unshift({ id: eid, source: id, baseline: r.baseline, label: '', text: r.text, scopes: [], approvals: {} });
      scheduleSave({ immediate: true });
      renderWsExcerpts(inner);
    });
  });

  inner.querySelectorAll('[data-ext-edit]').forEach(el => {
    el.addEventListener('input', () => {
      const ex = s.v5.excerpts.find(x => x.id === el.dataset.extEdit);
      if (!ex) return;
      ex[el.dataset.extF] = el.value;
      ex.scopes = [];
      ex.approvals = {};
      scheduleSave();
    });
  });

  inner.querySelectorAll('[data-ext-scope]').forEach(cb => {
    cb.addEventListener('change', () => {
      const ex = s.v5.excerpts.find(x => x.id === cb.dataset.extScope);
      if (!ex) return;
      const sc = cb.value;
      if (cb.checked) {
        if (!ex.scopes.includes(sc)) ex.scopes.push(sc);
        ex.approvals[sc] = JSON.stringify([ex.label, ex.text, ex.baseline]);
      } else {
        ex.scopes = ex.scopes.filter(x => x !== sc);
        delete ex.approvals[sc];
      }
      scheduleSave({ immediate: true });
      renderWsExcerpts(inner);
    });
  });

  inner.querySelectorAll('[data-ext-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.v5.excerpts = s.v5.excerpts.filter(x => x.id !== btn.dataset.extDel);
      scheduleSave({ immediate: true });
      renderWsExcerpts(inner);
    });
  });

  inner.querySelector('#extExportMd')?.addEventListener('click', () => {
    const md = ['# Profil-Auszüge · ' + scope, sharePrompt(scope), ...approved.map(e => `### ${e.id} · ${e.label}\n${e.text}`)].join('\n\n');
    triggerFileDownload(`Career-Profil_${scope}_${stamp()}.md`, md, 'text/markdown;charset=utf-8');
  });

  inner.querySelector('#extExportJson')?.addEventListener('click', () => {
    const obj = { format: 'career-profile-excerpts', version: 7, purpose: scope, created: new Date().toISOString(), instructions: sharePrompt(scope), excerpts: approved };
    triggerFileDownload(`Career-Profil_${scope}_${stamp()}.json`, JSON.stringify(obj, null, 2), 'application/json');
  });
}

function renderWsClaims(inner) {
  const s = Store.state;
  const map = buildSourceMap(s, Store.catalog);

  inner.innerHTML = `
    <div class="card">
      <h3>KI-Aussagen prüfen & importieren</h3>
      <p class="tiny">Kopiere strukturiertes JSON (<code>career-profile-claims</code>) einer KI hier hinein. Der Originaltext wird automatisch im privaten KI-Archiv gesichert; Aussagen werden erst durch dein manuelles „Annehmen“ aktiv.</p>
      <textarea id="clmImportTxt" class="short" placeholder='{"format":"career-profile-claims","claims":[{"text":"...","category":"Creative DNA","type":"Interpretation","refs":["Q-A-001"],"note":"..."}]}'>${esc(claimInputDraft)}</textarea>
      ${claimInputError ? `<p class="tiny" style="color:var(--danger)">${esc(claimInputError)}</p>` : ''}
      <div class="actions-row">
        <button type="button" class="primary" id="clmImportBtn">Vorschläge importieren</button>
        <button type="button" id="clmNewBtn">+ Eigene Aussage</button>
      </div>
    </div>

    ${(s.v5.claims || []).map(c => {
      const cur = isClaimCurrent(c, s, map);
      const helpers = { isClaimCurrent, isExcerptCurrent, isExcerptAllowed, map };
      const allRefsPublic = Array.isArray(c.refs) && c.refs.length > 0 && c.refs.every(r => isRefPubliclyEligible(r, s, Store.catalog, helpers));
      const pubActive = cur && allRefsPublic && c.publicApproved === true && c.publicApprovalKey === claimPublicApprovalKey(c);
      return `
        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
            <span><span class="qid">${esc(c.id)}</span> <span class="chip ${cur ? '' : 'warn'}">${esc(cur ? 'Aktuell angenommen' : c.status)}</span> ${pubActive ? '<span class="chip">Öffentlich im Profil-Pass</span>' : ''}</span>
            <button type="button" class="sm danger" data-clm-del="${esc(c.id)}">Löschen</button>
          </div>
          <div class="fields-grid" style="margin-top:8px">
            <label class="field">Profilfeld<input type="text" data-clm-edit="${esc(c.id)}" data-f="category" value="${esc(c.category || '')}"></label>
            <label class="field">Typ
              <select data-clm-edit="${esc(c.id)}" data-f="type">
                ${['Selbstauskunft', 'Interpretation', 'Belegbehauptung'].map(t => `<option value="${t}" ${c.type === t ? 'selected' : ''}>${t}</option>`).join('')}
              </select>
            </label>
            <label class="field full">Aussage<textarea class="short" data-clm-edit="${esc(c.id)}" data-f="text">${esc(c.text || '')}</textarea></label>
            <label class="field full">Referenz-IDs (Komma-getrennt)<input type="text" data-clm-edit="${esc(c.id)}" data-f="refs" value="${esc((c.refs || []).join(', '))}"></label>
          </div>
          <div class="actions-row" style="justify-content:space-between">
            <div class="actions-row" style="margin:0">
              <button type="button" class="sm primary" data-clm-accept="${esc(c.id)}">Manuell annehmen</button>
              <button type="button" class="sm" data-clm-reject="${esc(c.id)}">Zurückweisen</button>
            </div>
            <label style="display:flex;align-items:center;gap:6px;font-size:12.5px;${!cur || !allRefsPublic ? 'opacity:0.6' : 'cursor:pointer'}" title="${!allRefsPublic ? 'Mindestens eine Quelle/Auszug ist nicht öffentlich („Website“) freigegeben.' : ''}">
              <input type="checkbox" data-clm-pub="${esc(c.id)}" ${pubActive ? 'checked' : ''} ${!cur || !allRefsPublic ? 'disabled' : ''}>
              Im öffentlichen Profil-Pass freigeben
            </label>
          </div>
        </div>
      `;
    }).join('') || '<div class="empty-state">Noch keine Profil-Aussagen vorhanden.</div>'}
  `;

  inner.querySelector('#clmImportTxt')?.addEventListener('input', e => { claimInputDraft = e.target.value; });
  inner.querySelector('#clmImportBtn')?.addEventListener('click', () => {
    try {
      const clean = claimInputDraft.trim().replace(/^```(?:json)?\s*/, '').replace(/\s*```$/, '');
      const o = JSON.parse(clean);
      if (!safeKeys(o) || o.format !== 'career-profile-claims' || !Array.isArray(o.claims) || !o.claims.length) {
        throw new Error('Ungültiges Format (erwartet format: "career-profile-claims" und claims[]).');
      }
      const addedIds = [];
      for (const x of o.claims) {
        const cid = `CLM-${String(++s.v5.seq).padStart(4, '0')}`;
        s.v5.claims.unshift({
          id: cid,
          text: String(x.text || ''),
          category: String(x.category || 'Profil'),
          type: ['Selbstauskunft', 'Interpretation', 'Belegbehauptung'].includes(x.type) ? x.type : 'Interpretation',
          refs: Array.isArray(x.refs) ? [...new Set(x.refs.map(String))] : [],
          note: String(x.note || ''),
          status: 'Entwurf',
          snapshot: {},
          acceptedText: '',
          acceptedMeta: '',
          created: new Date().toISOString()
        });
        addedIds.push(cid);
      }
      s.v6.analyses.push({
        id: `ANA-${String(++s.v6.seq).padStart(6, '0')}`,
        title: `KI-Rücklauf · ${addedIds.length} Aussagen`,
        system: 'Externe KI',
        date: new Date().toISOString().slice(0, 10),
        scope: 'Profilvorschläge',
        text: clean,
        status: 'Ungeprüft',
        note: 'Automatisch archiviert.',
        dataAt: s.updated || '',
        refs: addedIds
      });
      claimInputDraft = '';
      claimInputError = '';
      scheduleSave({ immediate: true });
      showToast(`${addedIds.length} Aussagen importiert`);
      renderWsClaims(inner);
    } catch (err) {
      claimInputError = err.message;
      renderWsClaims(inner);
    }
  });

  inner.querySelector('#clmNewBtn')?.addEventListener('click', () => {
    const cid = `CLM-${String(++s.v5.seq).padStart(4, '0')}`;
    s.v5.claims.unshift({ id: cid, text: '', category: '', type: 'Selbstauskunft', refs: [], note: '', status: 'Entwurf', snapshot: {}, acceptedText: '', acceptedMeta: '', created: new Date().toISOString() });
    scheduleSave({ immediate: true });
    renderWsClaims(inner);
  });

  inner.querySelectorAll('[data-clm-edit]').forEach(el => {
    const evt = el.tagName === 'SELECT' ? 'change' : 'input';
    el.addEventListener(evt, () => {
      const c = s.v5.claims.find(x => x.id === el.dataset.clmEdit);
      if (!c) return;
      c[el.dataset.f] = el.dataset.f === 'refs' ? el.value.split(',').map(s => s.trim()).filter(Boolean) : el.value;
      c.publicApproved = false;
      c.publicApprovalKey = '';
      scheduleSave();
    });
  });

  inner.querySelectorAll('[data-clm-accept]').forEach(btn => {
    btn.addEventListener('click', () => {
      const c = s.v5.claims.find(x => x.id === btn.dataset.clmAccept);
      if (!c || !c.text.trim() || !c.refs.length || c.refs.some(r => refSnapshot(r, s, map) === null)) {
        showToast('Aussage benötigt Text und gültige, nicht gesperrte Referenz-IDs.', { type: 'warn' });
        return;
      }
      c.snapshot = Object.fromEntries(c.refs.map(r => [r, refSnapshot(r, s, map)]));
      c.acceptedText = c.text;
      c.acceptedMeta = JSON.stringify([c.category, c.type, c.refs]);
      c.status = 'Angenommen';
      // Accepted does NOT mean public: explicit opt-in required afterwards
      c.publicApproved = false;
      c.publicApprovalKey = '';
      scheduleSave({ immediate: true });
      showToast('Aussage angenommen (intern/privat; öffentliche Freigabe separat wählen)');
      renderWsClaims(inner);
    });
  });

  inner.querySelectorAll('[data-clm-pub]').forEach(cb => {
    cb.addEventListener('change', () => {
      const c = s.v5.claims.find(x => x.id === cb.dataset.clmPub);
      if (!c) return;
      const helpers = { isClaimCurrent, isExcerptCurrent, isExcerptAllowed, map };
      if (cb.checked) {
        if (!isClaimCurrent(c, s, map) || !c.refs.every(r => isRefPubliclyEligible(r, s, Store.catalog, helpers))) {
          cb.checked = false;
          showToast('Mindestens eine Referenz ist nicht öffentlich freigegeben.', { type: 'warn' });
          return;
        }
        c.publicApproved = true;
        c.publicApprovalKey = claimPublicApprovalKey(c);
      } else {
        c.publicApproved = false;
        c.publicApprovalKey = '';
      }
      scheduleSave({ immediate: true });
      renderWsClaims(inner);
    });
  });

  inner.querySelectorAll('[data-clm-reject]').forEach(btn => {
    btn.addEventListener('click', () => {
      const c = s.v5.claims.find(x => x.id === btn.dataset.clmReject);
      if (c) {
        c.status = 'Zurückgewiesen';
        c.publicApproved = false;
        c.publicApprovalKey = '';
        scheduleSave({ immediate: true });
        renderWsClaims(inner);
      }
    });
  });

  inner.querySelectorAll('[data-clm-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.v5.claims = s.v5.claims.filter(x => x.id !== btn.dataset.clmDel);
      scheduleSave({ immediate: true });
      renderWsClaims(inner);
    });
  });
}

function renderWsArchive(inner) {
  const s = Store.state;
  inner.innerHTML = `
    <div class="notice">Rohtexte aus dem KI-Analysearchiv bleiben strikt privat und fließen niemals automatisch in öffentliche oder Zweck-Exporte ein.</div>
    <div class="actions-row" style="margin-bottom:12px">
      <button type="button" class="primary" id="anaAddBtn">+ Neue KI-Analyse archivieren</button>
    </div>
    ${(s.v6.analyses || []).slice().reverse().map(a => `
      <details class="card">
        <summary style="cursor:pointer"><b>${esc(a.id)} · ${esc(a.title || 'Unbenannte Analyse')}</b> <span class="chip neutral">${esc(a.status)}</span></summary>
        <div class="fields-grid" style="margin-top:10px">
          <label class="field">Titel<input type="text" data-ana-id="${esc(a.id)}" data-f="title" value="${esc(a.title || '')}"></label>
          <label class="field">Modell / System<input type="text" data-ana-id="${esc(a.id)}" data-f="system" value="${esc(a.system || '')}"></label>
          <label class="field full">Originaltext<textarea data-ana-id="${esc(a.id)}" data-f="text">${esc(a.text || '')}</textarea></label>
        </div>
        <button type="button" class="sm danger" data-ana-del="${esc(a.id)}" style="margin-top:8px">Löschen</button>
      </details>
    `).join('') || '<div class="empty-state">Noch keine KI-Analysen archiviert.</div>'}
  `;

  inner.querySelector('#anaAddBtn')?.addEventListener('click', () => {
    s.v6.analyses.push({
      id: `ANA-${String(++s.v6.seq).padStart(6, '0')}`,
      title: '', system: '', date: new Date().toISOString().slice(0, 10), scope: '', text: '', status: 'Ungeprüft', note: '', dataAt: '', refs: []
    });
    scheduleSave({ immediate: true });
    renderWsArchive(inner);
  });
  inner.querySelectorAll('[data-ana-id]').forEach(el => {
    el.addEventListener('input', () => {
      const a = s.v6.analyses.find(x => x.id === el.dataset.anaId);
      if (a) { a[el.dataset.f] = el.value; scheduleSave(); }
    });
  });
  inner.querySelectorAll('[data-ana-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.v6.analyses = s.v6.analyses.filter(x => x.id !== btn.dataset.anaDel);
      scheduleSave({ immediate: true });
      renderWsArchive(inner);
    });
  });
}

function renderWsMaster(inner) {
  const s = Store.state;
  inner.innerHTML = `
    <div class="notice warn">Das private Master-Dokument enthält alle Antworten, Werte, Interessen, Register und Arbeitsproben-Metadaten. Rohtexte aus dem KI-Archiv bleiben getrennt.</div>
    <div class="card">
      <h2>Vollständiges Career Master Dokument exportieren</h2>
      <div class="actions-row">
        <button type="button" class="primary" id="mExpHtml">Visueller Bericht .html / PDF ↓</button>
        <button type="button" id="mExpMd">KI-Master-Dokument .md ↓</button>
        <button type="button" id="mExpJson">Strukturierter Bericht .json ↓</button>
      </div>
    </div>
  `;

  inner.querySelector('#mExpHtml').onclick = () => {
    triggerFileDownload(`Career-Master-Profile_V7_${stamp()}.html`, buildFullMasterHtml(s, Store.catalog), 'text/html;charset=utf-8');
    showToast('Master-HTML heruntergeladen');
  };
  inner.querySelector('#mExpMd').onclick = () => {
    triggerFileDownload(`Career-Master-Profile_V7_${stamp()}.md`, buildFullMasterMarkdown(s, Store.catalog), 'text/markdown;charset=utf-8');
    showToast('Master-Markdown heruntergeladen');
  };
  inner.querySelector('#mExpJson').onclick = () => {
    triggerFileDownload(`Career-Master-Profile_V7_${stamp()}.json`, JSON.stringify(buildFullSnapshot(s, Store.catalog), null, 2), 'application/json');
    showToast('Master-JSON heruntergeladen');
  };
}
