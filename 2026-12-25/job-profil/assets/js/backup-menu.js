// Contextual Save, Checkpoint, Partial Export, Sync-Status, Recovery-Prompt & Protected-Logout UI (V8.0.5)
// Designed conservatively within existing Studio styling tokens; adds zero top-level nav items.

import { apiGetCompat, apiLogout } from './api.js';
import { esc, stamp, triggerFileDownload } from './exporters.js';
import { formatBytes } from './media.js';
import { cloneJson } from './migration.js';
import { createNamedMilestone, exportPartialScope } from './partial-export.js';
import {
  applyCompactDeltaToState,
  clearAllAccountRecoveryEntries,
  loadRecoveryCandidates,
  protectTabEntryWithPassphrase,
  removeRecoveryEntry,
  unlockPassphraseRecoveryEntry
} from './recovery.js';
import {
  discardUnsyncedBuffer,
  flushSave,
  getSyncState,
  navigate,
  openCheckpointManager,
  resumeLastTask,
  Store
} from './state.js';
import { closeModal, passwordDialog, showModal, showToast } from './ui.js';

export function renderContextualBackupBar(targetEl, spec) {
  if (!targetEl) return;
  const scopeType = spec.scopeType || 'sequence';
  const scopeId = spec.scopeId || '';
  const label = spec.label || 'Bereich';

  targetEl.innerHTML = `
    <div class="actions-row" style="justify-content:space-between;align-items:center;margin:0;padding:8px 12px;background:var(--surface-alt);border:1px solid var(--line);border-radius:10px;gap:8px;flex-wrap:wrap">
      <span class="tiny"><b>Datensicherung · ${esc(label)}</b></span>
      <div class="actions-row" style="margin:0;gap:6px;flex-wrap:wrap">
        <button type="button" class="sm" data-ctx-save>Jetzt speichern</button>
        <button type="button" class="sm" data-ctx-milestone>Meilenstein erstellen</button>
        <button type="button" class="sm" data-ctx-exp-career>${spec.includeMedia ? 'Teilarchiv inkl. Medien ↓' : 'Bereich exportieren (.career) ↓'}</button>
        <button type="button" class="sm" data-ctx-exp-enc>Verschlüsselt ↓</button>
        <button type="button" class="sm" data-ctx-history>Verlauf &amp; Wiederherstellen</button>
      </div>
    </div>
  `;

  targetEl.querySelector('[data-ctx-save]')?.addEventListener('click', async () => {
    const res = await flushSave('context-save');
    if (res) showToast(`Auf Server gespeichert (Rev. ${Store.serverRevision})`);
    else if (Store.offlineUnsynced) showToast('Server nicht erreichbar – Änderung im lokalen Recovery-Journal geschützt', { type: 'warn' });
  });

  targetEl.querySelector('[data-ctx-milestone]')?.addEventListener('click', () => {
    openCreateMilestoneDialog({ scopeType, scopeId, label });
  });

  targetEl.querySelector('[data-ctx-exp-career]')?.addEventListener('click', async () => {
    try {
      const r = await exportPartialScope({ scopeType, scopeId, label, includeMedia: Boolean(spec.includeMedia) }, { format: 'career' });
      showToast(r.offlineFallback ? 'Offline-Notfall-Teilexport erstellt (Metadaten & ungesicherte Eingaben markiert)' : `Teilarchiv „${label}“ heruntergeladen`);
    } catch (err) {
      showToast(err.message || 'Teilexport fehlgeschlagen', { type: 'warn' });
    }
  });

  targetEl.querySelector('[data-ctx-exp-enc]')?.addEventListener('click', () => {
    passwordDialog({
      mode: 'encrypt',
      onSubmit: async pass => {
        const r = await exportPartialScope({ scopeType, scopeId, label, includeMedia: Boolean(spec.includeMedia) }, { format: 'enc', passphrase: pass });
        showToast(r.offlineFallback ? 'Verschlüsselter Offline-Notfallstand geladen' : 'Verschlüsseltes Teilarchiv geladen');
      }
    });
  });

  targetEl.querySelector('[data-ctx-history]')?.addEventListener('click', () => {
    navigate('workspace', 'backups');
  });
}

