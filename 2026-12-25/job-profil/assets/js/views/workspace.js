// Area 05 Workspace (V8 Web Edition):
// - Speichern & Backups (.career ZIP from PHP, .career.enc client-side AES-256-GCM, .json text-only,
//   Staged V1–V8 Import with Diff Preview, Bounded Server Recovery Points, Disk & Hosting Status)
// - Experten-Register (alle 15 Register)
// - Struktur & Quellen (Organisationen, eigene Fragen, Quellen & Roadmap)
// - Historie & Qualität (Antwortverlauf, Snapshots, validateV8)
// - Einstellungen & Konto (Design, Fokusmodus, Passwort ändern, Abmelden, Hosting-Diagnose)

import {
  apiBackupPreflight,
  apiCancelBackupStage,
  apiChangePassword,
  apiCommitBackupStage,
  apiCommitPartialStage,
  apiCreateSegmentPlan,
  apiDeleteCheckpoint,
  apiFetchHistoryArchive,
  apiGetCompat,
  apiListCheckpoints,
  apiListRecovery,
  apiLogout,
  apiPreviewCheckpointRestore,
  apiRestoreCheckpoint,
  apiRestoreRecovery,
  apiRoute,
  apiStageBackupFile,
  getBoot
} from '../api.js';
import { initiateProtectedLogout, openCreateMilestoneDialog } from '../backup-menu.js';
import { decryptBytes, encryptBytes, hasWebCrypto, wsDecryptText } from '../crypto.js';
import { esc, stamp, triggerFileDownload } from '../exporters.js';
import { formatBytes } from '../media.js';
import {
  cloneJson,
  detectFormat,
  PRIORITIES,
  STATUSES,
  validateV8
} from '../migration.js';
import {
  allQuestions,
  applyServerStateDirectly,
  applyTheme,
  flushSave,
  nextRegisterId,
  scheduleSave,
  Store,
  syncCatalogWithState,
  syncUpdatedRecoveryKey
} from '../state.js';
import { closeModal, confirmDialog, openReferencePicker, passwordDialog, showModal, showToast } from '../ui.js';

const SUB_TABS = [
  ['backups', 'Speichern & Backups'],
  ['registers', 'Experten-Register (15)'],
  ['structure', 'Struktur & Quellen'],
  ['history', 'Historie & Qualität'],
  ['settings', 'Konto & Einstellungen']
];

export function renderWorkspace(container, subTab = 'backups') {
  const activeTab = SUB_TABS.some(([id]) => id === subTab) ? subTab : 'backups';
  container.innerHTML = `
    <div class="eyebrow">05 WORKSPACE · SERVER, BACKUPS & KONTO</div>
    <h1>Daten, Sicherung & Sicherheit.</h1>
    <div class="subnav" role="navigation" aria-label="Workspace Bereiche">
      ${SUB_TABS.map(([id, label]) => `
        <button data-sub="${id}" ${activeTab === id ? 'aria-current="page"' : ''}>${esc(label)}</button>
      `).join('')}
    </div>
    <div id="workspace-body"></div>
  `;

  container.querySelectorAll('.subnav button').forEach(btn => {
    btn.addEventListener('click', () => {
      Store.route.sub = btn.dataset.sub;
      renderWorkspace(container, btn.dataset.sub);
    });
  });

  const body = container.querySelector('#workspace-body');
  if (activeTab === 'backups') renderBackupsView(body);
  else if (activeTab === 'registers') renderRegistersView(body);
  else if (activeTab === 'structure') renderStructureView(body);
  else if (activeTab === 'history') renderHistoryView(body);
  else renderSettingsView(body);
}

async function ensureCleanBeforeStage() {
  if (Store._inFlightSave) {
    await Store._inFlightSave;
  }
  if (Store.dirty || Store._saveTimer) {
    await flushSave('pre-import');
  }
  const dlg = document.getElementById('studio-dialog');
  if (dlg?.open && Store.saveError) {
    return { blockedByModal: true };
  }
  if (Store.dirty || Store.saveError || Store.offlineUnsynced) {
    throw new Error('Ungesicherte Änderungen konnten nicht synchronisiert werden. Bitte zuerst speichern oder lokal als JSON sichern.');
  }
  return { blockedByModal: false };
}

// --- Universal Staged Import Pipeline (V1–V8 JSON, V5/V6/V7/V8 Encrypted, .career ZIP, .career.enc) ---
export async function handleUniversalImportFile(file) {
  if (!file) return;
  try {
    const name = (file.name || '').toLowerCase();
    const buf = new Uint8Array(await file.arrayBuffer());

    // Binary ZIP (.career / .zip) -> flush pending edits first, then stage on PHP server
    if (name.endsWith('.career') || name.endsWith('.zip') || (buf[0] === 0x50 && buf[1] === 0x4b)) {
      const clean = await ensureCleanBeforeStage();
      if (clean.blockedByModal) return;
      const staged = await apiStageBackupFile(file, file.name);
      openServerStagePreviewModal(staged);
      return;
    }

    const text = new TextDecoder('utf-8').decode(buf);
    const parsed = JSON.parse(text);
    const fmt = detectFormat(parsed);

    if (fmt === 'encrypted-v7') {
      passwordDialog({
        mode: 'decrypt',
        onSubmit: async pass => {
          const decBytes = await decryptBytes(parsed, pass);
          const clean = await ensureCleanBeforeStage();
          if (clean.blockedByModal) return;
          const isZip = decBytes.length >= 4 && decBytes[0] === 0x50 && decBytes[1] === 0x4b;
          const isPartial = parsed.format === 'career-studio-v8-partial-encrypted';
          const blob = new Blob([decBytes], { type: isZip ? 'application/zip' : 'application/json' });
          const staged = await apiStageBackupFile(blob, isZip ? 'decrypted.career' : (isPartial ? 'decrypted-partial.json' : 'decrypted.json'));
          setTimeout(() => openServerStagePreviewModal(staged), 0);
        }
      });
      return;
    }

    if (fmt === 'encrypted-v5-v6') {
      passwordDialog({
        mode: 'decrypt',
        onSubmit: async pass => {
          const plain = await wsDecryptText(parsed, pass);
          const clean = await ensureCleanBeforeStage();
          if (clean.blockedByModal) return;
          const blob = new Blob([plain], { type: 'application/json' });
          const staged = await apiStageBackupFile(blob, 'decrypted-legacy.json');
          setTimeout(() => openServerStagePreviewModal(staged), 0);
        }
      });
      return;
    }

    if (fmt === 'unknown') {
      throw new Error('Unbekanntes Dateiformat. Unterstützt werden .career, .career.enc sowie V1–V8 JSON-Backups.');
    }

    const clean = await ensureCleanBeforeStage();
    if (clean.blockedByModal) return;
    const staged = await apiStageBackupFile(file, file.name);
    openServerStagePreviewModal(staged);
  } catch (err) {
    showModal({
      eyebrow: 'IMPORT FEHLGESCHLAGEN',
      title: 'Datei konnte nicht geprüft werden',
      bodyHtml: `<p>${esc(err.message)}</p>`,
      actions: [{ label: 'Schließen', variant: 'primary', onClick: () => closeModal() }]
    });
  }
}

