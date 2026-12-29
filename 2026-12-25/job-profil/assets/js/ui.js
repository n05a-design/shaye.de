// V8 Accessible UI Primitives: Modals (0 native confirm/alert), Toasts with Undo,
// Cmd+K Command Palette, Reference Picker, HTTP 409 Conflict Modal, and HTTP 401 Re-Login Modal.

import { apiGetRecoveryKey, apiLogin } from './api.js';
import { esc, stamp } from './exporters.js';
import {
  allQuestions,
  applyServerStateDirectly,
  flushSave,
  navigate,
  popUndo,
  Store,
  syncUpdatedRecoveryKey
} from './state.js';

let toastCounter = 0;

export function showToast(message, { type = 'info', undo = false, duration = 3600 } = {}) {
  const stack = document.getElementById('toast-stack');
  if (!stack) return;
  const el = document.createElement('div');
  el.className = `toast-item ${type === 'warn' ? 'warn' : ''}`;
  el.id = `toast-${++toastCounter}`;
  el.setAttribute('role', 'status');
  el.innerHTML = `<span>${esc(message)}</span>`;

  if (undo && Store.undoStack.length) {
    const btn = document.createElement('button');
    btn.className = 'sm';
    btn.style.background = 'rgba(255,255,255,0.16)';
    btn.style.color = '#fff';
    btn.style.borderColor = 'rgba(255,255,255,0.28)';
    btn.textContent = 'Rückgängig';
    btn.onclick = () => {
      popUndo();
      el.remove();
    };
    el.appendChild(btn);
  }

  stack.appendChild(el);
  let timer = setTimeout(() => el.remove(), duration);
  el.addEventListener('mouseenter', () => clearTimeout(timer));
  el.addEventListener('mouseleave', () => { timer = setTimeout(() => el.remove(), 1800); });
}

export function showModal({ eyebrow = '', title = '', bodyHtml = '', wide = false, actions = [] }) {
  const dialog = document.getElementById('studio-dialog');
  if (!dialog) return null;
  dialog.className = `v8-dialog ${wide ? 'wide' : ''}`;
  dialog.innerHTML = `
    ${eyebrow ? `<div class="eyebrow">${esc(eyebrow)}</div>` : ''}
    ${title ? `<h2 style="margin-top:4px">${esc(title)}</h2>` : ''}
    <div id="dialog-body">${bodyHtml}</div>
    ${actions.length ? `<div class="actions-row" id="dialog-actions" style="justify-content:flex-end;margin-top:18px"></div>` : ''}
  `;
  const actionsWrap = dialog.querySelector('#dialog-actions');
  if (actionsWrap) {
    actions.forEach(act => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = act.variant || '';
      btn.textContent = act.label;
      if (act.id) btn.id = act.id;
      btn.onclick = () => act.onClick?.(dialog);
      actionsWrap.appendChild(btn);
    });
  }
  if (!dialog.open) dialog.showModal();
  return dialog;
}

export function closeModal() {
  const dialog = document.getElementById('studio-dialog');
  if (dialog?.open) {
    dialog.close();
    dialog.innerHTML = '';
  }
}

export function confirmDialog({ title, message, confirmLabel = 'Bestätigen', danger = false }) {
  return new Promise(resolve => {
    const dialog = showModal({
      eyebrow: 'BESTÄTIGUNG',
      title,
      bodyHtml: `<p>${esc(message)}</p>`,
      actions: [
        { label: 'Abbrechen', onClick: d => { d.close(); resolve(false); } },
        { label: confirmLabel, variant: danger ? 'danger' : 'primary', onClick: d => { d.close(); resolve(true); } }
      ]
    });
    dialog?.addEventListener('cancel', () => resolve(false), { once: true });
  });
}

