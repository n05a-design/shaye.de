// Area 02 Collect:
// - Visuelle Asset-Bibliothek (Drag & Drop Image/PDF/Video import, thumbnails, SHA-256 duplicate check,
//   batch edit, Lightbox Inspector, Before/After comparison slider, 254-type checklist)
// - Projekte (5-Step Wizard: usable after Step 1, progressive depth up to 48 V6 fields + scoring)
// - Timeline & Stationen

import { apiCreateCheckpoint } from '../api.js';
import { renderContextualBackupBar } from '../backup-menu.js';
import { esc } from '../exporters.js';
import {
  formatBytes,
  getMediaDisplayUrls,
  guessCollection,
  prepareAndUploadMedia,
  removeMediaData,
  updateCustomPdfThumbnail
} from '../media.js';
import { PRIORITIES, STATUSES } from '../migration.js';
import {
  navigate,
  nextRegisterId,
  nextSeqId,
  recordUndo,
  scheduleSave,
  Store,
  updateResumeState
} from '../state.js';
import { closeModal, confirmDialog, openReferencePicker, showModal, showToast } from '../ui.js';

const SUB_TABS = [
  ['assets', 'Visuelle Bibliothek'],
  ['projects', 'Projekte (5-Schritt-Wizard)'],
  ['timeline', 'Timeline & Stationen']
];

const RIGHTS_OPTS = ['Ungeklärt', 'Intern', 'Vertraulich', 'Öffentlich freigegeben', 'Gesperrt'];

export function renderCollect(container, subTab = 'assets') {
  const activeTab = SUB_TABS.some(([id]) => id === subTab) ? subTab : 'assets';
  container.innerHTML = `
    <div class="eyebrow">02 COLLECT · ARBEITSPROBEN & PROJEKTE</div>
    <h1>Sammle deine Arbeiten und Geschichten.</h1>
    <div class="subnav" role="navigation" aria-label="Collect Bereiche">
      ${SUB_TABS.map(([id, label]) => `
        <button data-sub="${id}" ${activeTab === id ? 'aria-current="page"' : ''}>${esc(label)}</button>
      `).join('')}
    </div>
    <div id="collect-body"></div>
  `;

  container.querySelectorAll('.subnav button').forEach(btn => {
    btn.addEventListener('click', () => {
      Store.route.sub = btn.dataset.sub;
      renderCollect(container, btn.dataset.sub);
    });
  });

  const body = container.querySelector('#collect-body');
  if (activeTab === 'assets') renderAssetsView(body);
  else if (activeTab === 'projects') renderProjectsView(body);
  else renderTimelineView(body);
}

async function handleMediaUploadFiles(files, { projectId = '', onDone, progressEl = null } = {}) {
  const s = Store.state;
  let added = 0;
  let dupes = 0;

  for (let idx = 0; idx < files.length; idx++) {
    const file = files[idx];
    const id = nextSeqId('AST', (s.v7.mediaAssets || []).map(a => a.id));
    if (progressEl) {
      progressEl.hidden = false;
      progressEl.textContent = `Lade hoch (${idx + 1}/${files.length}): ${file.name} (0 %)`;
    }
    try {
      const processed = await prepareAndUploadMedia({
        id,
        file,
        existingAssets: s.v7.mediaAssets || [],
        onProgress: pct => {
          if (progressEl) progressEl.textContent = `Lade hoch (${idx + 1}/${files.length}): ${file.name} (${pct} %)`;
        }
      });
      if (processed.duplicate) {
        dupes++;
        if (projectId) {
          const meta = (s.v7.projectMeta[projectId] ??= { assetIds: [], coverAssetId: '', beforeAfterPairs: [], wizardStep: 1 });
          if (!meta.assetIds.includes(processed.duplicate.id)) meta.assetIds.push(processed.duplicate.id);
        }
        showToast(`Duplikat erkannt: „${file.name}“ entspricht ${processed.duplicate.id}`, { type: 'warn' });
        continue;
      }

      const title = file.name.replace(/\.[^.]+$/, '').replace(/[_-]+/g, ' ');
      const collection = guessCollection(file.name);
      const asset = {
        id,
        filename: file.name,
        title,
        kind: processed.kind,
        mime: processed.mime,
        size: processed.size,
        width: processed.width,
        height: processed.height,
        hash: processed.hash,
        collection,
        rights: 'Ungeklärt',
        rating: 0,
        favorite: false,
        hasCustomThumb: false,
        tags: [],
        projectId: projectId || '',
        ownShare: '',
        sourcePath: '',
        note: '',
        created: new Date().toISOString()
      };
      s.v7.mediaAssets.unshift(asset);

      if (projectId) {
        const meta = (s.v7.projectMeta[projectId] ??= { assetIds: [], coverAssetId: '', beforeAfterPairs: [], wizardStep: 1 });
        meta.assetIds.push(id);
        if (!meta.coverAssetId && processed.kind === 'image') meta.coverAssetId = id;
      }
      added++;
    } catch (err) {
      showToast(`Upload fehlgeschlagen (${file.name}): ${err.message}`, { type: 'warn' });
    }
  }
  if (progressEl) progressEl.hidden = true;

  if (added > 0 || dupes > 0) {
    await scheduleSave({ immediate: true });
    if (added > 0) showToast(`${added} Arbeitsprobe(n) auf Server gespeichert`);
  }
  onDone?.();
}

function hydrateThumbnails(rootEl, assets) {
  assets.forEach(async a => {
    const urls = await getMediaDisplayUrls(a);
    const slot = rootEl.querySelector(`[data-thumb-slot="${CSS.escape(a.id)}"]`);
    if (!slot) return;
    if (urls.thumbUrl) {
      slot.innerHTML = `<img src="${urls.thumbUrl}" alt="${esc(a.title)}" loading="lazy">`;
    } else if (a.kind === 'pdf') {
      slot.innerHTML = `<div style="text-align:center;padding:12px"><div style="font-size:28px;font-weight:750;color:var(--accent)">PDF</div><div class="tiny">${esc(formatBytes(a.size))}</div></div>`;
    } else if (a.kind === 'video') {
      slot.innerHTML = `<div style="text-align:center;padding:12px"><div style="font-size:28px;font-weight:750;color:var(--accent)">▶ VIDEO</div><div class="tiny">${esc(formatBytes(a.size))}</div></div>`;
    }
  });
}

