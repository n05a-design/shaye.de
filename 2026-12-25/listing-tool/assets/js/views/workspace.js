// Listing Desk V2.0.1 Workspace, Backups, Media Integrity, GC, v1.1 Import & Diagnostics

import {
  apiBackupPreflight,
  apiChangePassword,
  apiCommitBackupStage,
  apiCreateCheckpoint,
  apiDeleteCheckpoint,
  apiDownloadBackupJson,
  apiDownloadFullPack,
  apiListCheckpoints,
  apiListRecoveryPoints,
  apiMediaIntegrity,
  apiRestoreCheckpoint,
  apiRestoreRecoveryPoint,
  apiRunMediaGc,
  apiStageBackupFile,
  apiSystemDiagnostics,
  downloadBytes
} from '../api.js';
import { decryptBytes, encryptBytes } from '../crypto.js';
import { updateServerRecoveryKey } from '../recovery.js';
import { addHistoryEntry, ensureExportReady, notifyRender, Store } from '../state.js';
import { closeDialog, el, formatBytes, formatDateDe, openDialog, showToast } from '../ui.js';

export function openImportStageDialog(stageInfo, sourceLabel = 'Importdatei') {
  const modeSel = el('select', { id: 'imp-mode-sel' },
    stageInfo.recoveryOnly ? null : el('option', { value: 'merge', text: 'Zusammenführen (bestehende Artikel behalten, neue hinzufügen)' }),
    stageInfo.supportsReplace
      ? el('option', { value: 'replace', text: 'Vollständig ersetzen (aktuellen Arbeitsstand überschreiben)' })
      : null
  );

  openDialog(
    el('div', {},
      el('div', { class: 'eyebrow', text: 'GESCHÜTZTER IMPORT-STAGING-BEREICH' }),
      el('h2', { text: `${sourceLabel} geprüft` }),
      el('div', { class: 'notice ok', style: 'margin:10px 0' },
        el('div', { text: `Format: ${stageInfo.sourceFormat} · ${stageInfo.importedArticles} Artikel · ${stageInfo.importedMedia} Mediendateien` }),
        el('div', { text: `Neu: ${stageInfo.newArticles} · Überschneidende IDs: ${stageInfo.overlappingIds} · Aktuell auf Server: ${stageInfo.currentArticles} Artikel` })
      ),
      stageInfo.previewTitles?.length ? el('div', { style: 'margin:10px 0' },
        el('strong', { style: 'font-size:12.5px', text: 'Vorschau enthaltener Artikel:' }),
        el('ul', { style: 'margin:6px 0 0 18px;padding:0' },
          ...stageInfo.previewTitles.map(t => el('li', { class: 'tiny', text: t }))
        )
      ) : null,
      stageInfo.recoveryOnly
        ? el('p', { class: 'notice warn', text: 'Dieses geprüfte Komplett-Backup ersetzt den beschädigten Arbeitsstand. Sichere den privaten Serverordner vor der Übernahme separat.' })
        : el('label', { class: 'field', style: 'margin:12px 0' }, 'Import-Verfahren', modeSel),
      el('div', { class: 'actions-row', style: 'justify-content:flex-end' },
        el('button', { type: 'button', text: 'Abbrechen', onclick: closeDialog }),
        el('button', {
          type: 'button',
          class: 'primary',
          id: 'imp-commit-btn',
          text: 'Jetzt übernehmen →',
          onclick: async e => {
            const button = e.currentTarget;
            button.disabled = true;
            try {
              if (!stageInfo.recoveryOnly) {
                const current = await ensureExportReady('pre-import-commit');
                if (current.revision !== stageInfo.baseRevision) {
                  throw new Error('Der Arbeitsstand hat sich geändert. Bitte Importdatei erneut prüfen.');
                }
              }
              const mode = stageInfo.recoveryOnly ? 'replace' : modeSel.value;
              const res = await apiCommitBackupStage(stageInfo.stageId, mode);
              if (stageInfo.recoveryOnly) {
                window.location.reload();
                return;
              }
              Store.state = res.state;
              Store.serverRevision = Number(res.revision);
              Store.lastSyncedAt = res.updated || '';
              Store.dirty = false;
              Store.conflictActive = false;
              Store.activeArticleId = Store.state.articles?.[0]?.id || '';
              closeDialog();
              notifyRender();
              showToast(`Import abgeschlossen (${Store.state.articles?.length || 0} Artikel gesamt).`);
            } catch (err) {
              showToast(err.message, { error: true });
            } finally {
              button.disabled = false;
            }
          }
        })
      )
    )
  );
}