export function passwordDialog({ mode = 'encrypt', onSubmit }) {
  const dialog = showModal({
    eyebrow: 'AES-256-GCM VERSCHLÜSSELUNG',
    title: mode === 'encrypt' ? 'Verschlüsselte Projektdatei erstellen' : 'Verschlüsseltes Backup entschlüsseln',
    bodyHtml: `
      <form id="v8PassForm">
        <p class="muted">${mode === 'encrypt'
          ? 'Das Passwort verlässt deinen Browser nicht und wird nicht auf dem Server gespeichert (mind. 12 Zeichen).'
          : 'Gib die Passphrase für dieses verschlüsselte Backup ein.'}</p>
        <label class="field">Passphrase
          <input type="password" id="v8Pass1" autocomplete="${mode === 'encrypt' ? 'new-password' : 'current-password'}" required ${mode === 'encrypt' ? 'minlength="12"' : ''}>
        </label>
        ${mode === 'encrypt' ? `<label class="field" style="margin-top:10px">Passphrase wiederholen
          <input type="password" id="v8Pass2" autocomplete="new-password" required minlength="12">
        </label>` : ''}
        <p id="v8PassError" class="tiny" style="color:var(--danger);margin-top:8px" role="alert"></p>
        <div class="actions-row" style="justify-content:flex-end;margin-top:16px">
          <button type="button" id="v8PassCancel">Abbrechen</button>
          <button type="submit" class="primary" id="v8PassSubmit">${mode === 'encrypt' ? 'Verschlüsseln & laden' : 'Entschlüsseln'}</button>
        </div>
      </form>
    `
  });
  dialog.querySelector('#v8PassCancel').onclick = () => closeModal();
  dialog.querySelector('#v8Pass1').focus();
  dialog.querySelector('#v8PassForm').onsubmit = async e => {
    e.preventDefault();
    const p1 = dialog.querySelector('#v8Pass1').value;
    const p2 = dialog.querySelector('#v8Pass2')?.value;
    const errEl = dialog.querySelector('#v8PassError');
    if (mode === 'encrypt' && p1 !== p2) {
      errEl.textContent = 'Die beiden Passphrasen stimmen nicht überein.';
      return;
    }
    try {
      errEl.textContent = 'Verarbeite… (PBKDF2 600.000 Iterationen)';
      await onSubmit(p1);
      closeModal();
    } catch (err) {
      errEl.textContent = err.message || 'Fehler bei der Verarbeitung.';
    }
  };
}

// HTTP 409 Conflict Resolution Modal (prevents silent overwrites between tabs/devices)
export function openConflictModal(conflictPayload, downloadFn) {
  const diff = conflictPayload?.diff || { changed: [], added: [], removed: [] };
  showModal({
    eyebrow: 'VERSIONSKONFLIKT (HTTP 409)',
    title: 'Auf dem Server liegt ein neuerer Arbeitsstand',
    wide: true,
    bodyHtml: `
      <div class="notice warn">
        Ein anderer Tab oder ein anderes Gerät hat den Serverstand inzwischen auf <b>Revision ${esc(conflictPayload.serverRevision)}</b> aktualisiert
        (${esc(conflictPayload.serverUpdated || '')}). Dein aktueller Entwurf basiert noch auf Revision ${esc(Store.serverRevision)}.
      </div>
      <p class="muted">Abweichende Antwort-IDs: ${(diff.changed || []).length} geändert · ${(diff.added || []).length} in diesem Entwurf · ${(diff.removed || []).length} neu auf Server</p>
      <p class="tiny">Wähle bewusst, wie fortgefahren werden soll. Nichts wird stillschweigend überschrieben.</p>
    `,
    actions: [
      {
        label: 'Meinen Entwurf lokal als .json sichern ↓',
        id: 'conflictSaveDraftBtn',
        onClick: () => downloadFn(`Entwurf_VorKonflikt_${stamp()}.json`, JSON.stringify(Store.state, null, 2), 'application/json')
      },
      {
        label: 'Neueren Serverstand laden (Entwurf verwerfen)',
        id: 'conflictTakeServerBtn',
        onClick: () => {
          applyServerStateDirectly(conflictPayload.serverState, conflictPayload.serverRevision, conflictPayload.serverUpdated);
          closeModal();
          showToast(`Server-Revision ${conflictPayload.serverRevision} geladen`);
        }
      },
      {
        label: 'Meinen Entwurf auf Server übernehmen (Sicherungspunkt vorher anlegen)',
        variant: 'primary',
        id: 'conflictForceMineBtn',
        onClick: async () => {
          closeModal();
          Store.serverRevision = Number(conflictPayload.serverRevision);
          const saved = await flushSave('conflict-override', { force: true });
          if (saved && !Store.saveError) showToast('Entwurf übernommen · Sicherungspunkt wurde angelegt');
        }
      }
    ]
  });
}

