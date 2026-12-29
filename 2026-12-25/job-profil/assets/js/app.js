// Career Studio V8 Main Application Shell & Router (Server-First Web Edition)

import { apiLogout, setCsrfToken } from './api.js';
import {
  initiateProtectedLogout,
  openRecoveryCandidatesModal,
  openSaveStatusModal
} from './backup-menu.js';
import { esc, triggerFileDownload } from './exporters.js';
import { getGamificationStats } from './gamification.js';
import {
  applyTheme,
  bootStore,
  flushRecoveryJournalNow,
  flushSave,
  getSyncState,
  initStore,
  navigate,
  resumeLastTask,
  saveUnsyncedBuffer,
  scheduleSave,
  setSyncHandlers,
  Store,
  subscribe
} from './state.js';
import {
  openCommandPalette,
  openConflictModal,
  openReloginModal,
  showToast
} from './ui.js';
import { renderCollect } from './views/collect.js';
import { renderCreate } from './views/create.js';
import { renderDashboard } from './views/dashboard.js';
import { renderDiscover } from './views/discover.js';
import { renderExplore } from './views/explore.js';
import { handleUniversalImportFile, renderWorkspace } from './views/workspace.js';

const NAV_ITEMS = [
  ['dashboard', '⌂', 'Dashboard', 'Übersicht & Start'],
  ['discover', '01', 'Discover', 'Profil & Reflexion'],
  ['collect', '02', 'Collect', 'Bilder & Projekte'],
  ['create', '03', 'Create', 'CV & Portfolio'],
  ['explore', '04', 'Explore', 'Stellenabgleich'],
  ['workspace', '05', 'Workspace', 'Backups & Konto']
];