export function openServerStagePreviewModal(staged) {
  if (staged.stageKind === 'partial') {
    openPartialRestoreModal(staged);
    return;
  }
  if (staged.stageKind === 'segmented-full') {
    openSegmentedRestoreModal(staged);
    return;
  }
  const diff = staged.diff;
  const rows = [
    ['Antwortdatensätze', diff.current.answers, diff.incoming.answers],
    ['Registereinträge (Projekte, Timeline…)', diff.current.records, diff.incoming.records],
    ['Visuelle Arbeitsproben (Metadaten)', diff.current.mediaAssets, diff.incoming.mediaAssets],
    ['Mitgelieferte Mediendateien im Archiv', '—', staged.mediaCount ?? 0],
    ['Werte / Interessen', `${diff.current.values} / ${diff.current.interests}`, `${diff.incoming.values} / ${diff.incoming.interests}`],
    ['Profil-Aussagen / Auszüge / Stellen', `${diff.current.claims}/${diff.current.excerpts}/${diff.current.jobs}`, `${diff.incoming.claims}/${diff.incoming.excerpts}/${diff.incoming.jobs}`],
    ['Gesamt-XP', diff.current.xp, diff.incoming.xp]
  ];

  const dlg = showModal({
    eyebrow: 'IMPORT-VORSCHAU (GESCHÜTZTES STAGING)',
    title: 'Arbeitsstand vor Übernahme vergleichen',
    wide: true,
    bodyHtml: `
      <div class="notice warn">
        ${diff.removed.length} aktuelle Antworten fehlen im Import · ${diff.changed.length} unterscheiden sich · ${diff.added.length} kommen neu hinzu.
        Vor der Übernahme legt der Server automatisch einen Wiederherstellungspunkt deines aktuellen Standes an.
      </div>
      <div class="tablewrap">
        <table class="v7table">
          <thead><tr><th>Merkmal</th><th>Aktuell (Server)</th><th>Import (migriert auf V8)</th></tr></thead>
          <tbody>
            ${rows.map(([label, a, b]) => `<tr><td>${esc(label)}</td><td class="tabular">${esc(a)}</td><td class="tabular"><b>${esc(b)}</b></td></tr>`).join('')}
          </tbody>
        </table>
      </div>
      ${(staged.warnings || []).map(w => `<p class="notice">${esc(w)}</p>`).join('')}
    `,
    actions: [
      {
        label: 'Abbrechen',
        id: 'v8ImpCancel',
        onClick: async () => {
          await apiCancelBackupStage(staged.stageId).catch(() => {});
          closeModal();
        }
      },
      {
        label: 'Aktuellen Stand vorab laden ↓',
        onClick: () => triggerFileDownload(`Vor-Import_${stamp()}.json`, JSON.stringify(Store.state, null, 2), 'application/json')
      },
      {
        label: 'Arbeitsstand auf Server ersetzen',
        variant: 'primary',
        id: 'v8ImpApply',
        onClick: async () => {
          try {
            if (Store.dirty || Store.saving || Store._inFlightSave) {
              throw new Error('Während der Vorschau entstanden ungesicherte Änderungen. Bitte zuerst speichern und Backup erneut öffnen.');
            }
            const res = await apiCommitBackupStage(staged.stageId);
            applyServerStateDirectly(res.state, res.revision, res.updated);
            closeModal();
            showToast('Backup übernommen (Text-Sicherungspunkt angelegt)');
          } catch (err) {
            if (err?.status === 409) {
              closeModal();
              showModal({
                eyebrow: 'IMPORT BLOCKIERT · VERSIONSKONFLIKT',
                title: 'Arbeitsstand wurde zwischenzeitlich geändert',
                bodyHtml: `<p>${esc(err.message || 'Seit der Vorschau wurde auf dem Server bereits eine neuere Revision gespeichert. Keine Daten wurden überschrieben.')}</p>`,
                actions: [
                  { label: 'Schließen', onClick: () => closeModal() },
                  {
                    label: 'Aktuellen Serverstand laden',
                    variant: 'primary',
                    id: 'v8ImpReloadServer',
                    onClick: async () => {
                      const fresh = await apiRoute('state');
                      const r = await fetch(fresh, { credentials: 'same-origin', cache: 'no-store' });
                      const d = await r.json();
                      applyServerStateDirectly(d.state, d.revision, d.updated);
                      closeModal();
                      showToast(`Server-Revision ${d.revision} geladen`);
                    }
                  }
                ]
              });
              return;
            }
            showToast(err.message || 'Import fehlgeschlagen');
          }
        }
      }
    ]
  });
  dlg?.addEventListener('cancel', () => { apiCancelBackupStage(staged.stageId).catch(() => {}); }, { once: true });
}

export function openSegmentedRestoreModal(staged) {
  const diff = staged.diff;
  const ready = Boolean(staged.readyToCommit);
  const dlg = showModal({
    eyebrow: 'SEGMENTIERTES GESAMTARCHIV',
    title: `Archiv-Set ${staged.setId} (${staged.receivedParts.length} / ${staged.totalParts} Teile)`,
    wide: true,
    bodyHtml: `
      <div class="notice ${ready ? '' : 'warn'}">
        ${ready
          ? `Alle ${staged.totalParts} Teile vollständig geprüft (${staged.mediaCount} Medien). Bereit zur atomaren Wiederherstellung.`
          : `Empfangene Teile: <b>${esc(staged.receivedParts.join(', '))}</b> · Noch fehlende Teile: <b>${esc((staged.missingParts || []).join(', '))}</b>. Bitte restliche Teilarchive hinzufügen.`}
      </div>
      ${diff ? `
        <p class="tiny">Vorschau Teil 1: ${diff.incoming.answers} Antworten · ${diff.incoming.records} Register · ${staged.mediaCount} Medien</p>
      ` : '<p class="tiny">Sobald Teil 1 geladen ist, erscheint hier die Inhaltsübersicht.</p>'}
      <input type="file" id="segNextPartFile" accept=".career,.zip,.enc" hidden>
    `,
    actions: [
      {
        label: 'Abbrechen',
        onClick: async () => {
          await apiCancelBackupStage(staged.stageId).catch(() => {});
          closeModal();
        }
      },
      ...(!ready ? [{
        label: '+ Weiteres Teilarchiv hinzufügen',
        id: 'segAddPartBtn',
        onClick: () => dlg.querySelector('#segNextPartFile')?.click()
      }] : []),
      ...(ready ? [{
        label: 'Vollständiges Segment-Set einspielen',
        variant: 'primary',
        id: 'v8ImpApply',
        onClick: async () => {
          const res = await apiCommitBackupStage(staged.stageId);
          applyServerStateDirectly(res.state, res.revision, res.updated);
          closeModal();
          showToast('Segmentiertes Gesamtarchiv vollständig wiederhergestellt');
        }
      }] : [])
    ]
  });

  dlg.querySelector('#segNextPartFile')?.addEventListener('change', async e => {
    const f = e.target.files?.[0];
    if (!f) return;
    closeModal();
    await handleUniversalImportFile(f);
  });
}