export function openCreateMilestoneDialog(spec = {}) {
  const dlg = showModal({
    eyebrow: 'MEILENSTEIN ERSTELLEN',
    title: 'Benannten Zwischenstand sichern',
    bodyHtml: `
      <form id="mlsForm">
        <p class="muted">Manuelle Meilensteine werden nicht automatisch durch die Checkpoint-Bereinigung gelöscht.</p>
        <label class="field">Bezeichnung
          <input type="text" id="mlsTitleInp" value="${esc((spec.label || 'Meilenstein') + ' · ' + new Date().toLocaleDateString('de-DE'))}" required>
        </label>
        <div class="actions-row" style="justify-content:flex-end;margin-top:14px">
          <button type="button" id="mlsCancel">Abbrechen</button>
          <button type="submit" class="primary" id="mlsSubmit">Meilenstein speichern</button>
        </div>
      </form>
    `
  });
  dlg.querySelector('#mlsCancel').onclick = () => closeModal();
  dlg.querySelector('#mlsTitleInp').focus();
  dlg.querySelector('#mlsForm').onsubmit = async e => {
    e.preventDefault();
    const title = dlg.querySelector('#mlsTitleInp').value.trim();
    if (!title) return;
    await flushSave('pre-milestone');
    await createNamedMilestone(title, spec);
    closeModal();
    showToast(`Meilenstein „${title}“ gespeichert`);
  };
}

export function openSaveStatusModal() {
  const sync = getSyncState();
  const hasResume = Boolean(Store.state?.v7?.resumeState?.area || Store.state?.v6?.lastMissionKey);
  showModal({
    eyebrow: 'SPEICHER- & RECOVERY-STATUS',
    title: sync.label,
    bodyHtml: `
      <div class="notice ${sync.tone === 'danger' ? 'danger' : sync.tone === 'warn' ? 'warn' : ''}">
        <b>${esc(sync.detail)}</b>
      </div>
      <p class="tiny">
        Letzte serverseitig bestätigte Revision: <b>Rev. ${Store.serverRevision}</b>${Store.lastSyncedAt ? ' · ' + esc(new Date(Store.lastSyncedAt).toLocaleString('de-DE')) : ''}
        <br>Lokales Recovery-Journal (IndexedDB): ${esc(Store.journalStatusText || 'Bereit')}
      </p>
    `,
    actions: [
      { label: 'Schließen', onClick: () => closeModal() },
      ...(hasResume ? [{ label: 'Letzte Aufgabe fortsetzen', onClick: () => { closeModal(); resumeLastTask(); } }] : []),
      {
        label: 'Notfallstand (.json) laden ↓',
        onClick: () => {
          triggerEmergencyFullJson();
          closeModal();
        }
      },
      {
        label: 'Jetzt auf Server speichern',
        variant: 'primary',
        onClick: async () => {
          const r = await flushSave('manual-status');
          closeModal();
          showToast(r ? 'Auf Server gespeichert' : (Store.saveError || 'Speichern fehlgeschlagen'), r ? {} : { type: 'warn' });
        }
      }
    ]
  });
}

export function triggerEmergencyFullJson() {
  const payload = {
    exportType: 'emergency-unsynced-snapshot',
    exportedAt: new Date().toISOString(),
    containsUnsavedChanges: Boolean(Store.dirty || Store.offlineUnsynced || Store.saveError),
    offlineMetadataOnly: true,
    baseServerRevision: Store.serverRevision,
    ...Store.state
  };
  triggerFileDownload(`Studio_Notfallstand_${stamp()}.json`, JSON.stringify(payload, null, 2), 'application/json');
  showToast('Lokaler Notfallstand heruntergeladen');
}

