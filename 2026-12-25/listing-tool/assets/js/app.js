// Listing Desk V2.0.1 Main Application Shell & Sync Orchestration

import { apiGetRecoveryKey, apiLogin, apiLogout, downloadBytes } from './api.js';
import { getStatusMeta } from './catalog.js';
import { cleanFieldValue } from './prompt-engine.js';
import {
  clearTabRecoveryEntry,
  persistPassphraseProtectedSnapshot,
  unlockPassphraseCandidate,
  updateServerRecoveryKey
} from './recovery.js';
import {
  addHistoryEntry,
  applyLocalRecovery,
  applyTheme,
  bootStore,
  createArticleRecord,
  flushSave,
  markDirty,
  notifyRender,
  notifyStatus,
  setSyncHandlers,
  Store,
  subscribe,
  subscribeStatus
} from './state.js';
import { closeDialog, el, formatDateDe, openDialog, showToast } from './ui.js';
import { renderDashboard } from './views/dashboard.js';
import { renderEditor } from './views/editor.js';
import { renderTemplates } from './views/templates.js';
import { handleBackupFileSelection, renderWorkspace } from './views/workspace.js';

const NAV_ITEMS = [
  { id: 'dashboard', label: '01 Übersicht & PStTG' },
  { id: 'editor', label: '02 Artikel-Studio' },
  { id: 'templates', label: '03 Profil & Vorlagen' },
  { id: 'workspace', label: '04 Backup & Server' }
];

function guardNavigation(fn) {
  if (Store.activeUploads > 0) {
    showToast('Es laufen noch Medien-Uploads — bitte kurz warten.', { error: true });
    return;
  }
  fn();
}

function renderNav() {
  const nav = document.getElementById('ld2-nav');
  if (!nav) return;
  const count = (Store.state?.articles || []).length;
  nav.replaceChildren(
    ...NAV_ITEMS.map(item =>
      el('button', {
        type: 'button',
        class: `nav-btn ${Store.route === item.id ? 'active' : ''}`,
        'data-route': item.id,
        onclick: () => guardNavigation(() => {
          Store.route = item.id;
          notifyRender();
        })
      },
      el('span', { text: item.label }),
      item.id === 'editor' ? el('span', { class: 'nav-count', text: String(count) }) : null)
    )
  );
}

function renderSidebarArticles() {
  const host = document.getElementById('ld2-sidebar-articles');
  if (!host || !Store.state) return;
  const sorted = [...(Store.state.articles || [])]
    .sort((a, b) => String(b.updatedAt || '').localeCompare(String(a.updatedAt || '')))
    .slice(0, 25);

  host.replaceChildren(
    el('div', { class: 'eyebrow', text: 'ZULETZT BEARBEITET' }),
    el('div', { class: 'sidebar-art-list' },
      ...sorted.map(a => {
        const st = getStatusMeta(a.status);
        const title = cleanFieldValue(a.fields?.title) || 'Unbenannter Artikel';
        return el('button', {
          type: 'button',
          class: `sidebar-art-item ${Store.route === 'editor' && Store.activeArticleId === a.id ? 'active' : ''}`,
          'data-id': a.id,
          onclick: () => guardNavigation(() => {
            Store.activeArticleId = a.id;
            Store.route = 'editor';
            notifyRender();
          })
        },
        el('span', { class: 'sidebar-art-title', text: title }),
        el('span', { class: 'sidebar-art-meta' },
          el('span', { text: st.label }),
          el('span', { text: `${(a.photos || []).length} Foto(s)` })
        ));
      })
    )
  );
}

