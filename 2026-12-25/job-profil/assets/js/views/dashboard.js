// Career Studio V8 Dashboard (Server-First Web Edition).

import { CORE_ID_SET } from '../../data/semantics.js';
import { getBoot } from '../api.js';
import { openRecoveryCandidatesModal } from '../backup-menu.js';
import { esc, stamp, triggerFileDownload } from '../exporters.js';
import { getBadges, getGamificationStats } from '../gamification.js';
import { isAnswered, isUsableAnswer, migrateToV8 } from '../migration.js';
import {
  discardUnsyncedBuffer,
  flushSave,
  getUnsyncedBuffer,
  navigate,
  questionInstances,
  resumeLastTask,
  Store
} from '../state.js';
import { showToast } from '../ui.js';

export function renderDashboard(container) {
  const s = Store.state;
  const boot = getBoot();
  const ins = questionInstances();
  const coreItems = ins.filter(x => CORE_ID_SET.has(x.q.id));
  const coreDone = coreItems.filter(x => isAnswered(s.answers[x.key])).length;
  const totalAnswered = ins.filter(x => isUsableAnswer(s.answers[x.key])).length;

  const mediaAssets = s.v7.mediaAssets || [];
  const projects = [
    ...(s.records['Berufliche Projekte'] || []),
    ...(s.records['Unabhängige Projekte'] || [])
  ];
  const jobs = s.v5.jobs || [];
  const stats = getGamificationStats(s);
  const badges = getBadges(s, stats);

  const nextCoreIndex = Math.min(coreDone, coreItems.length);
  const cvReady = Boolean(s.identity?.fullName?.trim() && (s.records.Timeline || []).length > 0);
  const passReady = Boolean(totalAnswered >= 5 && (s.v6.values?.length >= 1 || s.v5.claims?.length >= 1));
  const portfolioReady = (s.v7.portfolioCollections || []).some(c => (c.assetIds?.length || 0) >= 2);

  container.innerHTML = `
    <div class="eyebrow">CAREER STUDIO V8 · WEB EDITION (${esc(boot.username || 'Privat')})</div>
    <h1>Dein Studio.</h1>
    <p class="muted" style="margin-bottom:18px">Entwickle dein Profil. Sammle deine Arbeit. Gestalte deinen nächsten Karriereschritt.</p>

    ${Store.offlineUnsynced ? `
      <div class="notice danger">
        <b>Verbindungsfehler:</b> Letzte Änderungen konnten noch nicht auf dem Server gespeichert werden.
        <div class="actions-row" style="margin-top:8px">
          <button type="button" class="sm primary" id="dashRetrySync">Jetzt erneut synchronisieren</button>
          <button type="button" class="sm" id="dashEmergencyDownload">Ungesicherten Stand lokal als .json sichern ↓</button>
        </div>
      </div>
    ` : ''}

    ${Store.recoveryQuotaError ? `
      <div class="notice danger">
        <b>Lokales Browser-Speicherlimit erreicht:</b> Weitere Änderungen können im IndexedDB-Notfalljournal nicht lokal gepuffert werden.
        <div class="actions-row" style="margin-top:8px">
          <button type="button" class="sm primary" id="dashQuotaExportBtn">Notfallstand jetzt herunterladen ↓</button>
        </div>
      </div>
    ` : ''}

    ${(Store.recoveryCandidates || []).length ? `
      <div class="notice warn">
        <b>Wiederherstellbarer Notfallstand (Recovery-Journal):</b> ${Store.recoveryCandidates.length} lokale Sicherung(en) aus früherer Sitzung / Browser-Abbruch gefunden.
        <div class="actions-row" style="margin-top:8px">
          <button type="button" class="sm primary" id="dashOpenIdbRecovery">Prüfen &amp; Wiederherstellen…</button>
        </div>
      </div>
    ` : ''}

    ${Store.hasUnsyncedBufferPrompt ? `
      <div class="notice warn">
        <b>Nicht übertragener Zwischenstand erkannt:</b> ${Store.unsyncedBufferConflict
          ? 'Seit dieser lokalen Sicherung wurde auf dem Server bereits eine neuere Revision gespeichert. Prüfe oder exportiere den Entwurf bewusst vor dem Überschreiben.'
          : 'Eine frühere Sitzung hatte ungesicherte Änderungen vor einem Verbindungsabbruch.'}
        <div class="actions-row">
          ${!Store.unsyncedBufferConflict ? '<button type="button" class="sm primary" id="dashRecoverBuffer">Entwurf auf Server übertragen</button>' : ''}
          <button type="button" class="sm" id="dashDownloadBuffer">Gepufferten Entwurf als .json laden ↓</button>
          <button type="button" class="sm" id="dashDiscardBuffer">Entwurf verwerfen</button>
        </div>
      </div>
    ` : ''}

    <div class="hero-card">
      <div class="eyebrow">DEINE NÄCHSTE MISSION</div>
      <h2 style="font-size:1.45rem;margin:6px 0">Was macht dich als Kreativen aus?</h2>
      <p>${coreDone < coreItems.length
        ? `Core Discovery · ${coreDone} von ${coreItems.length} Kernschritten bearbeitet · ca. 5 Minuten pro Etappe`
        : `Core Discovery vollständig (${coreItems.length}/${coreItems.length}) · bereit für Vertiefung, Projekte oder Portfolio`}
      </p>
      <div class="bar" style="max-width:460px;background:rgba(255,255,255,0.2);border:0;margin:12px 0">
        <span style="width:${coreItems.length ? Math.round((coreDone / coreItems.length) * 100) : 0}%;background:#c6ec7c"></span>
      </div>
      <div class="actions-row">
        <button class="primary" id="dashStartMission">${coreDone === 0 ? 'Erste Frage starten →' : `Weiter bei Schritt ${nextCoreIndex + 1} →`}</button>
        ${s.v7?.resumeState?.area && s.v7.resumeState.area !== 'dashboard' ? '<button id="dashResumeTask">Letzte Aufgabe fortsetzen</button>' : ''}
        <button id="dashGoUpload">+ Arbeitsprobe hochladen</button>
        <button id="dashGoProject">+ Neues Projekt</button>
      </div>
    </div>

    <div class="grid-4" style="margin-bottom:16px">
      <button class="card interactive-card" data-jump-area="discover" data-jump-sub="mission" style="text-align:left;display:block;width:100%">
        <div class="eyebrow">01 DISCOVER</div>
        <h3 style="margin-top:6px">Mein Profil</h3>
        <div class="tabular" style="font-size:1.5rem;font-weight:750">${totalAnswered}</div>
        <div class="tiny">Antworten · ${(s.v6.values || []).length} Werte · ${(s.v6.interests || []).length} Interessen</div>
      </button>

      <button class="card interactive-card" data-jump-area="collect" data-jump-sub="assets" style="text-align:left;display:block;width:100%">
        <div class="eyebrow">02 COLLECT · MEDIEN</div>
        <h3 style="margin-top:6px">Meine Arbeiten</h3>
        <div class="tabular" style="font-size:1.5rem;font-weight:750">${mediaAssets.length}</div>
        <div class="tiny">Visuelle Arbeitsproben & PDFs</div>
      </button>

      <button class="card interactive-card" data-jump-area="collect" data-jump-sub="projects" style="text-align:left;display:block;width:100%">
        <div class="eyebrow">02 COLLECT · PROJEKTE</div>
        <h3 style="margin-top:6px">Meine Projekte</h3>
        <div class="tabular" style="font-size:1.5rem;font-weight:750">${projects.length}</div>
        <div class="tiny">Case Studies & Referenzen</div>
      </button>

      <button class="card interactive-card" data-jump-area="explore" data-jump-sub="jobs" style="text-align:left;display:block;width:100%">
        <div class="eyebrow">04 EXPLORE</div>
        <h3 style="margin-top:6px">Meine Karriere</h3>
        <div class="tabular" style="font-size:1.5rem;font-weight:750">${jobs.length}</div>
        <div class="tiny">Stellenakten & Abgleiche</div>
      </button>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="eyebrow">03 CREATE</div>
        <h2>Deine Ergebnisse</h2>
        <div class="lineitem">
          <div>
            <b>Persönlicher Profil-Pass</b>
            <div class="tiny">Identität, Werte, Interessen & Kompetenzlandschaft</div>
          </div>
          <div class="actions-row" style="margin:0">
            <span class="chip ${passReady ? '' : 'neutral'}">${passReady ? 'Bereit' : 'In Vorbereitung'}</span>
            <button class="sm" data-jump-area="create" data-jump-sub="pass">Öffnen →</button>
          </div>
        </div>
        <div class="lineitem">
          <div>
            <b>Lebenslauf (ATS / Visual / Master)</b>
            <div class="tiny">${(s.records.Timeline || []).length} Stationen im Lebenslauf</div>
          </div>
          <div class="actions-row" style="margin:0">
            <span class="chip ${cvReady ? '' : 'neutral'}">${cvReady ? 'Bereit' : 'Noch offen'}</span>
            <button class="sm" data-jump-area="create" data-jump-sub="cv">Öffnen →</button>
          </div>
        </div>
        <div class="lineitem">
          <div>
            <b>Portfolio-Sammlungen</b>
            <div class="tiny">${(s.v7.portfolioCollections || []).length} Sammlungen · ${mediaAssets.filter(a => a.rights === 'Öffentlich freigegeben').length} öffentlich freigegeben</div>
          </div>
          <div class="actions-row" style="margin:0">
            <span class="chip ${portfolioReady ? '' : 'neutral'}">${portfolioReady ? 'Bereit' : 'Noch offen'}</span>
            <button class="sm" data-jump-area="create" data-jump-sub="portfolio">Öffnen →</button>
          </div>
        </div>
        <div class="lineitem">
          <div>
            <b>Stellenabgleich & KI-Briefing</b>
            <div class="tiny">Lokales Matching + kombiniertes Briefing</div>
          </div>
          <div class="actions-row" style="margin:0">
            <button class="sm" data-jump-area="explore" data-jump-sub="jobs">Stelle prüfen →</button>
          </div>
        </div>
      </div>

      ${stats.enabled ? `
        <div class="card">
          <div class="eyebrow">GAMIFICATION 3.0 · ARBEITSFORTSCHRITT</div>
          <div style="display:flex;justify-content:space-between;align-items:baseline;gap:10px">
            <h2>Level 0${stats.level} · ${esc(stats.levelName)}</h2>
            <span class="chip tabular">${stats.xp} XP</span>
          </div>
          <p class="tiny">${esc(stats.levelDesc)}${stats.nextLevel ? ` · noch ${stats.xpRemaining} XP bis ${stats.nextLevel.name}` : ' · Höchstes Level erreicht'}</p>
          <div class="bar" style="margin:10px 0"><span style="width:${stats.progressToNext}%"></span></div>
          <div class="tiny" style="margin-bottom:12px">
            Tagesziel: <b>${stats.todaySteps}/${stats.goal}</b> Meilensteine · Serie: <b>${stats.streak} Tage</b>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:6px">
            ${badges.map(b => `<span class="chip ${b.earned ? '' : 'neutral'}" title="${esc(b.desc)}">${b.icon} ${esc(b.title)}</span>`).join('')}
          </div>
        </div>
      ` : `
        <div class="card">
          <div class="eyebrow">FOKUSMODUS AKTIV</div>
          <h2>Ruhiger Arbeitsmodus</h2>
          <p class="muted">XP, Level und Serien sind ausgeblendet. Dein Fortschritt wird im Hintergrund weiter gesichert.</p>
          <button data-jump-area="workspace" data-jump-sub="settings">Fokusmodus in Einstellungen anpassen</button>
        </div>
      `}
    </div>
  `;

  container.querySelector('#dashRetrySync')?.addEventListener('click', () => flushSave('retry'));
  container.querySelector('#dashEmergencyDownload')?.addEventListener('click', () => {
    const payload = {
      exportType: 'emergency-unsynced-snapshot',
      exportedAt: new Date().toISOString(),
      containsUnsavedChanges: Boolean(Store.dirty || Store.offlineUnsynced),
      baseServerRevision: Store.serverRevision,
      ...Store.state
    };
    triggerFileDownload(`Studio_Notfallstand_${stamp()}.json`, JSON.stringify(payload, null, 2), 'application/json');
    showToast('Lokaler Notfallstand heruntergeladen');
  });
  container.querySelector('#dashRecoverBuffer')?.addEventListener('click', async () => {
    const buf = getUnsyncedBuffer();
    if (buf?.state) {
      Store.state = migrateToV8(buf.state, Store.baseCatalog);
      Store._localMutationSeq++;
      Store.dirty = true;
      const res = await flushSave('buffer-recovery');
      if (res) showToast('Zwischenstand synchronisiert');
      renderDashboard(container);
    }
  });
  container.querySelector('#dashDownloadBuffer')?.addEventListener('click', () => {
    const buf = getUnsyncedBuffer();
    if (buf?.state) {
      const payload = {
        exportType: 'emergency-unsynced-buffer',
        exportedAt: new Date().toISOString(),
        containsUnsavedChanges: true,
        bufferedAt: buf.savedAt || '',
        baseServerRevision: buf.baseRevision || null,
        ...buf.state
      };
      triggerFileDownload(`Studio_Zwischenstand_${stamp()}.json`, JSON.stringify(payload, null, 2), 'application/json');
      showToast('Gepufferter Entwurf heruntergeladen');
    }
  });
  container.querySelector('#dashDiscardBuffer')?.addEventListener('click', () => {
    discardUnsyncedBuffer();
    renderDashboard(container);
  });

  container.querySelector('#dashQuotaExportBtn')?.addEventListener('click', () => {
    container.querySelector('#dashEmergencyDownload')?.click() || triggerFileDownload(`Studio_Notfallstand_${stamp()}.json`, JSON.stringify({ exportType: 'emergency-unsynced-snapshot', containsUnsavedChanges: true, ...Store.state }, null, 2), 'application/json');
  });
  container.querySelector('#dashOpenIdbRecovery')?.addEventListener('click', () => openRecoveryCandidatesModal());
  container.querySelector('#dashResumeTask')?.addEventListener('click', () => resumeLastTask());
  container.querySelector('#dashStartMission')?.addEventListener('click', () => navigate('discover', 'mission'));
  container.querySelector('#dashGoUpload')?.addEventListener('click', () => navigate('collect', 'assets'));
  container.querySelector('#dashGoProject')?.addEventListener('click', () => navigate('collect', 'projects'));
  container.querySelectorAll('[data-jump-area]').forEach(btn => {
    btn.addEventListener('click', () => navigate(btn.dataset.jumpArea, btn.dataset.jumpSub || ''));
  });
}