export async function openRecoveryCandidatesModal() {
  const candidates = await loadRecoveryCandidates();
  if (!candidates.length && !Store.hasUnsyncedBufferPrompt) {
    showToast('Keine lokalen Notfall-Entwürfe gefunden.');
    return;
  }

  const renderRows = candidates.map((c, idx) => `
    <div class="card" style="background:var(--surface-alt);margin:10px 0">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
        <div>
          <span class="qid">${esc(c.tabId)}</span>
          <span class="chip ${c.baseRevision !== Store.serverRevision ? 'warn' : ''}">${c.baseRevision !== Store.serverRevision ? `Basis Rev. ${c.baseRevision} vs. Server Rev. ${Store.serverRevision}` : `Rev. ${c.baseRevision}`}</span>
          ${c.locked ? '<span class="chip warn">Geschützt</span>' : ''}
        </div>
        <span class="tiny">${esc(new Date(c.updatedAt).toLocaleString('de-DE'))}</span>
      </div>
      <p style="margin:6px 0"><b>${esc(c.summary)}</b></p>
      <div class="actions-row" style="margin:6px 0 0">
        ${c.obsoleteKey
          ? `<button type="button" class="sm danger" data-rec-discard="${esc(c.entryKey)}">Veralteten Eintrag verwerfen</button>`
          : c.locked
            ? `<button type="button" class="sm primary" data-rec-unlock="${esc(c.entryKey)}">Mit Passphrase entschlüsseln</button>
               <button type="button" class="sm" data-rec-discard="${esc(c.entryKey)}">Verwerfen</button>`
            : `<button type="button" class="sm primary" data-rec-apply="${idx}">Auf aktuellen Serverstand anwenden</button>
               <button type="button" class="sm" data-rec-dl="${idx}">Als JSON laden ↓</button>
               <button type="button" class="sm" data-rec-discard="${esc(c.entryKey)}">Verwerfen</button>`}
      </div>
    </div>
  `).join('');

  const dlg = showModal({
    eyebrow: 'WIEDERHERSTELLUNG AUS RECOVERY-JOURNAL',
    title: 'Lokale Notfallstände nach Neustart / Abbruch',
    wide: true,
    bodyHtml: `
      <div class="notice warn">
        Serverseitige Änderungen werden <b>nicht stillschweigend überschrieben</b>. Du kannst erkannte Tab-Entwürfe gezielt in den aktuellen Stand (Rev. ${Store.serverRevision}) übernehmen, herunterladen oder verwerfen.
      </div>
      ${renderRows || '<p class="muted">Nur Legacy-Puffer vorhanden (siehe Dashboard).</p>'}
    `,
    actions: [{ label: 'Schließen', onClick: () => closeModal() }]
  });

  dlg.querySelectorAll('[data-rec-apply]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const c = candidates[Number(btn.dataset.recApply)];
      if (!c?.delta) return;
      Store.state = applyCompactDeltaToState(Store.state, c.delta);
      if (c.resumeState) Store.state.v7.resumeState = { ...(Store.state.v7.resumeState || {}), ...c.resumeState };
      Store._localMutationSeq++;
      Store.dirty = true;
      const saved = await flushSave('idb-crash-recovery');
      if (saved) {
        await removeRecoveryEntry(c.entryKey);
        Store.recoveryCandidates = await loadRecoveryCandidates();
        closeModal();
        showToast('Notfallstand auf Server wiederhergestellt');
      } else {
        showToast('Lokal angewendet – Server noch nicht erreichbar', { type: 'warn' });
        closeModal();
      }
    });
  });

  dlg.querySelectorAll('[data-rec-dl]').forEach(btn => {
    btn.addEventListener('click', () => {
      const c = candidates[Number(btn.dataset.recDl)];
      if (!c) return;
      triggerFileDownload(`Studio_Journal_${c.tabId}_${stamp()}.json`, JSON.stringify({ exportType: 'recovery-journal-delta', containsUnsavedChanges: true, ...c }, null, 2), 'application/json');
    });
  });

  dlg.querySelectorAll('[data-rec-unlock]').forEach(btn => {
    btn.addEventListener('click', () => {
      const entryKey = btn.dataset.recUnlock;
      passwordDialog({
        mode: 'decrypt',
        onSubmit: async pass => {
          const plain = await unlockPassphraseRecoveryEntry(entryKey, pass);
          Store.state = applyCompactDeltaToState(Store.state, plain.delta);
          if (plain.resumeState) Store.state.v7.resumeState = { ...(Store.state.v7.resumeState || {}), ...plain.resumeState };
          Store._localMutationSeq++;
          Store.dirty = true;
          const saved = await flushSave('passphrase-recovery');
          if (saved) await removeRecoveryEntry(entryKey);
          Store.recoveryCandidates = await loadRecoveryCandidates();
          showToast('Passphrase-geschützter Notfallstand wiederhergestellt');
        }
      });
    });
  });

  dlg.querySelectorAll('[data-rec-discard]').forEach(btn => {
    btn.addEventListener('click', async () => {
      await removeRecoveryEntry(btn.dataset.recDiscard);
      Store.recoveryCandidates = await loadRecoveryCandidates();
      closeModal();
      if (Store.recoveryCandidates.length) await openRecoveryCandidatesModal();
    });
  });
}