function renderSaveStatus() {
  const pill = document.getElementById('ld2-save-status');
  if (!pill) return;
  if (Store.activeUploads > 0) {
    pill.className = 'status-pill warn';
    pill.textContent = `Upload läuft (${Store.activeUploads})…`;
  } else if (Store.saveError) {
    pill.className = 'status-pill error';
    pill.textContent = Store.saveError;
  } else if (Store.saving) {
    pill.className = 'status-pill warn';
    pill.textContent = 'Speichert auf Server…';
  } else if (Store.dirty) {
    pill.className = 'status-pill warn';
    pill.textContent = 'Ungesicherte Änderungen…';
  } else {
    pill.className = 'status-pill ok';
    pill.textContent = `Gespeichert · Rev. ${Store.serverRevision}`;
  }

  // Toggle central export barrier disabled state across visible export controls
  const busy = Store.activeUploads > 0 || Store.saving || Store.conflictActive;
  for (const btn of document.querySelectorAll('[data-export-barrier="1"]')) {
    btn.disabled = busy;
  }
}

function renderThemeBtn() {
  const btn = document.getElementById('ld2-theme-btn');
  if (!btn) return;
  const t = Store.state?.settings?.theme || 'system';
  const labels = { system: 'Design: System', light: 'Design: Hell', dark: 'Design: Dunkel' };
  btn.textContent = labels[t] || 'Design: System';
}

function renderMain() {
  const app = document.getElementById('ld2-app');
  if (!app || !Store.state) return;
  renderNav();
  renderSidebarArticles();
  renderThemeBtn();
  app.replaceChildren();

  if (Store.route === 'dashboard') renderDashboard(app);
  else if (Store.route === 'editor') renderEditor(app);
  else if (Store.route === 'templates') renderTemplates(app);
  else if (Store.route === 'workspace') renderWorkspace(app);
  renderSaveStatus();
}

function openConflictDialog(payload) {
  Store.conflictActive = true;
  openDialog(
    el('div', {},
      el('div', { class: 'eyebrow', text: 'HTTP 409 · VERSIONSKONFLIKT' }),
      el('h2', { text: 'Ein anderes Gerät oder Fenster hat bereits gespeichert.' }),
      el('p', { class: 'muted', text: `Deine Basis-Revision war ${payload.expectedRevision}, auf dem Server liegt bereits Revision ${payload.serverRevision}. Wähle bewusst, wie fortgefahren wird:` }),
      el('div', { class: 'actions-row', style: 'margin-top:16px' },
        el('button', {
          type: 'button',
          class: 'primary',
          id: 'conflict-load-server',
          text: `Serverstand (Rev. ${payload.serverRevision}) übernehmen`,
          onclick: async () => {
            Store.state = payload.serverState;
            Store.serverRevision = Number(payload.serverRevision);
            Store.dirty = false;
            Store.conflictActive = false;
            Store.saveError = '';
            await clearTabRecoveryEntry();
            closeDialog();
            notifyStatus();
            notifyRender();
            showToast('Serverstand geladen.');
          }
        }),
        el('button', {
          type: 'button',
          class: 'danger',
          id: 'conflict-force-local',
          text: 'Meinen Stand erzwingen (Server überschreiben)',
          onclick: async () => {
            closeDialog();
            const res = await flushSave('conflict-override', { force: true, confirmedRevision: Number(payload.serverRevision) });
            if (res.ok) showToast(`Eigener Stand als Rev. ${res.revision} gespeichert.`);
          }
        }),
        el('button', {
          type: 'button',
          text: 'Notfall-JSON sichern',
          onclick: () => {
            downloadBytes(JSON.stringify({ format: 'listing-desk-v2', version: 2, state: Store.state }, null, 2), `listing-desk-notfall-${new Date().toISOString().slice(0, 10)}.json`, 'application/json');
          }
        })
      )
    )
  );
}