export function openPartialRestoreModal(staged, { isCheckpoint = false, checkpointId = '', onDone = null } = {}) {
  const analysis = staged.analysis || { items: [], counts: { new: 0, unchanged: 0, changed: 0 }, missingDependencies: [] };
  const manifest = staged.manifest || {};
  const scopeLabel = manifest.backupScope?.label || manifest.backupScope?.scopeType || 'Teilbereich';
  const items = analysis.items || [];
  let filterMode = 'all';

  // Default decisions: 'new' -> apply, 'unchanged' -> skip, 'changed' -> '' (must choose explicitly!)
  const decisions = {};
  for (const it of items) {
    if (it.status === 'new') decisions[it.itemKey] = 'apply';
    else if (it.status === 'unchanged') decisions[it.itemKey] = 'skip';
    else decisions[it.itemKey] = '';
  }

  const dlg = showModal({
    eyebrow: isCheckpoint ? 'CHECKPOINT-WIEDERHERSTELLUNG' : 'SELEKTIVE TEILARCHIV-ÜBERNAHME',
    title: `${scopeLabel} (Basis Rev. ${analysis.sourceBaseRevision || '?'} vs. Server Rev. ${analysis.currentRevision})`,
    wide: true,
    bodyHtml: `
      ${analysis.serverNewerThanBase ? `<div class="notice warn">Auf dem Server liegt bereits eine neuere Revision (<b>Rev. ${analysis.currentRevision}</b> &gt; Basis <b>Rev. ${analysis.sourceBaseRevision}</b>). Unbeteiligte Daten bleiben vollständig erhalten; Konflikte müssen bewusst entschieden werden.</div>` : ''}
      ${analysis.containsUnsavedChanges ? '<div class="notice warn">Dieser Export stammt aus einem nicht synchronisierten Offline-Notfallstand (enthält ungesicherte Entwürfe).</div>' : ''}
      ${(analysis.missingDependencies || []).length ? `
        <div class="notice">
          <b>Fehlende Abhängigkeiten im Teilarchiv (${analysis.missingDependencies.length}):</b>
          <div class="tiny">${analysis.missingDependencies.map(d => `${esc(d.id)}: ${esc(d.reason)}`).join('<br>')}</div>
        </div>
      ` : ''}
      <div class="actions-row" style="justify-content:space-between;align-items:center">
        <div class="actions-row" style="margin:0">
          <button type="button" class="sm primary" data-pf="all">Alle (${items.length})</button>
          <button type="button" class="sm" data-pf="changed">Abweichend (${analysis.counts?.changed || 0})</button>
          <button type="button" class="sm" data-pf="new">Neu (${analysis.counts?.new || 0})</button>
          <button type="button" class="sm" data-pf="unchanged">Identisch (${analysis.counts?.unchanged || 0})</button>
        </div>
        <button type="button" class="sm" id="partialApplyAllConflictBtn">Alle Abweichungen → Übernehmen</button>
      </div>
      <div id="partialTableWrap" style="max-height:300px;overflow:auto;margin-top:8px"></div>
      <div style="margin-top:10px;display:flex;gap:14px;flex-wrap:wrap;font-size:13px">
        <label style="display:flex;align-items:center;gap:6px"><input type="checkbox" id="partialProtectRights" checked> Bestehende strengere Freigaberechte auf Server schützen</label>
        ${analysis.resumePosition ? '<label style="display:flex;align-items:center;gap:6px"><input type="checkbox" id="partialApplyResume" checked> Gespeicherte Sequenz-Position übernehmen</label>' : ''}
      </div>
    `,
    actions: [
      {
        label: 'Abbrechen',
        onClick: async () => {
          if (!isCheckpoint && staged.stageId) await apiCancelBackupStage(staged.stageId).catch(() => {});
          closeModal();
        }
      },
      {
        label: 'Auswahl selektiv übernehmen',
        variant: 'primary',
        id: 'v8PartialApplyBtn',
        onClick: async () => {
          try {
            const missingDecision = items.find(it => it.status === 'changed' && !decisions[it.itemKey]);
            if (missingDecision) {
              showToast(`Konflikt für „${missingDecision.label}“ benötigt eine Auswahl (Übernehmen, Zusammenführen, Kopie oder Überspringen).`, { type: 'warn' });
              return;
            }
            const preserveExistingRights = Boolean(dlg.querySelector('#partialProtectRights')?.checked);
            const applyResumePosition = Boolean(dlg.querySelector('#partialApplyResume')?.checked);
            const res = isCheckpoint
              ? await apiRestoreCheckpoint({ id: checkpointId, expectedRevision: analysis.currentRevision, decisions, preserveExistingRights, applyResumePosition })
              : await apiCommitPartialStage({ stageId: staged.stageId, expectedRevision: analysis.currentRevision, decisions, preserveExistingRights, applyResumePosition });

            applyServerStateDirectly(res.state, res.revision, res.updated);
            closeModal();
            showToast('Teilbereich selektiv übernommen (Sicherungspunkt angelegt)');
            onDone?.();
          } catch (err) {
            if (err?.status === 409) {
              showToast('Server-Revision wurde zwischenzeitlich geändert (409). Bitte neu öffnen.', { type: 'warn' });
              return;
            }
            showToast(err.message || 'Teilimport fehlgeschlagen', { type: 'warn' });
          }
        }
      }
    ]
  });

  const renderRows = () => {
    const visible = items.filter(it => filterMode === 'all' || it.status === filterMode);
    const wrap = dlg.querySelector('#partialTableWrap');
    wrap.innerHTML = visible.length ? `
      <table class="v7table">
        <thead><tr><th>Eintrag</th><th>Status</th><th>Aktuell vs. Import</th><th>Entscheidung</th></tr></thead>
        <tbody>
          ${visible.map(it => {
            const curPrev = it.before ? JSON.stringify(it.before).slice(0, 75) : '—';
            const incPrev = it.after ? JSON.stringify(it.after).slice(0, 75) : '—';
            const dec = decisions[it.itemKey] || '';
            return `
              <tr>
                <td><span class="qid">${esc(it.id)}</span><div class="tiny">${esc(it.label)}</div></td>
                <td><span class="chip ${it.status === 'changed' ? 'warn' : it.status === 'new' ? '' : 'neutral'}">${esc(it.status)}</span></td>
                <td class="tiny"><b>Alt:</b> ${esc(curPrev)}<br><b>Neu:</b> ${esc(incPrev)}</td>
                <td>
                  <select data-pdec="${esc(it.itemKey)}" style="padding:5px;border-radius:6px;border:1px solid var(--line-strong)">
                    ${it.status === 'changed' ? `<option value="" ${dec === '' ? 'selected' : ''}>Bitte wählen…</option>` : ''}
                    <option value="apply" ${dec === 'apply' ? 'selected' : ''}>Übernehmen</option>
                    ${it.status === 'changed' ? `<option value="merge" ${dec === 'merge' ? 'selected' : ''}>Zusammenführen</option>` : ''}
                    ${it.supportsCopy ? `<option value="copy" ${dec === 'copy' ? 'selected' : ''}>Als Kopie anlegen</option>` : ''}
                    <option value="skip" ${dec === 'skip' ? 'selected' : ''}>Überspringen</option>
                  </select>
                </td>
              </tr>
            `;
          }).join('')}
        </tbody>
      </table>
    ` : '<p class="tiny">Keine Einträge in diesem Filter.</p>';

    wrap.querySelectorAll('[data-pdec]').forEach(sel => {
      sel.addEventListener('change', () => { decisions[sel.dataset.pdec] = sel.value; });
    });
  };
  renderRows();

  dlg.querySelectorAll('[data-pf]').forEach(btn => {
    btn.addEventListener('click', () => {
      filterMode = btn.dataset.pf;
      dlg.querySelectorAll('[data-pf]').forEach(b => b.classList.toggle('primary', b === btn));
      renderRows();
    });
  });

  dlg.querySelector('#partialApplyAllConflictBtn')?.addEventListener('click', () => {
    for (const it of items) {
      if (it.status === 'changed') decisions[it.itemKey] = 'apply';
    }
    renderRows();
  });
}