// HTTP 401 Inline Re-Login Modal (preserves unsaved edits in memory!)
export function openReloginModal() {
  const dialog = showModal({
    eyebrow: 'SITZUNG ABGELAUFEN',
    title: 'Bitte erneut anmelden',
    bodyHtml: `
      <p class="muted">Deine Sitzung ist abgelaufen. Deine noch ungesicherten Eingaben bleiben im Browser erhalten und werden nach dem Login sofort synchronisiert.</p>
      <form id="reloginForm">
        <label class="field">Benutzername
          <input type="text" id="reloginUser" value="${esc(globalThis.__STUDIO_BOOT__?.username || '')}" required autocomplete="username">
        </label>
        <label class="field" style="margin-top:10px">Passwort
          <input type="password" id="reloginPass" required autocomplete="current-password">
        </label>
        <p id="reloginErr" class="tiny" style="color:var(--danger);margin-top:8px"></p>
        <div class="actions-row" style="justify-content:flex-end;margin-top:14px">
          <button type="submit" class="primary" id="reloginSubmit">Anmelden & synchronisieren</button>
        </div>
      </form>
    `
  });
  dialog.querySelector('#reloginPass')?.focus();
  dialog.querySelector('#reloginForm')?.addEventListener('submit', async e => {
    e.preventDefault();
    const errEl = dialog.querySelector('#reloginErr');
    try {
      await apiLogin(dialog.querySelector('#reloginUser').value.trim(), dialog.querySelector('#reloginPass').value);
      const rk = await apiGetRecoveryKey().catch(() => null);
      if (rk?.recoveryKey) await syncUpdatedRecoveryKey(rk.recoveryKey, rk.recoveryKeyVersion);
      closeModal();
      await flushSave('relogin-sync');
      showToast('Wieder angemeldet & synchronisiert');
    } catch (err) {
      errEl.textContent = err.message;
    }
  });
}

export function openReferencePicker({ currentValue = '', onApply }) {
  const s = Store.state;
  const selected = new Set(String(currentValue || '').split(',').map(x => x.trim()).filter(Boolean));

  const items = [
    ...(s.v7.mediaAssets || []).map(a => ({ id: a.id, kind: 'Arbeitsprobe', label: `${a.title} (${a.collection})` })),
    ...(s.records['Berufliche Projekte'] || []).map(r => ({ id: r.id, kind: 'Projekt', label: r.data?.Projektname || r.id })),
    ...(s.records['Unabhängige Projekte'] || []).map(r => ({ id: r.id, kind: 'Produkt/Projekt', label: r.data?.Projektname || r.id })),
    ...(s.records['Quellenregister'] || []).map(r => ({ id: r.id, kind: 'Quelle', label: r.data?.['Quelle / Titel'] || r.id })),
    ...(s.records['Timeline'] || []).map(r => ({ id: r.id, kind: 'Station', label: r.data?.['Station / Abschluss'] || r.id })),
    ...(s.v5.claims || []).map(c => ({ id: c.id, kind: 'Profil-Aussage', label: c.text.slice(0, 70) })),
    ...allQuestions().slice(0, 80).map(q => ({ id: q.id, kind: 'Frage', label: q.title }))
  ];

  const dialog = showModal({
    eyebrow: 'REFERENZ-PICKER',
    title: 'Nachweise, Projekte & Arbeitsproben verknüpfen',
    bodyHtml: `
      <label class="field">Suchen (Name, Typ oder ID)
        <input type="search" id="refPickerSearch" placeholder="z. B. Logo, Glide, Ebner, PRJ…">
      </label>
      <div id="refPickerList" style="max-height:320px;overflow-y:auto;margin-top:10px"></div>
    `,
    actions: [
      { label: 'Abbrechen', onClick: () => closeModal() },
      { label: 'Auswahl übernehmen', variant: 'primary', onClick: () => { onApply([...selected].join(', ')); closeModal(); } }
    ]
  });

  const renderList = (query = '') => {
    const q = query.trim().toLowerCase();
    const list = items.filter(it => !q || `${it.id} ${it.kind} ${it.label}`.toLowerCase().includes(q)).slice(0, 60);
    const wrap = dialog.querySelector('#refPickerList');
    wrap.innerHTML = list.map(it => `
      <label class="lineitem" style="cursor:pointer">
        <div>
          <span class="qid">${esc(it.id)}</span>
          <span class="chip neutral">${esc(it.kind)}</span>
          <div style="font-size:13.5px;margin-top:2px">${esc(it.label)}</div>
        </div>
        <input type="checkbox" data-ref-id="${esc(it.id)}" ${selected.has(it.id) ? 'checked' : ''} style="width:18px;height:18px">
      </label>
    `).join('') || '<div class="empty-state">Keine passenden Einträge gefunden.</div>';
  };

  renderList('');
  dialog.querySelector('#refPickerSearch').addEventListener('input', e => renderList(e.target.value));
  dialog.querySelector('#refPickerList').addEventListener('change', e => {
    const id = e.target.dataset.refId;
    if (!id) return;
    if (e.target.checked) selected.add(id);
    else selected.delete(id);
  });
}