function openSessionExpiredDialog() {
  const userInp = el('input', { type: 'text', value: globalThis.__LD2_BOOT__?.username || '', required: 'true', autocomplete: 'username' });
  const passInp = el('input', { type: 'password', required: 'true', autocomplete: 'current-password', placeholder: 'Passwort eingeben' });
  const errBox = el('div', { class: 'tiny', style: 'color:var(--danger)' });

  openDialog(
    el('form', {
      style: 'display:grid;gap:12px',
      onsubmit: async e => {
        e.preventDefault();
        errBox.textContent = '';
        try {
          await apiLogin(userInp.value.trim(), passInp.value);
          const rk = await apiGetRecoveryKey();
          if (rk?.recoveryKey) await updateServerRecoveryKey(rk.recoveryKey, rk.recoveryKeyVersion);
          closeDialog();
          const saved = await flushSave('relogin-sync');
          if (saved.ok && !Store.dirty) {
            showToast('Erneut angemeldet und Änderungen gespeichert.');
          } else {
            showToast('Erneut angemeldet. Änderungen sind noch ungesichert.', { error: true });
          }
        } catch (err) {
          errBox.textContent = err.message;
        }
      }
    },
    el('div', { class: 'eyebrow', text: 'SITZUNG ABGELAUFEN' }),
    el('h2', { text: 'Bitte kurz neu anmelden (Eingaben bleiben erhalten)' }),
    el('label', { class: 'field' }, 'Benutzername', userInp),
    el('label', { class: 'field' }, 'Passwort', passInp),
    errBox,
    el('div', { class: 'actions-row', style: 'justify-content:flex-end' },
      el('button', { type: 'button', text: 'Notfall-JSON sichern', onclick: () => downloadBytes(JSON.stringify({ format: 'listing-desk-v2', version: 2, state: Store.state }, null, 2), 'listing-desk-notfall.json', 'application/json') }),
      el('button', { type: 'submit', class: 'primary', text: 'Anmelden & Speichern →' })
    ))
  );
}

async function logoutAndReload() {
  try {
    await apiLogout();
    window.location.reload();
  } catch (err) {
    showToast(`Abmeldung fehlgeschlagen: ${err.message}`, { error: true });
  }
}

async function handleProtectedLogout() {
  if (Store.activeUploads > 0) {
    showToast('Bitte warten, bis laufende Medien-Uploads abgeschlossen sind.', { error: true });
    return;
  }
  if (!Store.dirty && !Store.saving && !Store.offlineUnsynced && !Store.conflictActive) {
    await logoutAndReload();
    return;
  }

  const passInp = el('input', { type: 'password', placeholder: 'Passphrase (mind. 12 Zeichen) für lokale Sicherung', style: 'margin-top:8px' });
  openDialog(
    el('div', {},
      el('div', { class: 'eyebrow', text: 'UNGESICHERTE ÄNDERUNGEN' }),
      el('h2', { text: 'Wie möchtest du dich abmelden?' }),
      el('p', { class: 'muted', text: 'Es liegen noch ungesicherte lokale Änderungen vor. Wähle eine sichere Option:' }),
      passInp,
      el('div', { style: 'display:grid;gap:8px;margin-top:14px' },
        el('button', {
          type: 'button',
          class: 'primary',
          text: 'Synchronisation versuchen & abmelden',
          onclick: async () => {
            const res = await flushSave('logout-sync');
            if (res.ok && !Store.dirty && !Store.saving) {
              await logoutAndReload();
            } else {
              showToast('Server weiterhin nicht erreichbar oder Konflikt offen.', { error: true });
            }
          }
        }),
        el('button', {
          type: 'button',
          class: 'soft',
          text: 'Mit Passphrase lokal verschlüsselt sichern & abmelden',
          onclick: async () => {
            if (passInp.value.length < 12) {
              showToast('Mindestens 12 Zeichen Passphrase eingeben.', { error: true });
              return;
            }
            try {
              await persistPassphraseProtectedSnapshot(Store.state, Store.serverRevision, passInp.value);
              await logoutAndReload();
            } catch (err) {
              showToast(err.message, { error: true });
            }
          }
        }),
        el('button', {
          type: 'button',
          text: 'Notfallstand als JSON herunterladen',
          onclick: () => downloadBytes(JSON.stringify({ format: 'listing-desk-v2', version: 2, state: Store.state }, null, 2), 'listing-desk-notfall.json', 'application/json')
        }),
        el('button', {
          type: 'button',
          class: 'danger',
          text: 'Änderungen verwerfen & abmelden',
          onclick: async () => {
            Store.dirty = false;
            Store.offlineUnsynced = false;
            Store.conflictActive = false;
            await clearTabRecoveryEntry();
            await logoutAndReload();
          }
        }),
        el('button', { type: 'button', text: 'Abbrechen', onclick: closeDialog })
      )
    )
  );
}