function renderBackupsView(body) {
  const s = Store.state;
  const boot = getBoot();
  const mediaCount = (s.v7.mediaAssets || []).length;
  const answerCount = Object.keys(s.answers || {}).length;

  body.innerHTML = `
    <div class="grid-2">
      <div class="card">
        <div class="eyebrow">SERVER-SPEICHER</div>
        <h2>Revision ${Store.serverRevision} · ${boot.storageMode === 'outside-webroot' ? 'Außerhalb Webroot ✓' : 'Geschützt im Webroot'}</h2>
        <div id="wsDiskInfo" class="muted">Lade Speicherplatz-Übersicht…</div>
      </div>

      <div class="card">
        <div class="eyebrow">EXPORT, PREFLIGHT &amp; PORTABILITÄT</div>
        <h2>${answerCount} Antworten · ${mediaCount} Medien</h2>
        <div id="wsPreflightBox" class="tiny" style="margin-bottom:10px">Berechne Archivgröße &amp; Kompatibilität…</div>
        <div class="actions-row">
          <button type="button" class="primary" id="expCareerBtn">Vollständiges .career Archiv (inkl. Medien) ↓</button>
          <button type="button" id="expSegmentBtn">Segmentiertes Backup (Teil 1..N) ↓</button>
          <button type="button" id="expCareerEncBtn">Verschlüsselt (.career.enc) ↓</button>
          <button type="button" id="expJsonBtn">Kleine Text-Sicherung (.json, ohne Medien) ↓</button>
        </div>
        <p class="tiny" style="margin-top:8px">Empfehlung: Lade regelmäßig ein vollständiges <code>.career</code> Archiv auf deinen eigenen Computer herunter. Bei Medienbeständen &gt; 500 MiB verhindert die Preflight-Prüfung unlesbare Einzelarchive und steuert automatisch auf segmentierte Sets um.</p>
      </div>
    </div>

    <div class="card">
      <h2>Backup, Teilarchiv oder Segment-Set importieren (V1–V8)</h2>
      <p class="muted">Unterstützt vollständige <code>.career</code> / <code>.career.enc</code>, mehrteilige Segment-Sets, selektive Teilarchive sowie JSON-Backups aus V1–V8. Teilarchive überschreiben niemals pauschal deinen Gesamtbestand.</p>
      <div class="dropzone" id="backupDropzone" style="padding:20px">
        <b>Backup-Datei hier ablegen</b>
        <div class="actions-row" style="justify-content:center;margin-top:8px">
          <button type="button" class="primary" id="backupPickBtn">Datei auswählen…</button>
          <input type="file" id="backupFileInp" accept=".career,.enc,.json,.zip,application/json" hidden>
        </div>
      </div>
    </div>

    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
        <h2>Checkpoints &amp; benannte Meilensteine</h2>
        <button type="button" class="sm primary" id="wsCreateMilestoneBtn">+ Meilenstein erstellen</button>
      </div>
      <p class="tiny">Automatische Checkpoints bleiben bis zu 50 Einträgen erhalten; manuelle Meilensteine werden nicht automatisch gelöscht.</p>
      <div id="wsCheckpointList"><p class="tiny">Lade Checkpoints…</p></div>
    </div>

    <div class="card">
      <h2>Automatische Server-Wiederherstellungspunkte</h2>
      <div class="notice warn">
        Hinweis: Diese Punkte liegen auf demselben Webhosting und schützen vor Fehlbedienung oder Überschreiben – sie ersetzen kein heruntergeladenes externes Backup!
      </div>
      <div id="wsRecoveryList"><p class="tiny">Lade Wiederherstellungspunkte…</p></div>
    </div>
  `;

  let lastPreflight = null;
  apiBackupPreflight().then(pf => {
    lastPreflight = pf;
    const box = body.querySelector('#wsPreflightBox');
    if (!box) return;
    const warn = !pf.singleArchiveRestorable
      ? `<div class="notice warn" style="margin:6px 0">${esc((pf.blockingReasons || []).join(' '))}</div>`
      : '';
    box.innerHTML = `
      Erwartete Archivgröße (unkomprimiert): <b>${esc(formatBytes(pf.sizes?.estimatedUncompressedBytes || 0))}</b>
      · Einzelarchiv (&le; 500 MiB): <b>${pf.singleArchiveRestorable ? 'Kompatibel ✓' : 'Segmentierung erforderlich'}</b>
      · Browser-.career.enc (&le; 96 MiB): <b>${pf.browserEncryptSupported ? 'Ja ✓' : 'Nur unverschlüsselt / Segment'}</b>
      ${warn}
    `;
  }).catch(() => {});

  const loadCheckpoints = () => {
    apiListCheckpoints().then(res => {
      const el = body.querySelector('#wsCheckpointList');
      if (!el) return;
      const items = res.items || [];
      el.innerHTML = items.length ? items.slice(0, 25).map(cp => `
        <div class="lineitem">
          <div>
            <span class="qid">${esc(cp.id)}</span>
            <span class="chip ${cp.kind === 'milestone' ? '' : 'neutral'}">${cp.kind === 'milestone' ? 'Meilenstein' : 'Auto-Checkpoint'}</span>
            <b>${esc(cp.title)}</b>
            <div class="tiny">${esc(cp.createdAt.slice(0, 16))} · Bereich: ${esc(cp.scopeType)} · Rev. ${esc(cp.baseRevision)}</div>
          </div>
          <div class="actions-row" style="margin:0">
            <button type="button" class="sm" data-cp-preview="${esc(cp.id)}">Vorschau &amp; Wiederherstellen</button>
            <button type="button" class="sm danger" data-cp-del="${esc(cp.id)}">Löschen</button>
          </div>
        </div>
      `).join('') : '<p class="tiny">Noch keine granularen Checkpoints oder Meilensteine vorhanden.</p>';

      el.querySelectorAll('[data-cp-preview]').forEach(btn => {
        btn.addEventListener('click', async () => {
          const prev = await apiPreviewCheckpointRestore(btn.dataset.cpPreview);
          openPartialRestoreModal({
            stageKind: 'partial',
            manifest: { backupScope: { scopeType: prev.checkpoint.scopeType, label: prev.checkpoint.title } },
            analysis: prev.analysis
          }, { isCheckpoint: true, checkpointId: prev.checkpoint.id, onDone: loadCheckpoints });
        });
      });
      el.querySelectorAll('[data-cp-del]').forEach(btn => {
        btn.addEventListener('click', async () => {
          await apiDeleteCheckpoint(btn.dataset.cpDel);
          loadCheckpoints();
        });
      });
    }).catch(() => {});
  };
  loadCheckpoints();
  body.querySelector('#wsCreateMilestoneBtn')?.addEventListener('click', () => {
    openCreateMilestoneDialog({ scopeType: 'sequence', label: 'Arbeitsstand' });
  });

  apiGetCompat().then(res => {
    const el = body.querySelector('#wsDiskInfo');
    if (!el) return;
    const d = res.disk || {};
    el.innerHTML = `
      <p style="margin:4px 0">Belegt: <b>${esc(formatBytes(d.totalUsedBytes || 0))}</b> (Texte ${esc(formatBytes(d.stateBytes || 0))} · Medien ${esc(formatBytes(d.mediaBytes || 0))})</p>
      <p class="tiny" style="margin:0">Freier Platz: ${d.freeDiskBytes ? esc(formatBytes(d.freeDiskBytes)) : 'unbekannt'} · Pfad: <code>${esc(res.dataDir)}</code></p>
    `;
  }).catch(() => {});

  const loadRecovery = () => {
    apiListRecovery().then(res => {
      const el = body.querySelector('#wsRecoveryList');
      if (!el) return;
      const items = res.items || [];
      el.innerHTML = items.length ? items.map(it => `
        <div class="lineitem">
          <div>
            <span class="qid">${esc(it.id)}</span>
            <div class="tiny">${esc(it.created)} · ${esc(formatBytes(it.size))} · ${esc(it.summary?.answers ?? '?')} Antworten</div>
          </div>
          <button type="button" class="sm" data-rec-restore-btn="${esc(it.id)}">Vorschau & Wiederherstellen</button>
        </div>
      `).join('') : '<p class="tiny">Noch keine automatischen Wiederherstellungspunkte vorhanden (werden bei wichtigen Aktionen automatisch angelegt).</p>';

      el.querySelectorAll('[data-rec-restore-btn]').forEach(btn => {
        btn.addEventListener('click', async () => {
          const id = btn.dataset.recRestoreBtn;
          const prev = await apiRestoreRecovery(id, true);
          const ok = await confirmDialog({
            title: 'Wiederherstellungspunkt einspielen?',
            message: `Stand ${id}: ${prev.diff.incoming.answers} Antworten (aktuell: ${prev.diff.current.answers}). Dein jetziger Stand wird vorher erneut gesichert.`,
            confirmLabel: 'Jetzt wiederherstellen'
          });
          if (!ok) return;
          const res = await apiRestoreRecovery(id, false);
          applyServerStateDirectly(res.state, res.revision, res.updated);
          showToast('Wiederherstellungspunkt eingespielt');
          loadRecovery();
        });
      });
    }).catch(() => {});
  };
  loadRecovery();

  const openSegmentPlanModal = async () => {
    try {
      await flushSave('pre-segment');
      const { plan } = await apiCreateSegmentPlan();
      showModal({
        eyebrow: 'SEGMENTIERTES GESAMTARCHIV',
        title: `${plan.totalParts} wiederherstellbare Teilarchive (Set ${plan.setId})`,
        wide: true,
        bodyHtml: `
          <p class="muted">Lade alle ${plan.totalParts} Teilarchive nacheinander herunter und lege sie gemeinsam ab. Beim Wiederherstellen sammelt Studio automatisch alle Teile vor dem atomaren Commit.</p>
          ${(plan.segments || []).map(seg => `
            <div class="lineitem">
              <div>
                <b>Teil ${seg.partIndex} von ${plan.totalParts}</b> · ${seg.includesState ? 'Arbeitsstand + Historie + ' : ''}${seg.mediaCount} Medien
                <div class="tiny">ca. ${esc(formatBytes(seg.estimatedBytes))}</div>
              </div>
              <button type="button" class="sm primary" data-seg-dl="${seg.partIndex}">Teil ${seg.partIndex} laden ↓</button>
            </div>
          `).join('')}
        `,
        actions: [{ label: 'Schließen', onClick: () => closeModal() }]
      });
      document.getElementById('studio-dialog')?.querySelectorAll('[data-seg-dl]').forEach(b => {
        b.addEventListener('click', () => {
          window.location.href = apiRoute('backup/export-segment', { setId: plan.setId, part: b.dataset.segDl });
        });
      });
    } catch (err) {
      showToast(err.message || 'Segmentplan fehlgeschlagen', { type: 'warn' });
    }
  };

  body.querySelector('#expSegmentBtn')?.addEventListener('click', openSegmentPlanModal);

  body.querySelector('#expCareerBtn')?.addEventListener('click', async () => {
    const pf = lastPreflight || await apiBackupPreflight().catch(() => null);
    if (pf && !pf.singleArchiveRestorable) {
      showToast('Einzelarchiv > Limit — öffne segmentierten Export.', { type: 'warn' });
      await openSegmentPlanModal();
      return;
    }
    window.location.href = apiRoute('backup/export-career');
    showToast('Download des .career Archivs gestartet');
  });

  body.querySelector('#expCareerEncBtn')?.addEventListener('click', () => {
    if (!hasWebCrypto()) {
      showToast('Web Crypto ist nur über HTTPS oder localhost verfügbar.', { type: 'warn' });
      return;
    }
    if (lastPreflight && !lastPreflight.browserEncryptSupported) {
      showToast('Archiv für direkte Browser-Verschlüsselung (> 96 MiB) zu groß. Bitte segmentiertes Backup oder unverschlüsseltes .career wählen.', { type: 'warn' });
      return;
    }
    passwordDialog({
      mode: 'encrypt',
      onSubmit: async pass => {
        const res = await fetch(apiRoute('backup/export-career'), { credentials: 'same-origin' });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          throw new Error(err.message || 'Archiv konnte nicht vom Server geladen werden.');
        }
        const zipBytes = new Uint8Array(await res.arrayBuffer());
        const envelope = await encryptBytes(zipBytes, pass, 'career-studio-v8-encrypted');
        triggerFileDownload(`Career-Studio-V8_${stamp()}.career.enc`, JSON.stringify(envelope), 'application/json');
        showToast('Verschlüsselte .career.enc Datei erstellt');
      }
    });
  });

  body.querySelector('#expJsonBtn')?.addEventListener('click', () => {
    window.location.href = apiRoute('backup/export-json');
    showToast('Text-Backup (.json, ohne Mediendateien) gestartet');
  });

  const inp = body.querySelector('#backupFileInp');
  const dz = body.querySelector('#backupDropzone');
  body.querySelector('#backupPickBtn')?.addEventListener('click', () => inp.click());
  inp?.addEventListener('change', async e => {
    if (e.target.files?.[0]) await handleUniversalImportFile(e.target.files[0]);
    e.target.value = '';
  });
  dz?.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('drag'); });
  dz?.addEventListener('dragleave', () => dz.classList.remove('drag'));
  dz?.addEventListener('drop', async e => {
    e.preventDefault();
    dz.classList.remove('drag');
    if (e.dataTransfer?.files?.[0]) await handleUniversalImportFile(e.dataTransfer.files[0]);
  });
}