function renderAssetsView(body) {
  const s = Store.state;
  const ui = Store.ui;
  const allAssets = s.v7.mediaAssets || [];
  const collections = s.v7.collections || [];
  const projects = [...(s.records['Berufliche Projekte'] || []), ...(s.records['Unabhängige Projekte'] || [])];

  const qLower = ui.assetQuery.trim().toLowerCase();
  const filtered = allAssets.filter(a => {
    if (ui.assetCollection !== 'Alle' && a.collection !== ui.assetCollection) return false;
    if (ui.assetRightsFilter !== 'Alle' && a.rights !== ui.assetRightsFilter) return false;
    if (ui.assetFavoritesOnly && !a.favorite) return false;
    if (qLower && !`${a.id} ${a.title} ${a.filename} ${a.collection} ${(a.tags || []).join(' ')}`.toLowerCase().includes(qLower)) return false;
    return true;
  });

  const selCount = ui.selectedAssetIds.size;

  body.innerHTML = `
    <div class="dropzone" id="assetDropzone">
      <div class="eyebrow">BILDER · SCREENSHOTS · PDFS · VIDEOS</div>
      <h2 style="margin:6px 0">Arbeitsproben hier ablegen oder auswählen</h2>
      <p class="muted">PNG, JPG, WebP, SVG, PDF, MP4/WebM · Automatische Thumbnails & Duplikat-Prüfung per SHA-256</p>
      <div class="actions-row" style="justify-content:center">
        <button type="button" class="primary" id="assetPickFiles">Dateien auswählen…</button>
        <input type="file" id="assetFileInput" multiple accept="image/*,application/pdf,video/mp4,video/webm,video/quicktime" hidden>
      </div>
      <div id="assetUploadProgress" class="tiny" style="margin-top:8px;font-weight:600;color:var(--accent)" hidden></div>
    </div>

    <div class="subnav" style="margin-top:0">
      <button type="button" data-col-filter="Alle" ${ui.assetCollection === 'Alle' ? 'aria-current="page"' : ''}>Alle (${allAssets.length})</button>
      ${collections.map(c => {
        const count = allAssets.filter(a => a.collection === c).length;
        return `<button type="button" data-col-filter="${esc(c)}" ${ui.assetCollection === c ? 'aria-current="page"' : ''}>${esc(c)} (${count})</button>`;
      }).join('')}
      <button type="button" id="addCustomCollection">+ Sammlung</button>
    </div>

    <div class="toolbar">
      <label class="field" style="flex:1;min-width:190px">Suchen
        <input type="search" id="assetSearchInput" value="${esc(ui.assetQuery)}" placeholder="Titel, Tag, ID, Dateiname…">
      </label>
      <label class="field">Rechtestatus
        <select id="assetRightsFilter">
          <option value="Alle">Alle Rechte</option>
          ${RIGHTS_OPTS.map(r => `<option value="${esc(r)}" ${ui.assetRightsFilter === r ? 'selected' : ''}>${esc(r)}</option>`).join('')}
        </select>
      </label>
      <button type="button" id="assetFavFilter" class="${ui.assetFavoritesOnly ? 'primary' : ''}">★ Favoriten</button>
      <button type="button" id="assetViewToggle">${ui.assetViewMode === 'grid' ? 'Listenansicht' : 'Galerieansicht'}</button>
    </div>

    ${selCount > 0 ? `
      <div class="card" style="background:var(--accent-soft);border-color:var(--accent)">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
          <b>${selCount} Arbeitsprobe(n) ausgewählt</b>
          <div class="actions-row" style="margin:0">
            <select id="batchCollection" style="padding:6px 8px;border-radius:8px;border:1px solid var(--line-strong)">
              <option value="">Sammlung zuweisen…</option>
              ${collections.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('')}
            </select>
            <select id="batchRights" style="padding:6px 8px;border-radius:8px;border:1px solid var(--line-strong)">
              <option value="">Rechte setzen…</option>
              ${RIGHTS_OPTS.map(r => `<option value="${esc(r)}">${esc(r)}</option>`).join('')}
            </select>
            <button type="button" class="sm danger" id="batchDelete">Ausgewählte löschen</button>
            <button type="button" class="sm" id="batchClear">Auswahl aufheben</button>
          </div>
        </div>
      </div>
    ` : ''}

    ${filtered.length ? (ui.assetViewMode === 'grid' ? `
      <div class="asset-grid" id="assetGallery">
        ${filtered.map(a => {
          const isSel = ui.selectedAssetIds.has(a.id);
          const prj = projects.find(p => p.id === a.projectId);
          return `
            <article class="asset-card ${isSel ? 'selected' : ''}">
              <input type="checkbox" class="asset-select-box" data-asset-check="${esc(a.id)}" ${isSel ? 'checked' : ''} aria-label="${esc(a.title)} auswählen">
              <button type="button" class="asset-fav-badge" data-asset-fav="${esc(a.id)}" aria-label="Favorit umschalten">${a.favorite ? '★' : '☆'}</button>
              <div class="asset-thumb" data-asset-open="${esc(a.id)}" data-thumb-slot="${esc(a.id)}">
                <span class="tiny">Lade Vorschau…</span>
              </div>
              <div class="asset-body">
                <div style="display:flex;justify-content:space-between;gap:4px;align-items:center">
                  <span class="qid">${esc(a.id)}</span>
                  <span class="chip ${a.rights === 'Öffentlich freigegeben' ? '' : a.rights === 'Gesperrt' ? 'danger' : 'neutral'}">${esc(a.rights)}</span>
                </div>
                <b style="font-size:14px;cursor:pointer" data-asset-open="${esc(a.id)}">${esc(a.title)}</b>
                <div class="tiny">${esc(a.collection)}${prj ? ` · ${esc(prj.data?.Projektname || prj.id)}` : ''}</div>
              </div>
            </article>
          `;
        }).join('')}
      </div>
    ` : `
      <div class="card tablewrap">
        <table class="v7table">
          <thead><tr><th></th><th>ID</th><th>Titel</th><th>Typ</th><th>Sammlung</th><th>Rechte</th><th>Aktion</th></tr></thead>
          <tbody>
            ${filtered.map(a => `
              <tr>
                <td><input type="checkbox" data-asset-check="${esc(a.id)}" ${ui.selectedAssetIds.has(a.id) ? 'checked' : ''}></td>
                <td class="qid">${esc(a.id)}</td>
                <td><b>${esc(a.title)}</b><div class="tiny">${esc(a.filename)} · ${esc(formatBytes(a.size))}</div></td>
                <td>${esc(a.kind)}</td>
                <td>${esc(a.collection)}</td>
                <td><span class="chip ${a.rights === 'Öffentlich freigegeben' ? '' : a.rights === 'Gesperrt' ? 'danger' : 'neutral'}">${esc(a.rights)}</span></td>
                <td><button type="button" class="sm" data-asset-open="${esc(a.id)}">Inspektor</button></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `) : `
      <div class="empty-state">
        Noch keine visuellen Arbeitsproben in dieser Ansicht. Ziehe einfach Screenshots, PDFs oder Design-Exporte auf die Fläche oben.
      </div>
    `}

    <details class="card" style="margin-top:18px">
      <summary style="cursor:pointer;font-weight:650">Arbeitsproben-Checkliste (${Store.catalog.assets.length + (s.customAssets || []).length} Katalogtypen aus V1–V6)</summary>
      <p class="tiny" style="margin-top:8px">Nutze diese Prüfliste, um systematisch nach fehlenden Arbeitsproben zu suchen.</p>
      <div style="max-height:360px;overflow-y:auto;margin-top:10px">
        ${[...Store.catalog.assets, ...(s.customAssets || [])].slice(0, 120).map(catItem => {
          const v = s.catalog[catItem.id] || {};
          return `
            <div class="lineitem">
              <div>
                <span class="qid">${esc(catItem.id)}</span> <span class="chip neutral">${esc(catItem.group)}</span>
                <div style="font-size:13.5px"><b>${esc(catItem.title)}</b></div>
              </div>
              <select data-cat-status="${esc(catItem.id)}" style="padding:6px;border-radius:8px;border:1px solid var(--line-strong)">
                ${['Nicht begonnen', 'Zu suchen', 'Gefunden (ungeprüft)', 'Inventarisiert', 'Nicht verfügbar', 'Nicht anwendbar', 'Gesperrt'].map(st => `
                  <option value="${esc(st)}" ${(v.status || 'Nicht begonnen') === st ? 'selected' : ''}>${esc(st)}</option>
                `).join('')}
              </select>
            </div>
          `;
        }).join('')}
      </div>
    </details>
  `;

  hydrateThumbnails(body, filtered);

  if (ui.selectedAssetId) {
    const target = allAssets.find(x => x.id === ui.selectedAssetId);
    ui.selectedAssetId = '';
    if (target) openAssetInspector(target, () => renderAssetsView(body));
  }

  // Dropzone events
  const dz = body.querySelector('#assetDropzone');
  const fileInp = body.querySelector('#assetFileInput');
  const progEl = body.querySelector('#assetUploadProgress');
  body.querySelector('#assetPickFiles')?.addEventListener('click', () => fileInp.click());
  fileInp?.addEventListener('change', async e => {
    if (e.target.files?.length) {
      await handleMediaUploadFiles([...e.target.files], { progressEl: progEl, onDone: () => renderAssetsView(body) });
      e.target.value = '';
    }
  });
  dz?.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('drag'); });
  dz?.addEventListener('dragleave', () => dz.classList.remove('drag'));
  dz?.addEventListener('drop', async e => {
    e.preventDefault();
    dz.classList.remove('drag');
    const files = [...(e.dataTransfer?.files || [])];
    if (files.length) await handleMediaUploadFiles(files, { progressEl: progEl, onDone: () => renderAssetsView(body) });
  });

  // Collection & filters
  body.querySelectorAll('[data-col-filter]').forEach(btn => {
    btn.addEventListener('click', () => { ui.assetCollection = btn.dataset.colFilter; renderAssetsView(body); });
  });
  body.querySelector('#addCustomCollection')?.addEventListener('click', () => {
    const dlg = showModal({
      eyebrow: 'NEUE SAMMLUNG',
      title: 'Eigene Kategorie anlegen',
      bodyHtml: `<label class="field">Name<input type="text" id="newColName" placeholder="z. B. Packaging, Messestand…"></label>`,
      actions: [
        { label: 'Abbrechen', onClick: () => closeModal() },
        {
          label: 'Anlegen',
          variant: 'primary',
          onClick: () => {
            const name = dlg.querySelector('#newColName').value.trim();
            if (name && !collections.includes(name)) {
              collections.push(name);
              scheduleSave({ immediate: true });
            }
            closeModal();
            renderAssetsView(body);
          }
        }
      ]
    });
    dlg.querySelector('#newColName')?.focus();
  });

  let searchTimer = null;
  body.querySelector('#assetSearchInput')?.addEventListener('input', e => {
    const pos = e.target.selectionStart;
    ui.assetQuery = e.target.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      renderAssetsView(body);
      const next = body.querySelector('#assetSearchInput');
      if (next) { next.focus(); next.setSelectionRange(pos, pos); }
    }, 150);
  });

  body.querySelector('#assetRightsFilter')?.addEventListener('change', e => { ui.assetRightsFilter = e.target.value; renderAssetsView(body); });
  body.querySelector('#assetFavFilter')?.addEventListener('click', () => { ui.assetFavoritesOnly = !ui.assetFavoritesOnly; renderAssetsView(body); });
  body.querySelector('#assetViewToggle')?.addEventListener('click', () => { ui.assetViewMode = ui.assetViewMode === 'grid' ? 'list' : 'grid'; renderAssetsView(body); });

  // Multi-select & Batch actions
  body.querySelectorAll('[data-asset-check]').forEach(cb => {
    cb.addEventListener('change', () => {
      if (cb.checked) ui.selectedAssetIds.add(cb.dataset.assetCheck);
      else ui.selectedAssetIds.delete(cb.dataset.assetCheck);
      renderAssetsView(body);
    });
  });

  body.querySelectorAll('[data-asset-fav]').forEach(btn => {
    btn.addEventListener('click', e => {
      e.stopPropagation();
      const asset = allAssets.find(x => x.id === btn.dataset.assetFav);
      if (asset) { asset.favorite = !asset.favorite; scheduleSave({ immediate: true }); renderAssetsView(body); }
    });
  });

  body.querySelectorAll('[data-asset-open]').forEach(el => {
    el.addEventListener('click', () => {
      const asset = allAssets.find(x => x.id === el.dataset.assetOpen);
      if (asset) openAssetInspector(asset, () => renderAssetsView(body));
    });
  });

  body.querySelector('#batchCollection')?.addEventListener('change', e => {
    if (!e.target.value) return;
    allAssets.filter(a => ui.selectedAssetIds.has(a.id)).forEach(a => { a.collection = e.target.value; });
    scheduleSave({ immediate: true });
    showToast(`Sammlung für ${ui.selectedAssetIds.size} Dateien geändert`);
    renderAssetsView(body);
  });

  body.querySelector('#batchRights')?.addEventListener('change', e => {
    if (!e.target.value) return;
    allAssets.filter(a => ui.selectedAssetIds.has(a.id)).forEach(a => { a.rights = e.target.value; });
    scheduleSave({ immediate: true });
    showToast(`Rechtestatus für ${ui.selectedAssetIds.size} Dateien aktualisiert`);
    renderAssetsView(body);
  });

  body.querySelector('#batchClear')?.addEventListener('click', () => { ui.selectedAssetIds.clear(); renderAssetsView(body); });

  body.querySelector('#batchDelete')?.addEventListener('click', async () => {
    const ok = await confirmDialog({
      title: 'Ausgewählte Arbeitsproben löschen?',
      message: `${ui.selectedAssetIds.size} Datei(en) dauerhaft aus der Bibliothek entfernen.`,
      confirmLabel: 'Löschen',
      danger: true
    });
    if (!ok) return;
    for (const id of ui.selectedAssetIds) await removeMediaData(id);
    s.v7.mediaAssets = allAssets.filter(a => !ui.selectedAssetIds.has(a.id));
    ui.selectedAssetIds.clear();
    scheduleSave({ immediate: true });
    renderAssetsView(body);
  });

  body.querySelectorAll('[data-cat-status]').forEach(sel => {
    sel.addEventListener('change', () => {
      (s.catalog[sel.dataset.catStatus] ??= {}).status = sel.value;
      scheduleSave({ immediate: true });
    });
  });
}

async function openAssetInspector(asset, onUpdate) {
  const s = Store.state;
  const urls = await getMediaDisplayUrls(asset);
  const projects = [...(s.records['Berufliche Projekte'] || []), ...(s.records['Unabhängige Projekte'] || [])];
  const otherImages = (s.v7.mediaAssets || []).filter(x => x.id !== asset.id && x.kind === 'image');

  let previewHtml = '';
  if (asset.kind === 'image' && (urls.previewUrl || urls.originalUrl)) {
    previewHtml = `<img src="${urls.previewUrl || urls.originalUrl}" alt="${esc(asset.title)}" style="width:100%;max-height:400px;object-fit:contain;border-radius:10px;background:var(--surface-alt)">`;
  } else if (asset.kind === 'pdf' && urls.originalUrl) {
    previewHtml = `<iframe src="${urls.originalUrl}" title="${esc(asset.title)}" style="width:100%;height:400px;border:1px solid var(--line);border-radius:10px"></iframe>
      <div class="actions-row"><a href="${urls.originalUrl}" target="_blank" rel="noopener noreferrer"><button type="button" class="sm">PDF im eigenen Tab öffnen ↗</button></a></div>`;
  } else if (asset.kind === 'video' && urls.originalUrl) {
    previewHtml = `<video src="${urls.originalUrl}" controls style="width:100%;max-height:400px;border-radius:10px;background:#000"></video>`;
  } else {
    previewHtml = `<div class="empty-state">Vorschau nicht verfügbar (${esc(asset.filename)})</div>`;
  }

  const dlg = showModal({
    eyebrow: `ARBEITSPROBE · ${asset.id}`,
    title: asset.title,
    wide: true,
    bodyHtml: `
      <div class="grid-2" style="align-items:start">
        <div>
          ${previewHtml}
          <div class="tiny" style="margin-top:8px">Datei: ${esc(asset.filename)} · ${esc(formatBytes(asset.size))}${asset.width ? ` · ${asset.width}×${asset.height} px` : ''}</div>
          ${asset.kind === 'pdf' ? `
            <div class="actions-row">
              <button type="button" class="sm" id="inspPdfThumbBtn">Titelbild für PDF hochladen…</button>
              <input type="file" id="inspPdfThumbInp" accept="image/*" hidden>
            </div>
          ` : ''}
          ${otherImages.length && asset.kind === 'image' ? `
            <div style="margin-top:12px;padding-top:10px;border-top:1px solid var(--line)">
              <label class="field">Vorher / Nachher vergleichen mit:
                <select id="inspCompareSelect">
                  <option value="">Kein Vergleich</option>
                  ${otherImages.map(o => `<option value="${esc(o.id)}">${esc(o.id)} · ${esc(o.title)}</option>`).join('')}
                </select>
              </label>
              <div id="inspCompareBox" style="margin-top:10px"></div>
            </div>
          ` : ''}
        </div>

        <div class="fields-grid">
          <label class="field full">Titel
            <input type="text" id="inspTitle" value="${esc(asset.title)}">
          </label>
          <label class="field">Sammlung
            <select id="inspCol">
              ${(s.v7.collections || []).map(c => `<option value="${esc(c)}" ${asset.collection === c ? 'selected' : ''}>${esc(c)}</option>`).join('')}
            </select>
          </label>
          <label class="field">Rechte & Freigabe
            <select id="inspRights">
              ${RIGHTS_OPTS.map(r => `<option value="${esc(r)}" ${asset.rights === r ? 'selected' : ''}>${esc(r)}</option>`).join('')}
            </select>
          </label>
          <label class="field">Verknüpftes Projekt
            <select id="inspProject">
              <option value="">Kein Projekt</option>
              ${projects.map(p => `<option value="${esc(p.id)}" ${asset.projectId === p.id ? 'selected' : ''}>${esc(p.id)} · ${esc(p.data?.Projektname || 'Unbenannt')}</option>`).join('')}
            </select>
          </label>
          <label class="field">Qualitäts-Bewertung (1–5)
            <select id="inspRating">
              ${[0, 1, 2, 3, 4, 5].map(n => `<option value="${n}" ${asset.rating === n ? 'selected' : ''}>${n === 0 ? 'Unbewertet' : '★'.repeat(n)}</option>`).join('')}
            </select>
          </label>
          <label class="field full">Eigener Anteil / Credits
            <input type="text" id="inspShare" value="${esc(asset.ownShare || '')}" placeholder="z. B. 100 % Konzept, Layout & Reinzeichnung">
          </label>
          <label class="field full">Tags (Komma-getrennt)
            <input type="text" id="inspTags" value="${esc((asset.tags || []).join(', '))}" placeholder="z. B. Immobilie, Editorial, 2025">
          </label>
          <label class="field full">Lokale Quelldatei (optionaler Verweis)
            <input type="text" id="inspSourcePath" value="${esc(asset.sourcePath || '')}" placeholder="z. B. 07_Asset-Library/Print/Expose_v04.indd">
          </label>
          <label class="field full">Notiz / Kontext
            <textarea id="inspNote" class="short">${esc(asset.note || '')}</textarea>
          </label>
        </div>
      </div>
    `,
    actions: [
      {
        label: 'Löschen',
        variant: 'danger',
        onClick: async () => {
          const ok = await confirmDialog({ title: 'Arbeitsprobe löschen?', message: `„${asset.title}“ wird dauerhaft entfernt.`, confirmLabel: 'Löschen', danger: true });
          if (!ok) return;
          await removeMediaData(asset.id);
          s.v7.mediaAssets = s.v7.mediaAssets.filter(x => x.id !== asset.id);
          scheduleSave({ immediate: true });
          closeModal();
          onUpdate?.();
        }
      },
      {
        label: 'Speichern & Schließen',
        variant: 'primary',
        onClick: () => {
          asset.title = dlg.querySelector('#inspTitle').value.trim() || asset.title;
          asset.collection = dlg.querySelector('#inspCol').value;
          asset.rights = dlg.querySelector('#inspRights').value;
          const prevPrj = asset.projectId;
          asset.projectId = dlg.querySelector('#inspProject').value;
          if (asset.projectId) {
            const meta = (s.v7.projectMeta[asset.projectId] ??= { assetIds: [], coverAssetId: '', beforeAfterPairs: [], wizardStep: 1 });
            if (!meta.assetIds.includes(asset.id)) meta.assetIds.push(asset.id);
          } else if (prevPrj && s.v7.projectMeta[prevPrj]) {
            s.v7.projectMeta[prevPrj].assetIds = s.v7.projectMeta[prevPrj].assetIds.filter(id => id !== asset.id);
          }
          asset.rating = Number(dlg.querySelector('#inspRating').value || 0);
          asset.ownShare = dlg.querySelector('#inspShare').value;
          asset.tags = dlg.querySelector('#inspTags').value.split(',').map(x => x.trim()).filter(Boolean);
          asset.sourcePath = dlg.querySelector('#inspSourcePath').value;
          asset.note = dlg.querySelector('#inspNote').value;
          scheduleSave({ immediate: true });
          closeModal();
          onUpdate?.();
        }
      }
    ]
  });

  dlg.querySelector('#inspPdfThumbBtn')?.addEventListener('click', () => dlg.querySelector('#inspPdfThumbInp')?.click());
  dlg.querySelector('#inspPdfThumbInp')?.addEventListener('change', async e => {
    const f = e.target.files?.[0];
    if (!f) return;
    await updateCustomPdfThumbnail(asset.id, f);
    asset.hasCustomThumb = true;
    asset.created = new Date().toISOString();
    scheduleSave({ immediate: true });
    showToast('PDF-Titelbild aktualisiert');
    onUpdate?.();
  });

  dlg.querySelector('#inspCompareSelect')?.addEventListener('change', async e => {
    const box = dlg.querySelector('#inspCompareBox');
    const other = (s.v7.mediaAssets || []).find(x => x.id === e.target.value);
    if (!other) { box.innerHTML = ''; return; }
    const otherUrls = await getMediaDisplayUrls(other);
    box.innerHTML = `
      <div class="compare-wrap">
        <img src="${urls.previewUrl || urls.originalUrl}" alt="Vorher">
        <img src="${otherUrls.previewUrl || otherUrls.originalUrl}" alt="Nachher" class="compare-top" id="cmpTopImg">
        <div class="compare-divider" id="cmpDiv"></div>
      </div>
      <input type="range" min="0" max="100" value="50" class="compare-range" id="cmpRange" aria-label="Vorher Nachher Position">
    `;
    const range = box.querySelector('#cmpRange');
    const topImg = box.querySelector('#cmpTopImg');
    const div = box.querySelector('#cmpDiv');
    range.addEventListener('input', () => {
      const pct = Number(range.value);
      topImg.style.clipPath = `inset(0 ${100 - pct}% 0 0)`;
      div.style.left = `${pct}%`;
    });
  });
}

// --- 5-Step Project Wizard & Overview ---
function renderProjectsView(body) {
  const s = Store.state;
  const ui = Store.ui;
  const prof = (s.records['Berufliche Projekte'] || []).map(r => ({ reg: 'Berufliche Projekte', rec: r }));
  const indep = (s.records['Unabhängige Projekte'] || []).map(r => ({ reg: 'Unabhängige Projekte', rec: r }));
  const allProjects = [...prof, ...indep];

  if (ui.selectedProjectId) {
    const found = allProjects.find(x => x.rec.id === ui.selectedProjectId);
    if (found) {
      renderProjectWizard(body, found.reg, found.rec);
      return;
    }
    ui.selectedProjectId = '';
  }

  body.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
        <div>
          <h2>Deine Projekte (${allProjects.length})</h2>
          <p class="muted" style="margin:0">Erstelle schrittweise belastbare Case Studies – schon nach Schritt 1 sofort nutzbar.</p>
        </div>
        <div class="actions-row" style="margin:0">
          <button type="button" class="primary" id="newProfProject">+ Berufliches Projekt</button>
          <button type="button" id="newIndepProject">+ Unabhängiges Produkt</button>
        </div>
      </div>

      <div style="margin-top:12px;padding-top:10px;border-top:1px solid var(--line)">
        <span class="tiny">Schnellvorlagen aus deinem Kontext:</span>
        <div class="actions-row" style="margin-top:6px">
          ${Store.catalog.projects.map(p => `<button type="button" class="sm" data-seed-indep="${esc(p)}">+ ${esc(p)}</button>`).join('')}
        </div>
      </div>
    </div>

    ${allProjects.length ? `
      <div class="grid-2">
        ${allProjects.map(({ reg, rec }) => {
          const d = rec.data || {};
          const meta = s.v7.projectMeta?.[rec.id] || { assetIds: [] };
          const stepDone = [
            Boolean(d.Projektname?.trim()),
            Boolean(d['Meine Rolle']?.trim() || d['Eigener Entwicklungsanteil']?.trim()),
            (meta.assetIds?.length || 0) > 0,
            Boolean(d.Endergebnis?.trim() || d['Messbare Resultate, sofern nachweisbar']?.trim() || d['Aktueller Entwicklungsstand']?.trim()),
            Boolean(d['Strategischer Ansatz']?.trim() || d.Produktstrategie?.trim() || d.Erkenntnisse?.trim())
          ].filter(Boolean).length;

          return `
            <div class="card interactive-card">
              <div style="display:flex;justify-content:space-between;gap:8px;align-items:flex-start">
                <div>
                  <span class="qid">${esc(rec.id)}</span>
                  <span class="chip neutral">${reg === 'Berufliche Projekte' ? 'Beruflich' : 'Unabhängig'}</span>
                </div>
                <span class="chip">${stepDone} / 5 Schritte</span>
              </div>
              <h3 style="margin-top:8px;font-size:1.15rem">${esc(d.Projektname || 'Unbenanntes Projekt')}</h3>
              <p class="tiny">${esc(d['Unternehmen beziehungsweise Auftraggeber'] || 'Eigenes Projekt')} · ${esc(d.Projektzeitraum || 'Zeitraum offen')}</p>
              <p class="muted" style="font-size:13px">${esc((d.Ausgangssituation || d.Produktidee || 'Noch keine Kurzbeschreibung').slice(0, 120))}</p>
              <div class="actions-row" style="justify-content:space-between">
                <span class="tiny">${meta.assetIds?.length || 0} Arbeitsproben · Rechte: ${esc(d.Freigabestatus || 'offen')}</span>
                <button type="button" class="sm primary" data-open-prj="${esc(rec.id)}">Wizard öffnen →</button>
              </div>
            </div>
          `;
        }).join('')}
      </div>
    ` : `
      <div class="empty-state">Noch keine Projekte angelegt. Klicke oben auf „+ Berufliches Projekt“ oder eine Schnellvorlage.</div>
    `}
  `;

  const createProject = (regName, initialTitle = '') => {
    const id = nextRegisterId(regName);
    const rec = { id, data: { Projektname: initialTitle, Status: 'In Bearbeitung' } };
    (s.records[regName] ??= []).unshift(rec);
    s.v7.projectMeta[id] = { assetIds: [], coverAssetId: '', beforeAfterPairs: [], wizardStep: 1 };
    ui.selectedProjectId = id;
    scheduleSave({ immediate: true });
    renderProjectsView(body);
  };

  body.querySelector('#newProfProject')?.addEventListener('click', () => createProject('Berufliche Projekte'));
  body.querySelector('#newIndepProject')?.addEventListener('click', () => createProject('Unabhängige Projekte'));
  body.querySelectorAll('[data-seed-indep]').forEach(btn => {
    btn.addEventListener('click', () => createProject('Unabhängige Projekte', btn.dataset.seedIndep));
  });
  body.querySelectorAll('[data-open-prj]').forEach(btn => {
    btn.addEventListener('click', () => {
      ui.selectedProjectId = btn.dataset.openPrj;
      renderProjectsView(body);
    });
  });
}