export async function handleBackupFileSelection(file, { recoveryOnly = false } = {}) {
  if (!file) return;
  try {
    if (!recoveryOnly) await ensureExportReady('pre-import-stage');
    let fileToStage = file;
    if (file.name.toLowerCase().endsWith('.enc')) {
      if (file.size > 140 * 1024 * 1024) throw new Error('Verschlüsseltes Backup zu groß für den Browser.');
      const txt = await file.text();
      const env = JSON.parse(txt);
      const pw = window.prompt('Passwort zum Entschlüsseln des Backups eingeben (mind. 12 Zeichen):');
      if (!pw) return;
      const plainBytes = await decryptBytes(env, pw);
      const innerName = file.name.replace(/\.enc$/i, '') || 'backup.listingpack';
      fileToStage = new File([plainBytes], innerName, { type: 'application/octet-stream' });
    }
    showToast('Prüfe Importdatei im Staging…');
    const stageInfo = await apiStageBackupFile(fileToStage);
    if (recoveryOnly && !stageInfo.recoveryOnly) {
      throw new Error('Der Serverstand ist wieder verfügbar. Bitte Seite neu laden und Import erneut prüfen.');
    }
    openImportStageDialog(stageInfo, file.name);
  } catch (err) {
    showToast(`Import fehlgeschlagen: ${err.message}`, { error: true });
  }
}