function renderRegistersView(body) {
  const s = Store.state;
  const ui = Store.ui;
  const regNames = Object.keys(Store.catalog.schemas);
  if (!regNames.includes(ui.registryName)) ui.registryName = regNames[0];
  const records = s.records[ui.registryName] || [];
  const fields = Store.catalog.schemas[ui.registryName] || [];
  const qLower = ui.registryQuery.trim().toLowerCase();
  const list = records.filter(r => !qLower || `${r.id} ${JSON.stringify(r.data)}`.toLowerCase().includes(qLower));

  body.innerHTML = `
    <div class="toolbar">
      <label class="field" style="min-width:220px">Register auswählen
        <select id="wsRegSel">
          ${regNames.map(n => `<option value="${esc(n)}" ${ui.registryName === n ? 'selected' : ''}>${esc(n)} (${(s.records[n] || []).length})</option>`).join('')}
        </select>
      </label>
      <label class="field" style="flex:1;min-width:190px">Suchen
        <input type="search" id="wsRegSearch" value="${esc(ui.registryQuery)}" placeholder="ID oder Inhalt…">
      </label>
      <button type="button" class="primary" id="wsRegAddBtn">+ Datensatz</button>
    </div>

    ${list.map(r => `
      <details class="card">
        <summary style="cursor:pointer"><span class="qid">${esc(r.id)}</span> · <b>${esc(r.data[fields[0]] || 'Unbenannt')}</b> <span class="tiny">${esc(r.data.Status || '')}</span></summary>
        <div class="fields-grid" style="margin-top:12px">
          ${fields.map(f => {
            if (f === 'Status') {
              return `<label class="field">${esc(f)}<select data-rec-id="${esc(r.id)}" data-rec-f="${esc(f)}">${STATUSES.map(st => `<option value="${esc(st)}" ${(r.data[f] || 'Nicht begonnen') === st ? 'selected' : ''}>${esc(st)}</option>`).join('')}</select></label>`;
            }
            if (/ID|Beleg|Quelle/i.test(f)) {
              return `<div class="field"><span>${esc(f)}</span><div style="display:flex;gap:6px"><input type="text" data-rec-id="${esc(r.id)}" data-rec-f="${esc(f)}" value="${esc(r.data[f] || '')}"><button type="button" class="sm" data-rec-pick="${esc(r.id)}" data-rec-pf="${esc(f)}">Wählen</button></div></div>`;
            }
            return `<label class="field">${esc(f)}<textarea class="short" data-rec-id="${esc(r.id)}" data-rec-f="${esc(f)}">${esc(r.data[f] || '')}</textarea></label>`;
          }).join('')}
        </div>
        <button type="button" class="sm danger" data-rec-del="${esc(r.id)}" style="margin-top:10px">Datensatz löschen</button>
      </details>
    `).join('') || '<div class="empty-state">Noch keine Datensätze in diesem Register.</div>'}
  `;

  body.querySelector('#wsRegSel')?.addEventListener('change', e => { ui.registryName = e.target.value; renderRegistersView(body); });
  body.querySelector('#wsRegSearch')?.addEventListener('input', e => { ui.registryQuery = e.target.value; renderRegistersView(body); });
  body.querySelector('#wsRegAddBtn')?.addEventListener('click', () => {
    const id = nextRegisterId(ui.registryName);
    (s.records[ui.registryName] ??= []).unshift({ id, data: { Status: 'In Bearbeitung' } });
    scheduleSave({ immediate: true });
    renderRegistersView(body);
  });
  body.querySelectorAll('[data-rec-id]').forEach(el => {
    const evt = el.tagName === 'SELECT' ? 'change' : 'input';
    el.addEventListener(evt, () => {
      const rec = records.find(r => r.id === el.dataset.recId);
      if (rec) { rec.data[el.dataset.recF] = el.value; scheduleSave(); }
    });
  });
  body.querySelectorAll('[data-rec-pick]').forEach(btn => {
    btn.addEventListener('click', () => {
      const rec = records.find(r => r.id === btn.dataset.recPick);
      if (!rec) return;
      openReferencePicker({
        currentValue: rec.data[btn.dataset.recPf] || '',
        onApply: val => { rec.data[btn.dataset.recPf] = val; scheduleSave({ immediate: true }); renderRegistersView(body); }
      });
    });
  });
  body.querySelectorAll('[data-rec-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.records[ui.registryName] = records.filter(r => r.id !== btn.dataset.recDel);
      scheduleSave({ immediate: true });
      renderRegistersView(body);
    });
  });
}