function openCommandPalette() {
  const dlg = document.getElementById('ld2-palette');
  if (!dlg) return;
  const inp = el('input', { type: 'search', placeholder: 'Schnellzugriff: Artikel, Status oder Bereich suchen…' });
  const list = el('div', { class: 'palette-results' });

  const renderHits = () => {
    const q = inp.value.trim().toLowerCase();
    list.replaceChildren();
    for (const nav of NAV_ITEMS) {
      if (!q || nav.label.toLowerCase().includes(q)) {
        list.append(
          el('button', {
            type: 'button',
            class: 'palette-item',
            onclick: () => guardNavigation(() => { Store.route = nav.id; dlg.close(); notifyRender(); })
          }, el('span', { text: nav.label }), el('span', { class: 'tiny', text: 'Bereich' }))
        );
      }
    }
    for (const a of (Store.state?.articles || [])) {
      const t = cleanFieldValue(a.fields?.title) || 'Unbenannter Artikel';
      if (!q || `${t} ${a.fields?.brand || ''} ${a.status}`.toLowerCase().includes(q)) {
        list.append(
          el('button', {
            type: 'button',
            class: 'palette-item',
            onclick: () => guardNavigation(() => {
              Store.activeArticleId = a.id;
              Store.route = 'editor';
              dlg.close();
              notifyRender();
            })
          }, el('span', { text: t }), el('span', { class: 'tiny', text: getStatusMeta(a.status).label }))
        );
      }
    }
  };
  inp.addEventListener('input', renderHits);
  renderHits();

  dlg.replaceChildren(
    el('div', { class: 'actions-row', style: 'justify-content:space-between;margin-bottom:8px' },
      el('strong', { text: 'Schnellsuche (⌘K)' }),
      el('button', { type: 'button', class: 'xs', text: 'Esc', onclick: () => dlg.close() })
    ),
    inp,
    list
  );
  dlg.showModal();
  inp.focus();
}

function checkRecoveryCandidatesPrompt() {
  const candidates = (Store.recoveryCandidates || [])
    .filter(candidate => candidate.keyMode !== 'obsolete')
    .sort((a, b) => String(b.updatedAt).localeCompare(String(a.updatedAt)));
  const latest = candidates[0];
  if (!latest) return;

  const passphrase = latest.keyMode === 'passphrase';
  if (!passphrase && latest.payload?.baseRevision === Store.serverRevision
      && JSON.stringify(latest.payload.state) === JSON.stringify(Store.state)) {
    clearTabRecoveryEntry(latest.entryKey);
    return;
  }
  const input = el('input', { type: 'password', placeholder: 'Passphrase eingeben…' });
  const readSnapshot = () => passphrase ? unlockPassphraseCandidate(latest, input.value) : latest.payload;

  openDialog(
    el('div', {},
      el('h2', { text: passphrase ? 'Verschlüsselten Entwurf entsperren' : 'Nicht synchronisierter lokaler Entwurf gefunden' }),
      el('p', { class: 'muted', text: `Gesichert am ${formatDateDe(latest.updatedAt)}. Ältere Stände können als Notfall-JSON gesichert und separat importiert werden.` }),
      passphrase ? input : null,
      el('div', { class: 'actions-row', style: 'margin-top:12px' },
        el('button', {
          type: 'button',
          class: 'primary',
          text: 'Entwurf übernehmen & speichern',
          onclick: async e => {
            const button = e.currentTarget;
            button.disabled = true;
            try {
              await applyLocalRecovery(await readSnapshot());
              await clearTabRecoveryEntry(latest.entryKey);
              closeDialog();
              notifyRender();
              showToast('Lokaler Entwurf auf dem Server gespeichert.');
            } catch (err) {
              showToast(err.message, { error: true });
            } finally {
              button.disabled = false;
            }
          }
        }),
        el('button', {
          type: 'button',
          text: 'Notfall-JSON herunterladen',
          onclick: async () => {
            try {
              const payload = await readSnapshot();
              downloadBytes(JSON.stringify({ format: 'listing-desk-v2', version: 2, state: payload.state }, null, 2),
                'listing-desk-notfall.json', 'application/json');
            } catch (err) {
              showToast(err.message, { error: true });
            }
          }
        }),
        el('button', {
          type: 'button',
          text: 'Verwerfen (Serverstand behalten)',
          onclick: async () => {
            await clearTabRecoveryEntry(latest.entryKey);
            closeDialog();
          }
        })
      )
    )
  );
}