export function openCommandPalette() {
  const dialog = document.getElementById('palette-dialog');
  if (!dialog) return;

  const s = Store.state;
  const entries = [
    { kind: 'Navigation', label: 'Dashboard · Dein Studio', run: () => navigate('dashboard') },
    { kind: 'Navigation', label: '01 Discover · Fokus-Mission', run: () => navigate('discover', 'mission') },
    { kind: 'Navigation', label: '01 Discover · Werte & Motivation', run: () => navigate('discover', 'values') },
    { kind: 'Navigation', label: '01 Discover · Kompetenzbaum', run: () => navigate('discover', 'skills') },
    { kind: 'Navigation', label: '01 Discover · Fragen-Archiv (463)', run: () => navigate('discover', 'archive') },
    { kind: 'Navigation', label: '02 Collect · Visuelle Asset-Bibliothek', run: () => navigate('collect', 'assets') },
    { kind: 'Navigation', label: '02 Collect · Projekte (5-Schritt-Wizard)', run: () => navigate('collect', 'projects') },
    { kind: 'Navigation', label: '02 Collect · Timeline & Stationen', run: () => navigate('collect', 'timeline') },
    { kind: 'Navigation', label: '03 Create · Visueller Profil-Pass', run: () => navigate('create', 'pass') },
    { kind: 'Navigation', label: '03 Create · Lebenslauf-Generator', run: () => navigate('create', 'cv') },
    { kind: 'Navigation', label: '03 Create · Portfolio-Sammlungen', run: () => navigate('create', 'portfolio') },
    { kind: 'Navigation', label: '03 Create · Case Studies', run: () => navigate('create', 'cases') },
    { kind: 'Navigation', label: '03 Create · KI-Werkstatt & Freigaben', run: () => navigate('create', 'workshop') },
    { kind: 'Navigation', label: '04 Explore · Stellenabgleich & Akten', run: () => navigate('explore', 'jobs') },
    { kind: 'Navigation', label: '04 Explore · Wissensdatenbank', run: () => navigate('explore', 'knowledge') },
    { kind: 'Navigation', label: '05 Workspace · Speichern & Backups (.career)', run: () => navigate('workspace', 'backups') },
    { kind: 'Navigation', label: '05 Workspace · Konto, Passwort & Hosting-Check', run: () => navigate('workspace', 'settings') },
    ...(s.v7.mediaAssets || []).map(a => ({
      kind: 'Arbeitsprobe',
      label: `${a.title} (${a.collection})`,
      run: () => { Store.ui.selectedAssetId = a.id; navigate('collect', 'assets'); }
    })),
    ...[...(s.records['Berufliche Projekte'] || []), ...(s.records['Unabhängige Projekte'] || [])].map(r => ({
      kind: 'Projekt',
      label: `${r.id} · ${r.data?.Projektname || 'Unbenannt'}`,
      run: () => { Store.ui.selectedProjectId = r.id; navigate('collect', 'projects'); }
    })),
    ...(s.v5.jobs || []).map(j => ({
      kind: 'Stelle',
      label: `${j.id} · ${j.title || 'Unbenannt'}`,
      run: () => { Store.ui.selectedJobId = j.id; navigate('explore', 'jobs'); }
    })),
    ...allQuestions().map(q => ({
      kind: `Frage ${q.id}`,
      label: q.title,
      run: () => {
        Store.ui.archiveTier = 'Expert';
        Store.ui.archiveQuery = q.id;
        Store.ui.archivePage = 1;
        navigate('discover', 'archive');
      }
    }))
  ];

  dialog.innerHTML = `
    <input type="search" id="paletteInput" placeholder="Schnellsuche: Bereich, Frage, Projekt, Arbeitsprobe, Stelle…" style="width:100%;padding:10px 12px;border:1px solid var(--line-strong);border-radius:8px;font-size:15px">
    <div class="palette-results" id="paletteResults"></div>
  `;
  if (!dialog.open) dialog.showModal();
  const input = dialog.querySelector('#paletteInput');
  const resultsEl = dialog.querySelector('#paletteResults');
  input.focus();

  const renderHits = (q = '') => {
    const terms = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const hits = entries.filter(e => terms.every(t => `${e.kind} ${e.label}`.toLowerCase().includes(t))).slice(0, 20);
    resultsEl.innerHTML = hits.map((h, i) => `
      <button class="palette-item" data-pal-idx="${i}">
        <span>${esc(h.label)}</span>
        <span class="chip neutral">${esc(h.kind)}</span>
      </button>
    `).join('') || '<div class="tiny" style="padding:12px">Keine Treffer.</div>';

    resultsEl.querySelectorAll('[data-pal-idx]').forEach(btn => {
      btn.onclick = () => {
        const hit = hits[Number(btn.dataset.palIdx)];
        dialog.close();
        hit?.run();
      };
    });
  };

  renderHits('');
  input.addEventListener('input', e => renderHits(e.target.value));
}