function renderStructureView(body) {
  const s = Store.state;
  const slots = Store.catalog.orgSlots || [];

  body.innerHTML = `
    <div class="grid-2" style="align-items:start">
      <div class="card">
        <h2>Unternehmen für Fragenblock C</h2>
        <p class="tiny">Basis-Unternehmen umbenennen oder ausblenden, eigene ergänzen – alle Antworten bleiben erhalten.</p>
        ${slots.map(slot => `
          <div class="lineitem">
            <input type="text" data-org-rename="${slot.index}" data-org-orig="${esc(slot.original)}" data-org-base="${slot.isBase ? '1' : '0'}" value="${esc(slot.name)}" style="flex:1;padding:6px 8px;border-radius:8px;border:1px solid var(--line-strong)">
            ${slot.isBase
              ? `<button type="button" class="sm" data-org-hide="${esc(slot.original)}">${slot.hidden ? 'Einblenden' : 'Ausblenden'}</button>`
              : `<button type="button" class="sm danger" data-org-del="${esc(slot.original)}">Löschen</button>`}
          </div>
        `).join('')}
        <div style="display:flex;gap:8px;margin-top:10px">
          <input type="text" id="newOrgInp" placeholder="Neues Unternehmen hinzufügen…" style="flex:1;padding:8px;border-radius:8px;border:1px solid var(--line-strong)">
          <button type="button" class="primary" id="addOrgBtn">+ Hinzufügen</button>
        </div>
      </div>

      <div class="card">
        <h2>Eigene Fragen (${(s.customQuestions || []).length})</h2>
        <div class="fields-grid">
          <input type="text" id="newCustomQTitle" placeholder="Neue Frage formulieren…" class="field full" style="padding:8px;border-radius:8px;border:1px solid var(--line-strong)">
          <select id="newCustomQGroup" style="padding:8px;border-radius:8px;border:1px solid var(--line-strong)">
            ${Store.catalog.groups.map(g => `<option value="${esc(g.id)}">${esc(g.id)} · ${esc(g.title)}</option>`).join('')}
          </select>
          <select id="newCustomQKind" style="padding:8px;border-radius:8px;border:1px solid var(--line-strong)">
            <option value="text">Freitext</option>
            <option value="skill">Kompetenz</option>
          </select>
        </div>
        <button type="button" class="primary" id="addCustomQBtn" style="margin-top:10px">+ Eigene Frage anlegen</button>

        <div style="margin-top:12px;max-height:240px;overflow-y:auto">
          ${(s.customQuestions || []).map(q => `
            <div class="lineitem">
              <div><span class="qid">${esc(q.id)}</span> ${esc(q.title)}</div>
              <button type="button" class="sm danger" data-del-cq="${esc(q.id)}">Löschen</button>
            </div>
          `).join('') || '<p class="tiny">Noch keine eigenen Fragen.</p>'}
        </div>
      </div>
    </div>

    <details class="card">
      <summary style="cursor:pointer;font-weight:650">Datenquellen (${Store.catalog.sources.length}) & 10-Phasen-Roadmap (${Store.catalog.outputs.length} Ergebnisse)</summary>
      <div class="grid-2" style="margin-top:12px">
        <div>
          <h3>Quellentypen</h3>
          ${Store.catalog.sources.map(src => {
            const sp = s.sourcePlans?.[src.id] || {};
            return `<div class="lineitem">
              <span><span class="qid">${esc(src.id)}</span> ${esc(src.title)}</span>
              <select data-sp-id="${esc(src.id)}" style="padding:4px 8px;border-radius:6px;border:1px solid var(--line-strong)">
                ${['Ungeprüft', 'Zugänglich', 'Teilweise zugänglich', 'Nicht zugänglich', 'Nicht anwendbar'].map(a => `<option value="${a}" ${(sp.access || 'Ungeprüft') === a ? 'selected' : ''}>${a}</option>`).join('')}
              </select>
            </div>`;
          }).join('')}
        </div>
        <div>
          <h3>10 Phasen</h3>
          ${Store.catalog.phases.map(([id, title]) => `
            <div class="lineitem">
              <span><b>Phase ${esc(id)}:</b> ${esc(title)}</span>
              <select data-ph-id="${esc(id)}" style="padding:4px 8px;border-radius:6px;border:1px solid var(--line-strong)">
                ${STATUSES.map(st => `<option value="${esc(st)}" ${(s.phaseStates[id] || 'Nicht begonnen') === st ? 'selected' : ''}>${esc(st)}</option>`).join('')}
              </select>
            </div>
          `).join('')}
        </div>
      </div>
    </details>
  `;

  body.querySelectorAll('[data-org-rename]').forEach(inp => {
    inp.addEventListener('change', () => {
      const val = inp.value.trim();
      if (!val) return;
      if (inp.dataset.orgBase === '1') s.orgRenames[inp.dataset.orgOrig] = val;
      else {
        const idx = s.customOrgs.indexOf(inp.dataset.orgOrig);
        if (idx >= 0) s.customOrgs[idx] = val;
      }
      syncCatalogWithState();
      scheduleSave({ immediate: true });
      renderStructureView(body);
    });
  });

  body.querySelectorAll('[data-org-hide]').forEach(btn => {
    btn.addEventListener('click', () => {
      const orig = btn.dataset.orgHide;
      if (s.hiddenOrgs.includes(orig)) s.hiddenOrgs = s.hiddenOrgs.filter(x => x !== orig);
      else s.hiddenOrgs.push(orig);
      syncCatalogWithState();
      scheduleSave({ immediate: true });
      renderStructureView(body);
    });
  });

  body.querySelectorAll('[data-org-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.customOrgs = s.customOrgs.filter(x => x !== btn.dataset.orgDel);
      syncCatalogWithState();
      scheduleSave({ immediate: true });
      renderStructureView(body);
    });
  });

  body.querySelector('#addOrgBtn')?.addEventListener('click', () => {
    const name = body.querySelector('#newOrgInp').value.trim();
    if (!name || Store.catalog.orgs.includes(name)) return;
    s.customOrgs.push(name);
    syncCatalogWithState();
    scheduleSave({ immediate: true });
    renderStructureView(body);
  });

  body.querySelector('#addCustomQBtn')?.addEventListener('click', () => {
    const title = body.querySelector('#newCustomQTitle').value.trim();
    if (!title) return;
    const existing = allQuestions().map(q => q.id);
    let n = 1;
    while (existing.includes(`Q-X-${String(n).padStart(3, '0')}`)) n++;
    s.customQuestions.push({
      id: `Q-X-${String(n).padStart(3, '0')}`,
      group: body.querySelector('#newCustomQGroup').value,
      kind: body.querySelector('#newCustomQKind').value,
      priority: PRIORITIES[1],
      origin: 'Eigene Ergänzung',
      title
    });
    scheduleSave({ immediate: true });
    renderStructureView(body);
  });

  body.querySelectorAll('[data-del-cq]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.customQuestions = s.customQuestions.filter(q => q.id !== btn.dataset.delCq);
      scheduleSave({ immediate: true });
      renderStructureView(body);
    });
  });

  body.querySelectorAll('[data-sp-id]').forEach(sel => {
    sel.addEventListener('change', () => { (s.sourcePlans[sel.dataset.spId] ??= {}).access = sel.value; scheduleSave(); });
  });
  body.querySelectorAll('[data-ph-id]').forEach(sel => {
    sel.addEventListener('change', () => { s.phaseStates[sel.dataset.phId] = sel.value; scheduleSave(); });
  });
}