async function init() {
  const bootRaw = document.getElementById('ld2-boot')?.textContent || '{}';
  globalThis.__LD2_BOOT__ = JSON.parse(bootRaw);

  setSyncHandlers({
    onConflict: openConflictDialog,
    onSessionExpired: openSessionExpiredDialog
  });

  subscribe(renderMain);
  subscribeStatus(renderSaveStatus);

  document.getElementById('ld2-quick-new-btn')?.addEventListener('click', () => guardNavigation(() => {
    const art = createArticleRecord();
    Store.state.articles.unshift(art);
    Store.activeArticleId = art.id;
    Store.route = 'editor';
    Store.ui.editorTab = 'form';
    addHistoryEntry('article_create', art.id, 'Neuer Artikel über Topbar');
    markDirty('article-create');
    notifyRender();
  }));

  document.getElementById('ld2-cmd-btn')?.addEventListener('click', openCommandPalette);
  document.getElementById('ld2-theme-btn')?.addEventListener('click', () => {
    const order = ['system', 'light', 'dark'];
    const cur = Store.state?.settings?.theme || 'system';
    const next = order[(order.indexOf(cur) + 1) % order.length];
    Store.state.settings.theme = next;
    applyTheme(next);
    renderThemeBtn();
    markDirty('theme');
  });

  const globalFile = document.getElementById('ld2-global-file');
  document.getElementById('ld2-import-btn')?.addEventListener('click', () => globalFile?.click());
  globalFile?.addEventListener('change', async e => {
    const f = e.target.files?.[0];
    globalFile.value = '';
    if (f) await handleBackupFileSelection(f);
  });

  document.getElementById('ld2-logout-btn')?.addEventListener('click', handleProtectedLogout);

  window.addEventListener('keydown', e => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      openCommandPalette();
    }
  });

  window.addEventListener('beforeunload', e => {
    if (Store.dirty || Store.saving || Store.activeUploads > 0) {
      e.preventDefault();
      e.returnValue = '';
    }
  });

  try {
    await bootStore(globalThis.__LD2_BOOT__);
    Store.route = Store.state.settings?.defaultView || 'dashboard';
    renderMain();
    renderSaveStatus();
    checkRecoveryCandidatesPrompt();
  } catch (err) {
    const app = document.getElementById('ld2-app');
    if (app) {
      app.replaceChildren(
        el('div', { class: 'notice danger', text: `Start fehlgeschlagen: ${err.message}` }),
        err.payload?.error === 'STATE_CORRUPTED'
          ? el('label', { class: 'field' }, 'Privates Datenverzeichnis separat sichern. Anschließend vollständiges Backup auswählen.',
            el('input', {
              type: 'file',
              accept: '.listingpack,.enc,.zip',
              onchange: async e => {
                const input = e.currentTarget;
                await handleBackupFileSelection(input.files?.[0], { recoveryOnly: true });
                input.value = '';
              }
            }))
          : null
      );
    }
  }
}

init();