export function renderApp() {
  const navEl = document.getElementById('v8-nav');
  const appEl = document.getElementById('v8-app');
  const levelEl = document.getElementById('v8-sidebar-level');
  const themeBtn = document.getElementById('v8-theme-btn');

  if (!navEl || !appEl) return;
  const { area, sub } = Store.route;

  navEl.innerHTML = NAV_ITEMS.map(([id, num, label, desc]) => `
    <button type="button" class="nav-btn ${area === id ? 'active' : ''}" data-nav-area="${id}" ${area === id ? 'aria-current="page"' : ''}>
      <span class="nav-num">${num}</span>
      <span class="nav-meta">
        <span>${esc(label)}</span>
        <span class="nav-sub">${esc(desc)}</span>
      </span>
    </button>
  `).join('');

  navEl.querySelectorAll('[data-nav-area]').forEach(btn => {
    btn.addEventListener('click', () => navigate(btn.dataset.navArea));
  });

  if (levelEl) {
    const stats = getGamificationStats(Store.state);
    if (stats.enabled) {
      levelEl.hidden = false;
      levelEl.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center">
          <b>Lv. 0${stats.level} · ${esc(stats.levelName)}</b>
          <span class="tabular" style="color:var(--accent);font-weight:700">${stats.xp} XP</span>
        </div>
        <div class="bar" style="margin:6px 0"><span style="width:${stats.progressToNext}%"></span></div>
        <div class="tiny">Heute: ${stats.todaySteps}/${stats.goal} · Serie: ${stats.streak}d</div>
      `;
    } else {
      levelEl.hidden = true;
    }
  }

  updateSavePill();
  if (themeBtn) {
    const t = Store.state.v6.theme || 'system';
    themeBtn.textContent = `Design: ${t === 'dark' ? 'Dunkel' : t === 'light' ? 'Hell' : 'System'}`;
  }

  if (area === 'dashboard') renderDashboard(appEl);
  else if (area === 'discover') renderDiscover(appEl, sub || 'mission');
  else if (area === 'collect') renderCollect(appEl, sub || 'assets');
  else if (area === 'create') renderCreate(appEl, sub || 'pass');
  else if (area === 'explore') renderExplore(appEl, sub || 'jobs');
  else renderWorkspace(appEl, sub || 'backups');
}

function updateSavePill() {
  const el = document.getElementById('v8-save-status');
  if (!el) return;
  const sync = getSyncState();
  el.textContent = sync.label;
  el.dataset.syncCode = sync.code;
  el.classList.toggle('warn', sync.tone === 'warn' || sync.tone === 'danger');
  el.title = sync.detail;
}

export async function startCareerStudioV8(bootData, catalogData) {
  globalThis.__STUDIO_BOOT__ = bootData;
  if (bootData.csrfToken) setCsrfToken(bootData.csrfToken);

  initStore(catalogData);
  setSyncHandlers({
    onConflict: payload => openConflictModal(payload, triggerFileDownload),
    onSessionExpired: () => openReloginModal()
  });

  await bootStore(bootData);

  subscribe(reason => {
    if (reason === 'save-status') {
      updateSavePill();
      return;
    }
    renderApp();
  });

  const statusPill = document.getElementById('v8-save-status');
  if (statusPill) {
    statusPill.style.cursor = 'pointer';
    statusPill.addEventListener('click', () => openSaveStatusModal());
  }

  document.getElementById('v8-cmd-btn')?.addEventListener('click', () => openCommandPalette());
  document.getElementById('v8-theme-btn')?.addEventListener('click', () => {
    const cur = Store.state.v6.theme || 'system';
    Store.state.v6.theme = cur === 'system' ? 'light' : cur === 'light' ? 'dark' : 'system';
    applyTheme();
    scheduleSave({ immediate: true });
    renderApp();
  });
  document.getElementById('v8-backup-btn')?.addEventListener('click', () => navigate('workspace', 'backups'));
  document.getElementById('v8-import-btn')?.addEventListener('click', () => document.getElementById('v8-global-file')?.click());
  document.getElementById('v8-global-file')?.addEventListener('change', async e => {
    if (e.target.files?.[0]) await handleUniversalImportFile(e.target.files[0]);
    e.target.value = '';
  });
  document.getElementById('v8-logout-btn')?.addEventListener('click', async () => {
    await initiateProtectedLogout();
  });

  document.addEventListener('keydown', e => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      openCommandPalette();
    }
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 's') {
      e.preventDefault();
      flushSave().then(res => { if (res) showToast('Auf Server gespeichert'); });
    }
  });

  window.addEventListener('offline', () => {
    saveUnsyncedBuffer();
    flushRecoveryJournalNow('offline');
    Store.offlineUnsynced = true;
    if (Store.dirty) {
      Store.saveError = 'Offline (Verbindung getrennt – Entwurf lokal gepuffert)';
    }
    updateSavePill();
  });

  window.addEventListener('online', () => {
    if (Store.offlineUnsynced || Store.dirty) {
      flushSave('reconnect-sync');
    }
  });

  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden' && Store.dirty) {
      saveUnsyncedBuffer();
      flushRecoveryJournalNow('visibility-hidden');
    }
  });

  window.addEventListener('pagehide', () => {
    if (Store.dirty) {
      saveUnsyncedBuffer();
      flushRecoveryJournalNow('pagehide');
    }
  });

  window.addEventListener('beforeunload', e => {
    if (Store.dirty) {
      saveUnsyncedBuffer();
      flushRecoveryJournalNow('beforeunload');
      e.preventDefault();
      e.returnValue = '';
    }
  });

  globalThis.__CAREER_STUDIO_V8__ = {
    Store,
    navigate,
    flushSave,
    flushRecoveryJournalNow,
    resumeLastTask,
    openRecoveryCandidatesModal
  };
  renderApp();
}

if (typeof document !== 'undefined') {
  (async () => {
    const bootEl = document.getElementById('v8-boot');
    const catEl = document.getElementById('v8-catalog');
    if (!bootEl || !catEl) return;
    const bootData = JSON.parse(bootEl.textContent);
    const catalogData = JSON.parse(catEl.textContent);
    await startCareerStudioV8(bootData, catalogData);
  })().catch(err => {
    const app = document.getElementById('v8-app');
    if (app) app.innerHTML = `<div class="notice danger">Startfehler: ${esc(err.message)}</div>`;
    console.error(err);
  });
}