function renderHistoryView(body) {
  const s = Store.state;
  const check = validateV8(s, Store.baseCatalog);
  const hist = (s.v6.history || []).slice().reverse().slice(0, 60);

  body.innerHTML = `
    <div class="grid-2">
      <div class="card">
        <h2>Datenintegrität & Diagnose</h2>
        <p>${check.errors.length === 0 ? 'Keine Schemafehler gefunden.' : `${check.errors.length} Fehler erkannt.`}</p>
        ${check.errors.map(e => `<div class="notice danger">${esc(e)}</div>`).join('')}
        ${check.warnings.map(w => `<div class="notice warn">${esc(w)}</div>`).join('')}
      </div>

      <div class="card">
        <h2>Antwort-Snapshots (${(s.v6.checkpoints || []).length})</h2>
        <div style="display:flex;gap:8px;margin-bottom:10px">
          <input type="text" id="snapTitleInp" placeholder="Snapshot benennen…" style="flex:1;padding:8px;border-radius:8px;border:1px solid var(--line-strong)">
          <button type="button" class="primary" id="snapCreateBtn">Erstellen</button>
        </div>
        ${(s.v6.checkpoints || []).slice().reverse().map(c => `
          <div class="lineitem">
            <div><b>${esc(c.title)}</b><div class="tiny">${esc(c.at.slice(0, 16))} · ${Object.keys(c.answers || {}).length} Antworten</div></div>
            <button type="button" class="sm" data-snap-restore="${esc(c.id)}">Wiederherstellen</button>
          </div>
        `).join('') || '<p class="tiny">Noch keine Snapshots.</p>'}
      </div>
    </div>

    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
        <h2>Antwort-Änderungsverlauf (${(s.v6.history || []).length} aktiv${s.v6.archivedHistoryCount ? ` + ${s.v6.archivedHistoryCount} archiviert` : ''})</h2>
        <div class="actions-row" style="margin:0">
          ${s.v6.archivedHistoryCount ? '<button type="button" class="sm" id="histLoadArchivedBtn">Archivierte Historie laden</button>' : ''}
          <button type="button" class="sm" id="histExportBtn">Historie .json ↓</button>
        </div>
      </div>
      <div id="histArchiveWrap" style="margin-top:8px"></div>
      ${hist.map(r => `
        <details style="padding:8px 0;border-bottom:1px solid var(--line)">
          <summary style="cursor:pointer"><span class="qid">${esc(r.key)}</span> · ${esc(r.title)} <span class="tiny">${esc(r.at.slice(0, 16))} · ${esc(r.reason)}</span></summary>
          <div class="actions-row">
            <button type="button" class="sm" data-rev-restore="${esc(r.id)}">Vorherigen Stand („Vorher“) wiederherstellen</button>
          </div>
          <pre style="font-size:11.5px;background:var(--surface-alt);padding:8px;border-radius:6px;overflow:auto">${esc(JSON.stringify(r.before, null, 2))}</pre>
        </details>
      `).join('') || '<p class="tiny">Noch keine Änderungen protokolliert.</p>'}
    </div>
  `;

  body.querySelector('#snapCreateBtn')?.addEventListener('click', () => {
    const title = body.querySelector('#snapTitleInp').value.trim();
    if (!title) return;
    s.v6.checkpoints.push({ id: `SNP-${String(++s.v6.seq).padStart(6, '0')}`, title, at: new Date().toISOString(), answers: cloneJson(s.answers) });
    scheduleSave({ immediate: true });
    renderHistoryView(body);
  });

  body.querySelectorAll('[data-snap-restore]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const cp = s.v6.checkpoints.find(c => c.id === btn.dataset.snapRestore);
      if (!cp) return;
      const ok = await confirmDialog({ title: 'Snapshot wiederherstellen?', message: `Antworten auf „${cp.title}“ zurücksetzen.` });
      if (!ok) return;
      s.answers = cloneJson(cp.answers);
      scheduleSave({ immediate: true, historyReason: `Snapshot ${cp.id}` });
      renderHistoryView(body);
    });
  });

  body.querySelectorAll('[data-rev-restore]').forEach(btn => {
    btn.addEventListener('click', () => {
      const rev = s.v6.history.find(x => x.id === btn.dataset.revRestore);
      if (!rev) return;
      if (rev.before === null) delete s.answers[rev.key];
      else s.answers[rev.key] = cloneJson(rev.before);
      scheduleSave({ immediate: true, historyReason: 'Wiederherstellung' });
      showToast(`Stand vor ${rev.id} wiederhergestellt`);
      renderHistoryView(body);
    });
  });

  body.querySelector('#histLoadArchivedBtn')?.addEventListener('click', async () => {
    const wrap = body.querySelector('#histArchiveWrap');
    if (!wrap) return;
    const arch = await apiFetchHistoryArchive('', 0, 50);
    wrap.innerHTML = (arch.items || []).length
      ? `<div class="notice">Ausgelagerte Revisionen (${arch.total} gesamt, neueste 50):<div style="max-height:200px;overflow:auto;margin-top:6px">${arch.items.map(r => `<div class="tiny"><span class="qid">${esc(r.id)}</span> ${esc(r.key)} · ${esc(r.at?.slice(0, 16) || '')}</div>`).join('')}</div></div>`
      : '<p class="tiny">Keine ausgelagerten Einträge gefunden.</p>';
  });

  body.querySelector('#histExportBtn')?.addEventListener('click', () => {
    triggerFileDownload(`Career_Historie_${stamp()}.json`, JSON.stringify({ history: s.v6.history, checkpoints: s.v6.checkpoints }, null, 2), 'application/json');
  });
}