export function renderWorkspace(container) {
  const hero = el('div', { class: 'hero-card' },
    el('div', { class: 'eyebrow', text: 'SICHERUNG, INTEGRITÄT & SERVER-DIAGNOSE' }),
    el('h1', { text: 'Backups, Wiederherstellung & Konto' }),
    el('p', { class: 'muted', text: 'Lade vollständige Archive inkl. aller Fotos und privater Belege herunter, prüfe SHA-256-Integrität, importiere v1.1-JSONs oder verwalte Wiederherstellungspunkte.' })
  );

  const preflightBox = el('div', { class: 'notice', text: 'Lade Speicher- und Archivstatus…' });
  const integrityBox = el('div', { class: 'notice', style: 'margin-top:8px', text: 'Prüfe Medienintegrität…' });
  const recoveryHost = el('div', { style: 'display:grid;gap:8px' });
  const cpHost = el('div', { style: 'display:grid;gap:8px' });
  const diagHost = el('div', { style: 'display:grid;gap:8px' });

  const fileImp = el('input', { type: 'file', id: 'ws-import-file', accept: '.listingpack,.zip,.json,.enc,application/json', hidden: 'true' });
  fileImp.addEventListener('change', async e => {
    const f = e.target.files?.[0];
    fileImp.value = '';
    if (f) await handleBackupFileSelection(f);
  });

  const encPwInp = el('input', { type: 'password', id: 'ws-enc-pass', placeholder: 'Backup-Passwort (mind. 12 Zeichen)', style: 'max-width:260px' });

  const backupCard = el('div', { class: 'section-card', style: 'margin-bottom:16px' },
    el('h2', { text: 'Vollständige Datensicherung & Migration' }),
    preflightBox,
    integrityBox,
    el('div', { class: 'actions-row', style: 'margin-top:12px' },
      el('button', {
        type: 'button',
        class: 'primary',
        id: 'ws-dl-pack',
        'data-export-barrier': '1',
        text: 'Komplett-Backup (.listingpack · inkl. Fotos & Belege)',
        onclick: async () => {
          try {
            await ensureExportReady('full-pack-export');
            const bytes = await apiDownloadFullPack();
            downloadBytes(bytes, `listing-desk-v2-komplett-${new Date().toISOString().slice(0, 10)}.listingpack`, 'application/zip');
            showToast('Komplett-Backup heruntergeladen.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      }),
      el('button', {
        type: 'button',
        id: 'ws-dl-json',
        'data-export-barrier': '1',
        text: 'Nur Metadaten (.json)',
        onclick: async () => {
          try {
            await ensureExportReady('json-export');
            const bytes = await apiDownloadBackupJson();
            downloadBytes(bytes, `listing-desk-v2-metadaten-${new Date().toISOString().slice(0, 10)}.json`, 'application/json');
            showToast('JSON-Sicherung heruntergeladen.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      }),
      el('button', {
        type: 'button',
        class: 'soft',
        id: 'ws-open-import',
        text: 'Backup oder v1.1-JSON importieren…',
        onclick: () => fileImp.click()
      }),
      el('button', {
        type: 'button',
        class: 'sm',
        id: 'ws-media-gc',
        text: 'Unreferenzierte Altmedien bereinigen',
        onclick: async () => {
          try {
            const res = await apiRunMediaGc();
            showToast(`Medienbereinigung: ${res.removed} entfernt, ${res.retainedReferenced} referenziert, ${res.retainedGrace} in Schutzfrist.`);
            loadDynamicSections();
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      }),
      fileImp
    ),
    el('div', { class: 'actions-row', style: 'margin-top:12px;padding-top:12px;border-top:1px solid var(--line)' },
      encPwInp,
      el('button', {
        type: 'button',
        id: 'ws-dl-enc',
        'data-export-barrier': '1',
        text: 'Verschlüsseltes Komplett-Backup (.listingpack.enc)',
        onclick: async () => {
          const pw = encPwInp.value;
          if (pw.length < 12) {
            showToast('Bitte mindestens 12 Zeichen als Backup-Passwort eingeben.', { error: true });
            return;
          }
          try {
            await ensureExportReady('enc-pack-export');
            const pf = await apiBackupPreflight();
            if (!pf.ok || !pf.browserEncryptSupported) throw new Error('Backup zu groß oder nicht vollständig. Bitte Preflight prüfen und ggf. unverschlüsseltes Backup nutzen.');
            const bytes = await apiDownloadFullPack();
            if (bytes.byteLength > 96 * 1024 * 1024) throw new Error('Backup überschreitet das Browser-Verschlüsselungslimit.');
            const env = await encryptBytes(bytes, pw, 'listing-desk-v2-encrypted');
            downloadBytes(JSON.stringify(env, null, 2), `listing-desk-v2-${new Date().toISOString().slice(0, 10)}.listingpack.enc`, 'application/json');
            encPwInp.value = '';
            showToast('Verschlüsseltes Backup (.enc) erstellt.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      })
    )
  );

  const cpLabelInp = el('input', { type: 'text', id: 'ws-cp-label', placeholder: 'Bezeichnung (z. B. Vor eBay-Wochenende)', style: 'max-width:260px' });
  const cpCard = el('div', { class: 'section-card', style: 'margin-bottom:16px' },
    el('h2', { text: 'Manuelle Meilensteine & Automatische Sicherungspunkte' }),
    el('div', { class: 'actions-row', style: 'margin-bottom:12px' },
      cpLabelInp,
      el('button', {
        type: 'button',
        class: 'soft',
        id: 'ws-cp-create',
        text: '+ Meilenstein sichern',
        onclick: async () => {
          try {
            await ensureExportReady('create-checkpoint');
            await apiCreateCheckpoint(cpLabelInp.value.trim());
            cpLabelInp.value = '';
            loadDynamicSections();
            showToast('Meilenstein auf dem Server gespeichert.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      })
    ),
    el('h3', { text: 'Meilensteine' }),
    cpHost,
    el('h3', { style: 'margin-top:14px', text: 'Automatische Recovery-Points (letzte 15 Stände)' }),
    recoveryHost
  );

  const curPw = el('input', { type: 'password', id: 'pw-cur', placeholder: 'Aktuelles Passwort', autocomplete: 'current-password' });
  const newPw = el('input', { type: 'password', id: 'pw-new', placeholder: 'Neues Passwort (mind. 12 Zeichen)', autocomplete: 'new-password' });
  const secCard = el('div', { class: 'section-card', style: 'margin-bottom:16px' },
    el('h2', { text: 'Konto & Passwort ändern' }),
    el('p', { class: 'muted', text: 'Beim Passwortwechsel werden alle anderen offenen Sitzungen sofort ungültig und der Recovery-Schlüssel rotiert.' }),
    el('div', { class: 'fields-grid' },
      el('div', { class: 'field' }, el('label', { for: 'pw-cur', text: 'Aktuelles Passwort' }), curPw),
      el('div', { class: 'field' }, el('label', { for: 'pw-new', text: 'Neues Passwort' }), newPw)
    ),
    el('div', { class: 'actions-row', style: 'margin-top:10px' },
      el('button', {
        type: 'button',
        class: 'primary',
        id: 'pw-save-btn',
        text: 'Passwort aktualisieren',
        onclick: async () => {
          try {
            await ensureExportReady('pre-password-change');
            const result = await apiChangePassword(curPw.value, newPw.value);
            await updateServerRecoveryKey(result.recoveryKey, result.recoveryKeyVersion);
            curPw.value = '';
            newPw.value = '';
            addHistoryEntry('password_change', '', 'Passwort aktualisiert');
            showToast('Passwort geändert. Andere Sitzungen wurden abgemeldet.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      })
    )
  );

  let lastDiagnostics = null;
  const qualReportBtn = el('button', {
    type: 'button',
    class: 'sm soft',
    id: 'ws-dl-qual-report',
    text: 'Qualifikationsbericht (.json) exportieren',
    onclick: () => {
      if (!lastDiagnostics) {
        showToast('Diagnosedaten noch nicht geladen.', { error: true });
        return;
      }
      const report = {
        reportType: 'listing-desk-hosting-qualification',
        generatedAt: new Date().toISOString(),
        appVersion: lastDiagnostics.version || globalThis.__LD2_BOOT__?.version,
        schemaVersion: lastDiagnostics.schemaVersion || 2,
        serverDiagnostics: {
          version: lastDiagnostics.version,
          schemaVersion: lastDiagnostics.schemaVersion,
          phpVersion: lastDiagnostics.phpVersion || lastDiagnostics.compat?.phpVersion || '',
          phpSapi: lastDiagnostics.phpSapi || '',
          serverSoftware: lastDiagnostics.serverSoftware || '',
          setupLocked: Boolean(lastDiagnostics.setupLocked),
          https: Boolean(lastDiagnostics.https ?? lastDiagnostics.compat?.https),
          compatCriticalPassed: Boolean(lastDiagnostics.compat?.criticalPassed),
          compatWarnings: lastDiagnostics.compat?.warnings || [],
          compatChecks: lastDiagnostics.compat?.checks || [],
          limits: lastDiagnostics.compat?.limits || {},
          disk: lastDiagnostics.disk || {},
          mediaIntegrity: lastDiagnostics.mediaIntegrity || null,
          preflight: lastDiagnostics.preflight || null
        },
        clientEnvironment: {
          userAgent: navigator.userAgent || '',
          language: navigator.language || '',
          viewportWidth: window.innerWidth,
          viewportHeight: window.innerHeight,
          webCrypto: Boolean(window.crypto?.subtle),
          indexedDb: Boolean(window.indexedDB)
        }
      };
      const bytes = new TextEncoder().encode(JSON.stringify(report, null, 2) + '\n');
      downloadBytes(bytes, `listing-desk-qualifikationsbericht-${new Date().toISOString().slice(0, 10)}.json`, 'application/json');
      showToast('Qualifikationsbericht (.json) exportiert.');
    }
  });

  const diagCard = el('div', { class: 'section-card' },
    el('h2', { text: 'Alfahosting-Diagnose & Speicherplatz' }),
    el('div', { class: 'actions-row', style: 'margin-bottom:10px' }, qualReportBtn),
    diagHost
  );

  async function loadDynamicSections() {
    try {
      const pf = await apiBackupPreflight();
      preflightBox.className = `notice ${pf.ok ? 'ok' : 'danger'}`;
      preflightBox.textContent = pf.ok
        ? `Preflight OK: ${pf.articleCount} Artikel · ${pf.mediaCount} Mediendateien · Geschätztes Archiv: ${formatBytes(pf.estimatedBytes)} · Freier Speicher: ${pf.freeDiskBytes != null ? formatBytes(pf.freeDiskBytes) : 'unbekannt'}`
        : `Preflight blockiert: ${(pf.blockingReasons || []).join(' | ')}`;
    } catch (err) {
      preflightBox.className = 'notice danger';
      preflightBox.textContent = err.message;
    }

    try {
      const integ = await apiMediaIntegrity();
      integrityBox.className = `notice ${integ.ok ? 'ok' : 'danger'}`;
      integrityBox.textContent = integ.ok
        ? `Medienintegrität verifiziert: ${integ.verifiedCount}/${integ.totalReferenced} referenzierte Dateien (inkl. Recovery Points & Checkpoints) SHA-256-intakt.`
        : `Integritätsfehler: Fehlend=${integ.missing?.length || 0}, Prüfsummen=${integ.hashMismatch?.length || 0}, Rollen=${integ.roleMismatch?.length || 0}`;
    } catch (err) {
      integrityBox.className = 'notice danger';
      integrityBox.textContent = err.message;
    }

    try {
      const cps = await apiListCheckpoints();
      cpHost.replaceChildren();
      if (!cps.items?.length) {
        cpHost.append(el('div', { class: 'tiny', text: 'Noch keine manuellen Meilensteine angelegt.' }));
      } else {
        for (const c of cps.items) {
          cpHost.append(
            el('div', { class: 'actions-row', style: 'justify-content:space-between;padding:8px;border:1px solid var(--line);border-radius:8px' },
              el('div', {},
                el('strong', { text: c.label }),
                el('div', { class: 'tiny', text: `${formatDateDe(c.createdAt)} · ${c.articleCount} Artikel · ${formatBytes(c.bytes)}` })
              ),
              el('div', { class: 'actions-row' },
                el('button', {
                  type: 'button',
                  class: 'xs soft',
                  text: 'Wiederherstellen',
                  onclick: async () => {
                    if (!window.confirm(`Meilenstein „${c.label}“ wiederherstellen?`)) return;
                    try {
                      if (Store.dirty || Store.saving || Store.activeUploads > 0 || Store.conflictActive) {
                        throw new Error('Bitte Änderungen synchronisieren und Konflikte lösen, bevor du den Stand wiederherstellst.');
                      }
                      const res = await apiRestoreCheckpoint(c.id, Store.serverRevision);
                      Store.state = res.state;
                      Store.serverRevision = Number(res.revision);
                      Store.dirty = false;
                      Store.conflictActive = false;
                      notifyRender();
                      showToast('Meilenstein wiederhergestellt.');
                    } catch (err) {
                      showToast(err.message, { error: true });
                    }
                  }
                }),
                el('button', {
                  type: 'button',
                  class: 'xs danger',
                  text: 'Löschen',
                  onclick: async () => {
                    await apiDeleteCheckpoint(c.id);
                    loadDynamicSections();
                  }
                })
              )
            )
          );
        }
      }
    } catch { /* ignore */ }

    try {
      const recs = await apiListRecoveryPoints();
      recoveryHost.replaceChildren();
      if (!recs.items?.length) {
        recoveryHost.append(el('div', { class: 'tiny', text: 'Noch keine automatischen Wiederherstellungspunkte vorhanden.' }));
      } else {
        for (const r of recs.items.slice(0, 6)) {
          recoveryHost.append(
            el('div', { class: 'actions-row', style: 'justify-content:space-between;padding:7px 9px;border:1px solid var(--line);border-radius:8px' },
              el('div', { class: 'tiny', text: `Rev. ${r.revision} (${r.reason}) · ${r.articleCount} Artikel · ${formatDateDe(r.createdAt)}` }),
              el('button', {
                type: 'button',
                class: 'xs',
                text: 'Laden',
                onclick: async () => {
                  if (!window.confirm(`Stand Rev. ${r.revision} wiederherstellen?`)) return;
                  try {
                    if (Store.dirty || Store.saving || Store.activeUploads > 0 || Store.conflictActive) {
                      throw new Error('Bitte Änderungen synchronisieren und Konflikte lösen, bevor du den Stand wiederherstellst.');
                    }
                    const res = await apiRestoreRecoveryPoint(r.id, Store.serverRevision);
                    Store.state = res.state;
                    Store.serverRevision = Number(res.revision);
                    Store.dirty = false;
                    Store.conflictActive = false;
                    notifyRender();
                    showToast(`Stand Rev. ${r.revision} wiederhergestellt.`);
                  } catch (err) {
                    showToast(err.message, { error: true });
                  }
                }
              })
            )
          );
        }
      }
    } catch { /* ignore */ }

    try {
      const d = await apiSystemDiagnostics();
      lastDiagnostics = d;
      diagHost.replaceChildren(
        el('div', { class: 'tiny', text: `Version ${d.version} · Schema ${d.schemaVersion} · PHP ${d.phpVersion || d.compat?.phpVersion || '?'} (${d.phpSapi || 'sapi'}) · HTTPS: ${d.https ? 'Ja' : 'Nein (Lokal)'} · Setup gesperrt: ${d.setupLocked ? 'Ja' : 'Nein'}` }),
        el('div', { class: 'tiny', text: `Speicherpfad: ${d.dataDir} · State: ${formatBytes(d.disk.stateBytes)} · Medien (${d.disk.mediaFileCount} Dateien): ${formatBytes(d.disk.mediaBytes)}` }),
        ...(d.compat?.checks || []).map(chk =>
          el('div', { class: `notice ${chk.status === 'ok' ? 'ok' : (chk.status === 'warn' ? 'warn' : 'danger')}`, text: `${chk.name}: ${chk.detail}` })
        )
      );
    } catch (err) {
      lastDiagnostics = null;
      diagHost.replaceChildren(el('div', { class: 'notice danger', text: err.message }));
    }
  }

  loadDynamicSections();
  container.append(hero, backupCard, cpCard, secCard, diagCard);
}