function renderProjectWizard(body, regName, rec) {
  const s = Store.state;
  const d = rec.data;
  const meta = (s.v7.projectMeta[rec.id] ??= { assetIds: [], coverAssetId: '', beforeAfterPairs: [], wizardStep: 1 });
  const step = meta.wizardStep || 1;
  updateResumeState({ area: 'collect', sub: 'projects', selectedProjectId: rec.id, wizardStep: step });
  const isProf = regName === 'Berufliche Projekte';
  const attachedAssets = (meta.assetIds || []).map(id => (s.v7.mediaAssets || []).find(a => a.id === id)).filter(Boolean);
  const allMedia = s.v7.mediaAssets || [];

  const stepsMeta = [
    [1, 'Grunddaten', 'Name, Kontext, Zeitraum'],
    [2, 'Meine Arbeit', 'Rolle, Mandat, Tools'],
    [3, 'Visuelle Medien', `${attachedAssets.length} Dateien`],
    [4, 'Wirkung & Rechte', 'Resultate, Freigaben'],
    [5, 'Case Study', 'Strategie & Bewertung']
  ];

  const field = (label, key, type = 'text', placeholder = '') => {
    if (type === 'textarea') {
      return `<label class="field full">${esc(label)}<textarea data-prj-field="${esc(key)}" placeholder="${esc(placeholder)}">${esc(d[key] || '')}</textarea></label>`;
    }
    return `<label class="field">${esc(label)}<input type="text" data-prj-field="${esc(key)}" value="${esc(d[key] || '')}" placeholder="${esc(placeholder)}"></label>`;
  };

  let stepContent = '';
  if (step === 1) {
    stepContent = `
      <div class="fields-grid">
        ${field('Projektname *', 'Projektname', 'text', 'z. B. Markenrelaunch Quartier Süd')}
        ${isProf
          ? `<label class="field">Unternehmen / Auftraggeber
              <input type="text" list="orgDatalist" data-prj-field="Unternehmen beziehungsweise Auftraggeber" value="${esc(d['Unternehmen beziehungsweise Auftraggeber'] || '')}">
              <datalist id="orgDatalist">${Store.catalog.orgs.map(o => `<option value="${esc(o)}">`).join('')}</datalist>
             </label>`
          : field('Produktidee / Kategorie', 'Produktidee', 'text', 'Kurze Produktdefinition')}
        ${isProf ? field('Branche', 'Branche', 'text', 'z. B. Immobilien, Software, Kultur') : field('Marktumfeld / Zielgruppe', 'Zielgruppe')}
        ${field('Projektzeitraum', 'Projektzeitraum', 'text', 'z. B. 04/2024 – 11/2024')}
        ${field(isProf ? 'Ausgangssituation & Problemstellung' : 'Problemstellung & Vision', isProf ? 'Ausgangssituation' : 'Vision', 'textarea', 'Worum ging es? Was war das Ausgangsproblem?')}
        <label class="field">Bearbeitungsstatus
          <select data-prj-field="Status">
            ${STATUSES.map(st => `<option value="${esc(st)}" ${(d.Status || 'In Bearbeitung') === st ? 'selected' : ''}>${esc(st)}</option>`).join('')}
          </select>
        </label>
      </div>
    `;
  } else if (step === 2) {
    stepContent = `
      <div class="fields-grid">
        ${field(isProf ? 'Meine Rolle' : 'Eigener Entwicklungsanteil', isProf ? 'Meine Rolle' : 'Eigener Entwicklungsanteil', 'text', 'z. B. Lead Designer / Alleinige Konzeption')}
        ${field(isProf ? 'Eingesetzte Werkzeuge' : 'Technologische Grundlage', isProf ? 'Eingesetzte Werkzeuge' : 'Technologische Grundlage', 'text', 'z. B. Figma, InDesign, React')}
        ${field(isProf ? 'Mein tatsächlicher Verantwortungsbereich' : 'Entwicklungsprozess', isProf ? 'Mein tatsächlicher Verantwortungsbereich' : 'Entwicklungsprozess', 'textarea', 'Was lag in deiner Hand?')}
        ${field(isProf ? 'Beteiligte Personen / Dienstleister' : 'Lizenz / Drittbeiträge', isProf ? 'Beteiligte Personen und Dienstleister' : 'Lizenz / Drittbeiträge', 'text', 'Wer war noch beteiligt?')}
        ${field(isProf ? 'Fremdleistungen / KI-Anteil' : 'Einsatz künstlicher Intelligenz', isProf ? 'Fremdleistungen / KI-Anteil' : 'Einsatz künstlicher Intelligenz', 'text', 'Was stammt von Dritten oder KI?')}
      </div>
    `;
  } else if (step === 3) {
    stepContent = `
      <div class="dropzone" id="prjDropzone" style="padding:18px">
        <b>Bilder oder PDFs direkt zu diesem Projekt hochladen</b>
        <p class="tiny">Dateien landen gleichzeitig in deiner Visuellen Bibliothek.</p>
        <button type="button" class="sm primary" id="prjUploadBtn">Dateien auswählen…</button>
        <input type="file" id="prjUploadInput" multiple accept="image/*,application/pdf,video/mp4,video/webm" hidden>
      </div>

      ${allMedia.length ? `
        <label class="field" style="margin-bottom:12px">Oder vorhandene Arbeitsprobe verknüpfen:
          <div style="display:flex;gap:8px">
            <select id="prjAttachExisting" style="flex:1">
              <option value="">Arbeitsprobe auswählen…</option>
              ${allMedia.filter(a => !meta.assetIds.includes(a.id)).map(a => `<option value="${esc(a.id)}">${esc(a.id)} · ${esc(a.title)} (${esc(a.collection)})</option>`).join('')}
            </select>
            <button type="button" id="prjAttachBtn">Verknüpfen</button>
          </div>
        </label>
      ` : ''}

      <div class="asset-grid">
        ${attachedAssets.map(a => `
          <div class="asset-card ${meta.coverAssetId === a.id ? 'selected' : ''}">
            <div class="asset-thumb" data-thumb-slot="${esc(a.id)}"><span class="tiny">Lade…</span></div>
            <div class="asset-body">
              <b style="font-size:13px">${esc(a.title)}</b>
              <div class="actions-row" style="margin-top:4px">
                <button type="button" class="sm ${meta.coverAssetId === a.id ? 'primary' : ''}" data-prj-cover="${esc(a.id)}">${meta.coverAssetId === a.id ? 'Titelbild ✓' : 'Als Titelbild'}</button>
                <button type="button" class="sm danger" data-prj-detach="${esc(a.id)}">Lösen</button>
              </div>
            </div>
          </div>
        `).join('') || '<div class="empty-state">Noch keine Arbeitsproben verknüpft.</div>'}
      </div>
    `;
  } else if (step === 4) {
    stepContent = `
      <div class="fields-grid">
        ${field(isProf ? 'Endergebnis' : 'Aktueller Entwicklungsstand', isProf ? 'Endergebnis' : 'Aktueller Entwicklungsstand', 'textarea', 'Was ist konkret entstanden?')}
        ${field(isProf ? 'Messbare Resultate, sofern nachweisbar' : 'Test-/Release-Nachweis', isProf ? 'Messbare Resultate, sofern nachweisbar' : 'Test-/Release-Nachweis', 'textarea', 'Zahlen, Conversion, Zeitersparnis, Nutzerfeedback…')}
        ${isProf ? field('Baseline, Zeitraum, Messmethode', 'Baseline, Zeitraum, Messmethode', 'text', 'Wie wurde gemessen?') : ''}
        ${isProf ? field('Qualitative Resultate / Feedback', 'Qualitative Resultate', 'textarea') : ''}
        <label class="field">Freigabestatus
          <select data-prj-field="Freigabestatus">
            ${['', 'Ungeklärt', 'Intern', 'Vertraulich', 'Öffentlich freigegeben', 'Gesperrt'].map(r => `<option value="${esc(r)}" ${(d.Freigabestatus || '') === r ? 'selected' : ''}>${esc(r || 'Bitte wählen')}</option>`).join('')}
          </select>
        </label>
        <div class="field">
          <span>Quellen-ID / Beleg</span>
          <div style="display:flex;gap:6px">
            <input type="text" data-prj-field="Quellen-ID / Beleg" value="${esc(d['Quellen-ID / Beleg'] || '')}" placeholder="SRC-001…">
            <button type="button" id="prjPickSrc">Wählen…</button>
          </div>
        </div>
      </div>
    `;
  } else {
    const allSchemaFields = Store.catalog.schemas[regName] || [];
    const deepKeys = isProf
      ? ['Strategischer Ansatz', 'Kreatives Konzept', 'Gestalterische Entscheidungen', 'Herausforderungen', 'Lösungsansätze', 'Erkenntnisse', 'Relevanz für meine Karriere', 'Portfolioeignung']
      : ['Produktstrategie', 'Markenidentität', 'Designsystem', 'User Experience', 'User Interface', 'Softwarearchitektur', 'Herausforderungen', 'Zukunftspotenzial', 'Erlernte Kompetenzen'];
    const shownKeys = new Set(['Projektname', 'Unternehmen beziehungsweise Auftraggeber', 'Branche', 'Projektzeitraum', 'Ausgangssituation', 'Status', 'Meine Rolle', 'Eingesetzte Werkzeuge', 'Mein tatsächlicher Verantwortungsbereich', 'Beteiligte Personen und Dienstleister', 'Fremdleistungen / KI-Anteil', 'Endergebnis', 'Messbare Resultate, sofern nachweisbar', 'Baseline, Zeitraum, Messmethode', 'Qualitative Resultate', 'Freigabestatus', 'Quellen-ID / Beleg', ...deepKeys]);
    const extraFields = allSchemaFields.filter(f => !shownKeys.has(f));

    stepContent = `
      <div class="fields-grid">
        ${deepKeys.map(k => field(k, k, 'textarea')).join('')}
      </div>
      ${extraFields.length ? `
        <details style="margin-top:14px">
          <summary style="cursor:pointer;font-weight:650">Weitere Detailfelder (${extraFields.length})</summary>
          <div class="fields-grid" style="margin-top:12px">
            ${extraFields.map(k => field(k, k, 'textarea')).join('')}
          </div>
        </details>
      ` : ''}
    `;
  }

  body.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
        <div>
          <button type="button" class="sm" id="prjBack">← Alle Projekte</button>
          <span class="qid" style="margin-left:8px">${esc(rec.id)}</span>
        </div>
        <div class="actions-row" style="margin:0">
          <button type="button" class="sm danger" id="prjDelete">Projekt löschen</button>
        </div>
      </div>
      <h2 style="margin-top:10px">${esc(d.Projektname || 'Neues Projekt')}</h2>

      <div class="wizard-steps">
        ${stepsMeta.map(([num, title, sub]) => `
          <button type="button" class="wizard-step-btn ${step === num ? 'active' : ''}" data-wiz-step="${num}">
            <span class="qid">SCHRITT ${num}</span>
            <b>${esc(title)}</b>
            <span class="tiny">${esc(sub)}</span>
          </button>
        `).join('')}
      </div>

      ${stepContent}

      <div class="actions-row" style="justify-content:space-between;margin-top:18px;padding-top:14px;border-top:1px solid var(--line)">
        <button type="button" id="wizPrev" ${step <= 1 ? 'disabled' : ''}>← Schritt zurück</button>
        <button type="button" class="primary" id="wizNext">${step < 5 ? 'Weiter zum nächsten Schritt →' : 'Case Study unter Create ansehen →'}</button>
      </div>
    </div>
    <div id="prjBackupBar" style="margin-top:12px"></div>
  `;

  renderContextualBackupBar(body.querySelector('#prjBackupBar'), { scopeType: 'project', scopeId: rec.id, includeMedia: true, label: d.Projektname || rec.id });
  if (step === 3) hydrateThumbnails(body, attachedAssets);

  body.querySelector('#prjBack')?.addEventListener('click', () => {
    Store.ui.selectedProjectId = '';
    renderProjectsView(body);
  });

  body.querySelectorAll('[data-wiz-step]').forEach(btn => {
    btn.addEventListener('click', () => {
      meta.wizardStep = Number(btn.dataset.wizStep);
      scheduleSave();
      renderProjectWizard(body, regName, rec);
    });
  });

  body.querySelector('#wizPrev')?.addEventListener('click', () => {
    meta.wizardStep = Math.max(1, step - 1);
    scheduleSave();
    renderProjectWizard(body, regName, rec);
  });

  body.querySelector('#wizNext')?.addEventListener('click', () => {
    if (step < 5) {
      meta.wizardStep = step + 1;
      scheduleSave({ immediate: true });
      apiCreateCheckpoint({ kind: 'auto', area: 'collect', scopeType: 'project', scopeId: rec.id, title: `Projekt ${d.Projektname || rec.id} · Schritt ${step}` }).catch(() => {});
      renderProjectWizard(body, regName, rec);
    } else {
      scheduleSave({ immediate: true });
      apiCreateCheckpoint({ kind: 'auto', area: 'collect', scopeType: 'project', scopeId: rec.id, title: `Projekt ${d.Projektname || rec.id} · Komplett` }).catch(() => {});
      navigate('create', 'cases');
    }
  });

  body.querySelectorAll('[data-prj-field]').forEach(el => {
    const evt = el.tagName === 'SELECT' ? 'change' : 'input';
    el.addEventListener(evt, () => {
      d[el.dataset.prjField] = el.value;
      if (el.dataset.prjField === 'Projektname') {
        const h2 = body.querySelector('h2');
        if (h2) h2.textContent = el.value || 'Neues Projekt';
      }
      scheduleSave();
    });
  });

  body.querySelector('#prjDelete')?.addEventListener('click', async () => {
    const ok = await confirmDialog({ title: 'Projekt löschen?', message: `${rec.id} (${d.Projektname || 'Unbenannt'}) entfernen.`, confirmLabel: 'Löschen', danger: true });
    if (!ok) return;
    const prevList = [...s.records[regName]];
    recordUndo(`Projekt ${rec.id} löschen`, () => { s.records[regName] = prevList; });
    s.records[regName] = s.records[regName].filter(r => r.id !== rec.id);
    Store.ui.selectedProjectId = '';
    scheduleSave({ immediate: true });
    showToast('Projekt entfernt', { undo: true });
    renderProjectsView(body);
  });

  body.querySelector('#prjPickSrc')?.addEventListener('click', () => {
    openReferencePicker({
      currentValue: d['Quellen-ID / Beleg'] || '',
      onApply: val => { d['Quellen-ID / Beleg'] = val; scheduleSave({ immediate: true }); renderProjectWizard(body, regName, rec); }
    });
  });

  // Step 3 media listeners
  const prjInp = body.querySelector('#prjUploadInput');
  const prjDz = body.querySelector('#prjDropzone');
  body.querySelector('#prjUploadBtn')?.addEventListener('click', () => prjInp?.click());
  prjInp?.addEventListener('change', async e => {
    if (e.target.files?.length) {
      await handleMediaUploadFiles([...e.target.files], { projectId: rec.id, onDone: () => renderProjectWizard(body, regName, rec) });
      e.target.value = '';
    }
  });
  prjDz?.addEventListener('dragover', e => { e.preventDefault(); prjDz.classList.add('drag'); });
  prjDz?.addEventListener('dragleave', () => prjDz.classList.remove('drag'));
  prjDz?.addEventListener('drop', async e => {
    e.preventDefault();
    prjDz.classList.remove('drag');
    const files = [...(e.dataTransfer?.files || [])];
    if (files.length) await handleMediaUploadFiles(files, { projectId: rec.id, onDone: () => renderProjectWizard(body, regName, rec) });
  });

  body.querySelector('#prjAttachBtn')?.addEventListener('click', () => {
    const id = body.querySelector('#prjAttachExisting')?.value;
    if (!id) return;
    if (!meta.assetIds.includes(id)) meta.assetIds.push(id);
    const asset = (s.v7.mediaAssets || []).find(a => a.id === id);
    if (asset) asset.projectId = rec.id;
    scheduleSave({ immediate: true });
    renderProjectWizard(body, regName, rec);
  });

  body.querySelectorAll('[data-prj-cover]').forEach(btn => {
    btn.addEventListener('click', () => {
      meta.coverAssetId = btn.dataset.prjCover;
      scheduleSave({ immediate: true });
      renderProjectWizard(body, regName, rec);
    });
  });

  body.querySelectorAll('[data-prj-detach]').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.prjDetach;
      meta.assetIds = meta.assetIds.filter(x => x !== id);
      if (meta.coverAssetId === id) meta.coverAssetId = '';
      scheduleSave({ immediate: true });
      renderProjectWizard(body, regName, rec);
    });
  });
}

function renderTimelineView(body) {
  const s = Store.state;
  const rows = s.records.Timeline || [];
  body.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
        <div>
          <h2>Berufliche Stationen & Ausbildung (${rows.length})</h2>
          <p class="muted" style="margin:0">Fließt direkt in deinen Lebenslauf und visuellen Profil-Pass ein.</p>
        </div>
        <button type="button" class="primary" id="tlAddBtn">+ Neue Station</button>
      </div>
      <div class="actions-row" style="margin-top:10px">
        <span class="tiny">Organisationen schnell übernehmen:</span>
        ${Store.catalog.orgs.map(o => `<button type="button" class="sm" data-tl-seed="${esc(o)}">+ ${esc(o)}</button>`).join('')}
      </div>
    </div>

    ${rows.map(r => {
      const d = r.data || {};
      return `
        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px">
            <div><span class="qid">${esc(r.id)}</span> <b>${esc(d['Station / Abschluss'] || d['Offizieller Titel'] || 'Neue Station')}</b></div>
            <button type="button" class="sm danger" data-tl-del="${esc(r.id)}">Löschen</button>
          </div>
          <div class="fields-grid">
            <label class="field">Station / Position / Abschluss
              <input type="text" data-tl-id="${esc(r.id)}" data-tl-field="Station / Abschluss" value="${esc(d['Station / Abschluss'] || '')}">
            </label>
            <label class="field">Organisation / Hochschule
              <input type="text" data-tl-id="${esc(r.id)}" data-tl-field="Organisation" value="${esc(d.Organisation || '')}">
            </label>
            <label class="field">Beginn (MM/JJJJ)
              <input type="text" data-tl-id="${esc(r.id)}" data-tl-field="Beginn (MM/JJJJ)" value="${esc(d['Beginn (MM/JJJJ)'] || '')}" placeholder="03/2021">
            </label>
            <label class="field">Ende (MM/JJJJ oder laufend)
              <input type="text" data-tl-id="${esc(r.id)}" data-tl-field="Ende (MM/JJJJ oder laufend)" value="${esc(d['Ende (MM/JJJJ oder laufend)'] || '')}" placeholder="laufend">
            </label>
            <label class="field">Offizieller Titel
              <input type="text" data-tl-id="${esc(r.id)}" data-tl-field="Offizieller Titel" value="${esc(d['Offizieller Titel'] || '')}">
            </label>
            <label class="field">Tatsächliche Funktion
              <input type="text" data-tl-id="${esc(r.id)}" data-tl-field="Tatsächliche Funktion" value="${esc(d['Tatsächliche Funktion'] || '')}">
            </label>
            <label class="field full">Aufgaben & Meilensteine
              <textarea class="short" data-tl-id="${esc(r.id)}" data-tl-field="Aufgaben und Meilensteine">${esc(d['Aufgaben und Meilensteine'] || '')}</textarea>
            </label>
          </div>
        </div>
      `;
    }).join('') || '<div class="empty-state">Noch keine Timeline-Stationen erfasst.</div>'}
  `;

  const addStation = (orgName = '') => {
    const id = nextRegisterId('Timeline');
    (s.records.Timeline ??= []).unshift({
      id,
      data: { 'Station / Abschluss': orgName ? `Position bei ${orgName}` : '', Organisation: orgName, Status: 'In Bearbeitung' }
    });
    scheduleSave({ immediate: true });
    renderTimelineView(body);
  };

  body.querySelector('#tlAddBtn')?.addEventListener('click', () => addStation());
  body.querySelectorAll('[data-tl-seed]').forEach(btn => btn.addEventListener('click', () => addStation(btn.dataset.tlSeed)));

  body.querySelectorAll('[data-tl-del]').forEach(btn => {
    btn.addEventListener('click', () => {
      s.records.Timeline = s.records.Timeline.filter(r => r.id !== btn.dataset.tlDel);
      scheduleSave({ immediate: true });
      renderTimelineView(body);
    });
  });

  body.querySelectorAll('[data-tl-id]').forEach(el => {
    el.addEventListener('input', () => {
      const rec = s.records.Timeline.find(r => r.id === el.dataset.tlId);
      if (rec) {
        rec.data[el.dataset.tlField] = el.value;
        scheduleSave();
      }
    });
  });
}