function renderSettingsView(body) {
  const s = Store.state;
  const boot = getBoot();

  body.innerHTML = `
    <div class="grid-2" style="align-items:start">
      <div class="card">
        <h2>Darstellung & Arbeitsmodus</h2>
        <div class="fields-grid">
          <label class="field">Farbschema
            <select id="setTheme">
              <option value="system" ${s.v6.theme === 'system' ? 'selected' : ''}>System (Hell/Dunkel automatisch)</option>
              <option value="light" ${s.v6.theme === 'light' ? 'selected' : ''}>Hell</option>
              <option value="dark" ${s.v6.theme === 'dark' ? 'selected' : ''}>Dunkel</option>
            </select>
          </label>
          <label class="field">Tagesziel (Meilensteine pro Tag)
            <select id="setGoal">
              ${[3, 5, 10, 15].map(n => `<option value="${n}" ${s.game.goal === n ? 'selected' : ''}>${n} Schritte</option>`).join('')}
            </select>
          </label>
          <label class="field full" style="flex-direction:row;align-items:center;gap:10px;padding-top:6px">
            <input type="checkbox" id="setGameEnabled" ${s.game.enabled !== false ? 'checked' : ''} style="width:18px;height:18px">
            <span>Gamification 3.0 anzeigen (Level, XP & Serien)</span>
          </label>
        </div>
      </div>

      <div class="card">
        <h2>Konto & Passwort (${esc(boot.username || '')})</h2>
        <form id="pwChangeForm">
          <label class="field">Aktuelles Passwort
            <input type="password" id="pwCurrent" required autocomplete="current-password">
          </label>
          <label class="field" style="margin-top:8px">Neues Passwort (mind. 12 Zeichen)
            <input type="password" id="pwNew1" required minlength="12" autocomplete="new-password">
          </label>
          <label class="field" style="margin-top:8px">Neues Passwort wiederholen
            <input type="password" id="pwNew2" required minlength="12" autocomplete="new-password">
          </label>
          <p id="pwMsg" class="tiny" style="margin-top:8px"></p>
          <div class="actions-row" style="justify-content:space-between">
            <button type="submit" class="primary">Passwort ändern</button>
            <button type="button" class="danger" id="settingsLogoutBtn">Sicher abmelden</button>
          </div>
        </form>
      </div>
    </div>

    <div class="card">
      <h2>Hosting-Diagnose</h2>
      <div id="settingsCompatList"><p class="tiny">Lade Server-Status…</p></div>
    </div>
  `;

  body.querySelector('#setTheme')?.addEventListener('change', e => {
    s.v6.theme = e.target.value;
    applyTheme();
    scheduleSave({ immediate: true });
  });
  body.querySelector('#setGoal')?.addEventListener('change', e => {
    s.game.goal = Number(e.target.value);
    scheduleSave({ immediate: true });
  });
  body.querySelector('#setGameEnabled')?.addEventListener('change', e => {
    s.game.enabled = e.target.checked;
    scheduleSave({ immediate: true });
  });

  body.querySelector('#pwChangeForm')?.addEventListener('submit', async e => {
    e.preventDefault();
    const msg = body.querySelector('#pwMsg');
    const p1 = body.querySelector('#pwNew1').value;
    const p2 = body.querySelector('#pwNew2').value;
    if (p1 !== p2) {
      msg.style.color = 'var(--danger)';
      msg.textContent = 'Die neuen Passwörter stimmen nicht überein.';
      return;
    }
    try {
      const pwRes = await apiChangePassword(body.querySelector('#pwCurrent').value, p1);
      if (pwRes?.recoveryKey) await syncUpdatedRecoveryKey(pwRes.recoveryKey, pwRes.recoveryKeyVersion);
      msg.style.color = 'var(--accent)';
      msg.textContent = 'Passwort geändert. Andere Sitzungen wurden abgemeldet.';
      e.target.reset();
    } catch (err) {
      msg.style.color = 'var(--danger)';
      msg.textContent = err.message;
    }
  });

  body.querySelector('#settingsLogoutBtn')?.addEventListener('click', async () => {
    await initiateProtectedLogout();
  });

  apiGetCompat().then(res => {
    const el = body.querySelector('#settingsCompatList');
    if (!el) return;
    el.innerHTML = (res.compat?.checks || []).map(c => `
      <div class="lineitem">
        <div><b>${esc(c.name)}</b><div class="tiny">${esc(c.detail)}</div></div>
        <span class="chip ${c.status === 'ok' ? '' : c.status === 'warn' ? 'warn' : 'danger'}">${esc(c.status)}</span>
      </div>
    `).join('');
  }).catch(() => {});
}