// Required 5-option Logout Protection (§ 05): NEVER leak plaintext drafts & NEVER silently discard unsaved work!
export async function initiateProtectedLogout() {
  const pending = await loadRecoveryCandidates();
  const hasUnsaved = Boolean(Store.dirty || Store.saveError || pending.length > 0);

  if (!hasUnsaved) {
    discardUnsyncedBuffer();
    await clearAllAccountRecoveryEntries();
    await apiLogout();
    window.location.reload();
    return;
  }

  // First try transparent auto-flush when online and no known conflict/error
  if (!Store.offlineUnsynced && navigator.onLine && !Store.saveError) {
    const res = await flushSave('logout');
    if (res && !Store.dirty && !Store.saveError) {
      discardUnsyncedBuffer();
      await clearAllAccountRecoveryEntries();
      await apiLogout();
      window.location.reload();
      return;
    }
  }

  // Still unsaved -> strictly show the 5 explicit options!
  showModal({
    eyebrow: 'UNGESICHERTE ÄNDERUNGEN BEIM ABMELDEN',
    title: 'Wie sollen noch nicht gespeicherte Daten behandelt werden?',
    wide: true,
    bodyHtml: `
      <div class="notice warn">
        Es liegen noch nicht mit dem Server synchronisierte Eingaben vor (${esc(Store.saveError || 'Offline / ausstehende Speicherung')}).
        Beim Abmelden werden aus Datenschutzgründen alle ungeschützten Browser-Zwischenspeicher bereinigt, sofern du nicht ausdrücklich einen Passphrase-Schutz oder Dateiexport wählst.
      </div>
    `,
    actions: [
      {
        label: 'Logout abbrechen',
        id: 'logoutAbortBtn',
        onClick: () => closeModal()
      },
      {
        label: 'Änderungen verwerfen & abmelden',
        id: 'logoutDiscardBtn',
        variant: 'danger',
        onClick: async () => {
          Store.dirty = false;
          Store.offlineUnsynced = false;
          Store.saveError = '';
          closeModal();
          discardUnsyncedBuffer();
          await clearAllAccountRecoveryEntries();
          await apiLogout();
          window.location.reload();
        }
      },
      {
        label: 'Notfallstand exportieren (.json) ↓',
        id: 'logoutExportBtn',
        onClick: () => {
          triggerEmergencyFullJson();
          showToast('Notfallstand geladen. Wähle jetzt Abmelden oder Abbrechen.');
        }
      },
      {
        label: 'Geschützten Notfallstand sichern (Passphrase)',
        id: 'logoutProtectBtn',
        onClick: () => {
          passwordDialog({
            mode: 'encrypt',
            onSubmit: async pass => {
              await protectTabEntryWithPassphrase({
                baselineState: Store._serverBaselineState || Store.state,
                currentState: Store.state,
                baseRevision: Store.serverRevision,
                mutationSeq: Store._localMutationSeq,
                passphrase: pass
              });
              Store.dirty = false;
              Store.offlineUnsynced = false;
              Store.saveError = '';
              discardUnsyncedBuffer();
              await apiLogout();
              window.location.reload();
            }
          });
        }
      },
      {
        label: 'Synchronisation abschließen & abmelden',
        id: 'logoutSyncBtn',
        variant: 'primary',
        onClick: async () => {
          const res = await flushSave('logout-retry');
          if (res && !Store.dirty && !Store.saveError) {
            closeModal();
            discardUnsyncedBuffer();
            await clearAllAccountRecoveryEntries();
            await apiLogout();
            window.location.reload();
          } else {
            showToast(Store.saveError || 'Server weiterhin nicht erreichbar. Bitte exportieren oder mit Passphrase sichern.', { type: 'warn' });
          }
        }
      }
    ]
  });
}
