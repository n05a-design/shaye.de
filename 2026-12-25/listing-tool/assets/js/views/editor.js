// Listing Desk V2.0.1 Article Editor View (Sync Barrier, Resource-Efficient Server Exports, Camera/HEIC, PII Check, HTML Safety)

import { apiExportArticleDossier, apiExportArticleZip, apiExportArticlePrompt, downloadBytes } from '../api.js';
import {
  ARTICLE_STATUSES,
  CATEGORY_GROUPS,
  FUNCTIONALITY_OPTIONS,
  getCategoryGroup,
  LENGTH_OPTIONS,
  OUTPUT_OPTIONS,
  PHOTO_TAGS,
  SALE_OUTCOME_OPTIONS,
  SALE_TYPE_OPTIONS,
  SHIPPING_PRESETS,
  SHIPPING_TYPE_OPTIONS,
  TONE_OPTIONS
} from '../catalog.js';
import { getMediaObjectUrl, processAndUploadPhoto, uploadPrivateReceipt } from '../media.js';
import {
  buildChatGptPrompt,
  cleanFieldValue,
  computeReadiness,
  lintAndBuildEbayHtml,
  lintEbayTitle,
  parseAiResponse,
  slugSegment
} from '../prompt-engine.js';
import {
  addHistoryEntry,
  beginUpload, endUpload,
  duplicateArticleRecord,
  createArticleRecord,
  ensureExportReady,
  getActiveArticle,
  markDirty,
  notifyRender,
  removeMediaReferenceIfUnused,
  Store
} from '../state.js';
import { closeDialog, el, formatBytes, openDialog, showToast } from '../ui.js';

export function renderEditor(container) {
  const state = Store.state;
  const profile = state.sellerProfile || {};
  let art = getActiveArticle();

  if (!art) {
    container.append(
      el('div', { class: 'card', style: 'text-align:center;padding:36px' },
        el('h2', { text: 'Kein Artikel ausgewählt' }),
        el('p', { class: 'muted', text: 'Erstelle einen neuen Artikel, um direkt mit der Erfassung zu starten.' }),
        el('button', {
          type: 'button',
          class: 'primary',
          text: '+ Ersten Artikel anlegen',
          onclick: () => {
            const fresh = createArticleRecord();
            state.articles.unshift(fresh);
            Store.activeArticleId = fresh.id;
            markDirty('article-create');
            notifyRender();
          }
        })
      )
    );
    return;
  }

  Store.activeArticleId = art.id;
  if (state.settings) state.settings.lastArticleId = art.id;

  const headingEl = el('h1', { id: 'editor-heading', text: cleanFieldValue(art.fields?.title) || 'Unbenannter Artikel' });
  const readinessTextEl = el('div', { class: 'tiny tabular', id: 'editor-readiness-text' });
  const readinessBarEl = el('span', { id: 'editor-readiness-bar' });
  const promptPreEl = el('pre', { class: 'prompt-pre', id: 'editor-prompt-pre' });

  function updateLiveRail() {
    const titleText = cleanFieldValue(art.fields?.title) || 'Unbenannter Artikel';
    headingEl.textContent = titleText;
    const sideTitle = document.querySelector(`.sidebar-art-item[data-id="${art.id}"] .sidebar-art-title`);
    if (sideTitle) sideTitle.textContent = titleText;

    const r = computeReadiness(art);
    readinessTextEl.textContent = `${r.score} von ${r.total} Orientierungspunkten · ${(art.photos || []).length} Foto(s)`;
    readinessBarEl.style.width = `${r.percent}%`;
    promptPreEl.textContent = buildChatGptPrompt(art, profile);
  }

  function touchArticle(reason = 'edit') {
    art.updatedAt = new Date().toISOString();
    updateLiveRail();
    markDirty(reason);
  }

  function guardTabSwitch(fn) {
    if (Store.activeUploads > 0) {
      showToast('Bitte warten, bis laufende Medien-Uploads abgeschlossen sind.', { error: true });
      return;
    }
    fn();
  }

  const statusSel = el('select', { id: 'ed-status', style: 'width:auto' },
    ...ARTICLE_STATUSES.map(s => el('option', { value: s.id, text: s.label, selected: art.status === s.id }))
  );
  statusSel.addEventListener('change', e => {
    art.status = e.target.value;
    if (art.status === 'storniert') {
      art.listing ??= {};
      art.listing.saleOutcome = 'cancelled';
    }
    addHistoryEntry('status_change', art.id, `Status geändert: ${art.status}`);
    touchArticle('status');
    notifyRender();
  });

  const catSel = el('select', { id: 'ed-category-group', style: 'width:auto' },
    ...CATEGORY_GROUPS.map(g => el('option', { value: g.id, text: g.label, selected: art.categoryGroup === g.id }))
  );
  catSel.addEventListener('change', e => {
    art.categoryGroup = e.target.value;
    touchArticle('category-group');
    notifyRender();
  });

  const modeBtnQuick = el('button', {
    type: 'button',
    class: `sm ${Store.ui.editorMode === 'quick' ? 'primary' : ''}`,
    id: 'ed-mode-quick',
    text: 'Schnell (5 Felder)',
    onclick: () => {
      Store.ui.editorMode = 'quick';
      state.settings.editorMode = 'quick';
      markDirty('mode');
      notifyRender();
    }
  });
  const modeBtnFull = el('button', {
    type: 'button',
    class: `sm ${Store.ui.editorMode === 'full' ? 'primary' : ''}`,
    id: 'ed-mode-full',
    text: 'Vollmodus',
    onclick: () => {
      Store.ui.editorMode = 'full';
      state.settings.editorMode = 'full';
      markDirty('mode');
      notifyRender();
    }
  });

  const headerCard = el('div', { class: 'hero-card' },
    el('div', { class: 'actions-row', style: 'justify-content:space-between;align-items:flex-start' },
      el('div', { style: 'min-width:0;flex:1' },
        el('div', { class: 'eyebrow', text: 'ARTIKEL BEARBEITEN' }),
        headingEl
      ),
      el('div', { class: 'actions-row' },
        modeBtnQuick,
        modeBtnFull,
        el('button', {
          type: 'button',
          class: 'sm',
          id: 'ed-dup-btn',
          text: 'Duplizieren',
          onclick: () => guardTabSwitch(() => {
            const copy = duplicateArticleRecord(art);
            state.articles.unshift(copy);
            Store.activeArticleId = copy.id;
            addHistoryEntry('article_duplicate', copy.id, `Dupliziert: ${copy.fields.title}`);
            markDirty('duplicate');
            notifyRender();
            showToast('Artikel dupliziert.');
          })
        }),
        el('button', {
          type: 'button',
          class: 'sm danger',
          id: 'ed-del-btn',
          text: 'Löschen',
          onclick: () => guardTabSwitch(async () => {
            const label = cleanFieldValue(art.fields?.title) || 'Unbenannter Artikel';
            if (!window.confirm(`Artikel „${label}“ wirklich löschen?`)) return;
            const mediaIds = [...(art.photos || []).map(p => p.mediaId), ...(art.receipts || []).map(r => r.mediaId)];
            state.articles = state.articles.filter(a => a.id !== art.id);
            Store.activeArticleId = state.articles[0]?.id || '';
            addHistoryEntry('article_delete', art.id, `Gelöscht: ${label}`);
            await markDirty('delete', { immediate: true });
            for (const mid of mediaIds) await removeMediaReferenceIfUnused(mid);
            notifyRender();
            showToast('Artikel gelöscht.');
          })
        })
      )
    ),
    el('div', { class: 'actions-row', style: 'margin-top:10px;justify-content:space-between' },
      el('div', { class: 'actions-row' },
        el('label', { class: 'tiny', style: 'display:inline-flex;align-items:center;gap:6px' }, 'Status:', statusSel),
        el('label', { class: 'tiny', style: 'display:inline-flex;align-items:center;gap:6px' }, 'Produktgruppe:', catSel)
      ),
      el('div', { class: 'actions-row' },
        ...[['form', '1. Erfassung'], ['photos', `2. Fotos (${(art.photos || []).length}) & Belege`], ['result', '3. Ergebnis & eBay-HTML'], ['listing', '4. Verkauf & Tracking']].map(([tabId, label]) =>
          el('button', {
            type: 'button',
            class: `sm ${Store.ui.editorTab === tabId ? 'primary' : ''}`,
            id: `ed-tab-${tabId}`,
            text: label,
            onclick: () => guardTabSwitch(() => { Store.ui.editorTab = tabId; notifyRender(); })
          })
        )
      )
    )
  );

  const mainCol = el('div', { class: 'section-stack' });
  const catGroup = getCategoryGroup(art.categoryGroup);

  const makeField = ({ label, value = '', type = 'text', placeholder = '', options = [], full = false, hint = '', id = '', onInput }) => {
    let inputEl;
    if (type === 'area') {
      inputEl = el('textarea', { id, placeholder }, value);
      inputEl.addEventListener('input', e => onInput(e.target.value));
    } else if (type === 'select') {
      inputEl = el('select', { id });
      const opts = [...options];
      if (value && !opts.includes(value)) opts.push(value);
      for (const o of opts) {
        inputEl.append(el('option', { value: o, text: o, selected: o === value }));
      }
      inputEl.addEventListener('change', e => onInput(e.target.value));
    } else {
      inputEl = el('input', { id, type, placeholder, value });
      inputEl.addEventListener('input', e => onInput(e.target.value));
    }
    return el('div', { class: `field ${full ? 'field-full' : ''}` },
      el('label', { for: id || undefined, text: label }),
      inputEl,
      hint ? el('span', { class: 'hint', text: hint }) : null
    );
  };

  function buildPhotoUploadDropzone(compact = false) {
    const fileInput = el('input', {
      type: 'file',
      id: 'ed-photo-input',
      accept: 'image/*,.heic,.heif',
      multiple: 'true'
    });
    const camInput = el('input', {
      type: 'file',
      id: 'ed-camera-input',
      accept: 'image/*,.heic,.heif',
      capture: 'environment',
      hidden: 'true'
    });
    const statusNote = el('div', { class: 'tiny', id: 'ed-photo-upload-status', text: 'JPEG, PNG, WebP (HEIC unter iOS/Safari) · max. 40 Fotos · EXIF/GPS wird automatisch entfernt' });

    const handleFiles = async files => {
      const list = [...files].filter(f => f.type.startsWith('image/') || /\.(jpe?g|png|webp|gif|heic|heif)$/i.test(f.name));
      if (!list.length) return;
      let added = 0;
      const warnings = [];
      beginUpload();
      try {
      for (const f of list) {
        if ((art.photos || []).length >= 40) {
          warnings.push('Max. 40 Fotos erreicht.');
          break;
        }
        statusNote.textContent = `Verarbeite & lade hoch: ${f.name}…`;
        try {
          const res = await processAndUploadPhoto(f, (art.photos || []).length === 0);
          art.photos.push(res.photo);
          Store.uploadFailures.delete(`${art.id}:${f.name}`);
          added++;
          if (res.lowResolution) warnings.push(`${f.name}: unter 500 px (eBay-Minimum)`);
        } catch (err) {
          Store.uploadFailures.add(`${art.id}:${f.name}`);
          warnings.push(err.message);
        }
      }
      if (added > 0) {
        const saved = await markDirty('photo-upload', { immediate: true });
        if (!saved?.ok || Store.dirty) warnings.push('Fotozuordnung noch nicht bestätigt.');
        notifyRender();
      } else {
        statusNote.textContent = 'Upload fehlgeschlagen — siehe Hinweis.';
      }
      showToast(`${added} Foto(s) hochgeladen.${warnings.length ? ' Hinweise: ' + warnings.join(' | ') : ''}`, { error: warnings.length > 0 });
      } finally { endUpload(); notifyRender(); }
    };

    fileInput.addEventListener('change', e => {
      handleFiles(e.target.files || []);
      fileInput.value = '';
    });
    camInput.addEventListener('change', e => {
      handleFiles(e.target.files || []);
      camInput.value = '';
    });

    const drop = el('label', { class: 'dropzone', id: 'ed-photo-drop', tabindex: '0' },
      el('strong', { text: compact ? '+ Fotos auswählen oder hier ablegen' : 'Produktfotos hier ablegen oder aus Mediathek wählen' }),
      statusNote,
      fileInput
    );
    drop.addEventListener('dragover', e => { e.preventDefault(); drop.classList.add('over'); });
    drop.addEventListener('dragleave', () => drop.classList.remove('over'));
    drop.addEventListener('drop', e => {
      e.preventDefault();
      drop.classList.remove('over');
      handleFiles(e.dataTransfer?.files || []);
    });

    const camRow = el('div', { class: 'actions-row', style: 'margin-top:8px' },
      el('button', { type: 'button', class: 'sm soft', text: '📷 Kamera direkt öffnen (Mobil)', onclick: () => camInput.click() }),
      camInput
    );
    return el('div', {}, drop, camRow);
  }

  // --- TAB 1: FORM ---
  if (Store.ui.editorTab === 'form') {
    if (Store.ui.editorMode === 'quick') {
      mainCol.append(
        el('div', { class: 'section-card' },
          el('h2', {}, el('span', { class: 'section-num', text: '⚡' }), 'Schnellerfassung (unterwegs / 60 Sekunden)'),
          el('p', { class: 'muted', text: 'Nur die 5 wichtigsten Punkte + Fotos. Alle übrigen Standardwerte kommen aus deinem Verkäuferprofil.' }),
          el('div', { class: 'fields-grid' },
            makeField({
              id: 'f-title', label: 'Artikelbezeichnung / Modell', value: art.fields.title, full: true,
              placeholder: 'z. B. Logitech MX Master 3S Kabellose Maus',
              onInput: v => { art.fields.title = v; touchArticle(); }
            }),
            makeField({
              id: 'f-url', label: 'eBay-Referenzlink (optional)', type: 'url', value: art.fields.url, full: true,
              placeholder: 'https://www.ebay.de/itm/…',
              onInput: v => { art.fields.url = v; touchArticle(); }
            }),
            makeField({
              id: 'f-condition', label: 'Zustand (passend zur Produktgruppe)', type: 'select',
              value: art.fields.condition, options: catGroup.conditions,
              onInput: v => { art.fields.condition = v; touchArticle(); }
            }),
            makeField({
              id: 'f-shippingPreset', label: 'Versandart / Abholung', type: 'select',
              value: SHIPPING_PRESETS.find(p => p.id === art.fields.shippingPreset)?.label || 'DHL Paket 2 kg (versichert + Sendungsverfolgung)',
              options: SHIPPING_PRESETS.map(p => p.label),
              onInput: label => {
                const found = SHIPPING_PRESETS.find(p => p.label === label);
                art.fields.shippingPreset = found ? found.id : 'individuell';
                touchArticle();
              }
            }),
            makeField({
              id: 'f-notes', label: 'Besonderheiten, Mängel & Lieferumfang (Stichwörter)', type: 'area',
              value: art.fields.notes, full: true,
              placeholder: 'z. B. kaum genutzt, kleiner Kratzer unten, inkl. OVP & USB-C-Kabel',
              onInput: v => { art.fields.notes = v; touchArticle(); }
            })
          ),
          el('div', { style: 'margin-top:14px' }, buildPhotoUploadDropzone(true)),
          el('div', { class: 'actions-row', style: 'margin-top:12px' },
            el('button', {
              type: 'button',
              class: 'soft',
              text: 'Alle Felder im Vollmodus öffnen →',
              onclick: () => { Store.ui.editorMode = 'full'; state.settings.editorMode = 'full'; markDirty('mode'); notifyRender(); }
            })
          )
        )
      );
    } else {
      mainCol.append(
        el('div', { class: 'section-card' },
          el('h2', {}, el('span', { class: 'section-num', text: '01' }), 'Produkt & Referenz'),
          el('p', { class: 'muted', text: 'Welcher Artikel wird verkauft? Das Referenzangebot dient nur zur Identifikation.' }),
          el('div', { class: 'fields-grid' },
            makeField({ id: 'f-title', label: 'Artikelbezeichnung / Modell', value: art.fields.title, full: true, placeholder: 'z. B. Sony WH-1000XM5 Kopfhörer Schwarz', onInput: v => { art.fields.title = v; touchArticle(); } }),
            makeField({ id: 'f-url', label: 'eBay-Referenzlink', type: 'url', value: art.fields.url, full: true, placeholder: 'https://www.ebay.de/itm/…', onInput: v => { art.fields.url = v; touchArticle(); } }),
            makeField({ id: 'f-referenceNotes', label: 'Produktdaten aus Referenzangebot (Link-Schutz)', type: 'area', value: art.fields.referenceNotes, full: true, placeholder: 'Wichtige Daten falls das eBay-Vergleichsangebot später offline geht', onInput: v => { art.fields.referenceNotes = v; touchArticle(); } }),
            makeField({ id: 'f-brand', label: 'Marke / Hersteller', value: art.fields.brand, placeholder: 'z. B. Sony', onInput: v => { art.fields.brand = v; touchArticle(); } }),
            makeField({ id: 'f-category', label: 'Kategorie / Produktart', value: art.fields.category, placeholder: 'z. B. Over-Ear-Kopfhörer', onInput: v => { art.fields.category = v; touchArticle(); } }),
            makeField({ id: 'f-variant', label: 'Modellnummer / Variante', value: art.fields.variant, placeholder: 'z. B. Schwarz, 256 GB, Größe L', onInput: v => { art.fields.variant = v; touchArticle(); } }),
            makeField({ id: 'f-identifier', label: 'EAN / MPN / ISBN', value: art.fields.identifier, placeholder: 'Optional, keine Seriennummer nötig', onInput: v => { art.fields.identifier = v; touchArticle(); } })
          )
        ),

        el('div', { class: 'section-card' },
          el('h2', {}, el('span', { class: 'section-num', text: '02' }), `Zustand & Funktion (${catGroup.label})`),
          el('p', { class: 'muted', text: 'Ehrliche Zustandsangaben vermeiden Retouren und Mängelfälle.' }),
          el('div', { class: 'fields-grid' },
            makeField({ id: 'f-condition', label: 'Allgemeiner Zustand (eBay-Definition)', type: 'select', value: art.fields.condition, options: catGroup.conditions, onInput: v => { art.fields.condition = v; touchArticle(); } }),
            makeField({ id: 'f-functionality', label: 'Funktionsstatus', type: 'select', value: art.fields.functionality, options: FUNCTIONALITY_OPTIONS, onInput: v => { art.fields.functionality = v; touchArticle(); } }),
            makeField({ id: 'f-wear', label: 'Gebrauchsspuren / optischer Zustand', type: 'area', value: art.fields.wear, full: true, placeholder: 'z. B. minimale Mikro-Kratzer am Bügel, Polster neuwertig', onInput: v => { art.fields.wear = v; touchArticle(); } }),
            makeField({ id: 'f-defects', label: 'Mängel / Einschränkungen / fehlende Teile', type: 'area', value: art.fields.defects, full: true, placeholder: 'Mängel ausdrücklich benennen oder falls zutreffend „keine bekannten Mängel“', onInput: v => { art.fields.defects = v; touchArticle(); } }),
            makeField({ id: 'f-history', label: 'Alter / Nutzung / Vorgeschichte', type: 'area', value: art.fields.history, full: true, placeholder: 'z. B. 2024 gekauft, ca. 10× genutzt', onInput: v => { art.fields.history = v; touchArticle(); } }),
            ...(catGroup.extraFields || []).map(ef => makeField({
              id: `cf-${ef.key}`,
              label: `${ef.label} (${catGroup.label})`,
              value: art.categoryFields?.[ef.key] || '',
              placeholder: ef.placeholder,
              onInput: v => {
                art.categoryFields ??= {};
                art.categoryFields[ef.key] = v;
                touchArticle();
              }
            }))
          )
        )
      );

      const specsWrap = el('div', { style: 'display:grid;gap:6px;margin-top:8px' });
      const renderSpecsRows = () => {
        specsWrap.replaceChildren();
        (art.specifics || []).forEach((sp, idx) => {
          const kInp = el('input', { type: 'text', placeholder: 'Merkmal (z. B. Farbe)', value: sp.key });
          const vInp = el('input', { type: 'text', placeholder: 'Wert (z. B. Schwarz)', value: sp.value });
          kInp.addEventListener('input', e => { sp.key = e.target.value; touchArticle(); });
          vInp.addEventListener('input', e => { sp.value = e.target.value; touchArticle(); });
          specsWrap.append(
            el('div', { class: 'spec-row' },
              kInp,
              vInp,
              el('button', {
                type: 'button',
                class: 'xs danger',
                text: '×',
                onclick: () => { art.specifics.splice(idx, 1); touchArticle(); renderSpecsRows(); }
              })
            )
          );
        });
      };
      renderSpecsRows();

      mainCol.append(
        el('div', { class: 'section-card' },
          el('h2', {}, el('span', { class: 'section-num', text: '03' }), 'Details, Lieferumfang & Artikelmerkmale'),
          el('p', { class: 'muted', text: 'Besonderheiten, Lieferumfang und exakte eBay-Artikelmerkmale.' }),
          el('div', { class: 'fields-grid' },
            makeField({ id: 'f-features', label: 'Besonderheiten / Verkaufsargumente', type: 'area', value: art.fields.features, full: true, placeholder: 'z. B. Active Noise Cancelling, Schnellladefunktion', onInput: v => { art.fields.features = v; touchArticle(); } }),
            makeField({ id: 'f-specs', label: 'Maße / Material / technische Daten', type: 'area', value: art.fields.specs, full: true, placeholder: 'z. B. Bluetooth 5.2, USB-C, Gewicht 250 g', onInput: v => { art.fields.specs = v; touchArticle(); } }),
            makeField({ id: 'f-included', label: 'Im Lieferumfang enthalten', type: 'area', value: art.fields.included, full: true, placeholder: 'z. B. Kopfhörer, Case, USB-C-Kabel, Klinkenkabel', onInput: v => { art.fields.included = v; touchArticle(); } }),
            makeField({ id: 'f-excluded', label: 'Ausdrücklich nicht enthalten', type: 'area', value: art.fields.excluded, full: true, placeholder: 'z. B. Netzteil, abgebildeter Ständer', onInput: v => { art.fields.excluded = v; touchArticle(); } }),
            makeField({ id: 'f-documents', label: 'Verpackung / Nachweise (für Text)', value: art.fields.documents, full: true, placeholder: 'z. B. OVP vorhanden, Rechnung vom 03/2024 vorhanden', onInput: v => { art.fields.documents = v; touchArticle(); } })
          ),
          el('div', { style: 'margin-top:12px' },
            el('div', { class: 'actions-row', style: 'justify-content:space-between' },
              el('strong', { style: 'font-size:13px', text: 'eBay-Artikelmerkmale (Filter-Signale)' }),
              el('button', {
                type: 'button',
                class: 'xs soft',
                text: '+ Merkmal hinzufügen',
                onclick: () => { art.specifics ??= []; art.specifics.push({ key: '', value: '' }); renderSpecsRows(); }
              })
            ),
            specsWrap
          )
        ),

        el('div', { class: 'section-card' },
          el('h2', {}, el('span', { class: 'section-num', text: '04' }), 'Fotos schnell hinzufügen'),
          el('p', { class: 'muted', text: `Aktuell ${(art.photos || []).length} Foto(s) hinterlegt. Für Sortierung, Bildtags, Cover & private Belege Tab „2. Fotos & Belege“ öffnen.` }),
          buildPhotoUploadDropzone(false)
        ),

        el('div', { class: 'section-card' },
          el('h2', {}, el('span', { class: 'section-num', text: '05' }), 'Verkauf, Versand & Abwicklung'),
          el('p', { class: 'muted', text: 'Wird aus deinem Verkäuferprofil vorbelegt und lässt sich pro Artikel anpassen.' }),
          el('div', { class: 'fields-grid' },
            makeField({
              id: 'f-saleType', label: 'Verkaufsart', type: 'select', value: art.fields.saleType, options: SALE_TYPE_OPTIONS,
              onInput: v => { art.fields.saleType = v; touchArticle(); notifyRender(); }
            }),
            makeField({
              id: 'f-shipping', label: 'Übergabe', type: 'select', value: art.fields.shipping, options: SHIPPING_TYPE_OPTIONS,
              onInput: v => { art.fields.shipping = v; touchArticle(); }
            }),
            makeField({
              id: 'f-shippingPreset', label: 'Versand-Preset', type: 'select',
              value: SHIPPING_PRESETS.find(p => p.id === art.fields.shippingPreset)?.label || 'DHL Paket 2 kg (versichert + Sendungsverfolgung)',
              options: SHIPPING_PRESETS.map(p => p.label),
              onInput: label => {
                const found = SHIPPING_PRESETS.find(p => p.label === label);
                art.fields.shippingPreset = found ? found.id : 'individuell';
                touchArticle();
              }
            }),
            makeField({ id: 'f-shippingCost', label: 'Versandkosten-Angabe', value: art.fields.shippingCost, placeholder: 'z. B. 5,49 € DHL Paket oder Kostenloser Versand', onInput: v => { art.fields.shippingCost = v; touchArticle(); } }),
            makeField({ id: 'f-price', label: 'Preisidee (nur KI-Kontext)', value: art.fields.price, placeholder: 'z. B. 180 € VB', onInput: v => { art.fields.price = v; touchArticle(); } }),
            makeField({ id: 'f-location', label: 'Abholort / Region (keine Straße)', value: art.fields.location, placeholder: 'z. B. Stuttgart-West', onInput: v => { art.fields.location = v; touchArticle(); } }),
            makeField({ id: 'f-saleNotes', label: 'Versand- / Abwicklungshinweise', type: 'area', value: art.fields.saleNotes, full: true, onInput: v => { art.fields.saleNotes = v; touchArticle(); } }),
            art.fields.saleType === 'Gewerblicher Verkauf'
              ? makeField({ id: 'f-gpsrNotes', label: 'GPSR Sicherheits-/Warnhinweise (gewerblich)', type: 'area', value: art.fields.gpsrNotes, full: true, placeholder: 'z. B. CE-Kennzeichnung, Altersempfehlung, EU-Verantwortlicher', onInput: v => { art.fields.gpsrNotes = v; touchArticle(); } })
              : null
          ),
          (() => {
            const cb = el('input', { type: 'checkbox', checked: Boolean(art.fields.includeLegalDisclaimer) });
            cb.addEventListener('change', () => { art.fields.includeLegalDisclaimer = cb.checked; touchArticle(); });
            return el('label', { class: 'chip', style: 'margin-top:12px' }, cb, 'Rechtlichen Privatverkauf-Hinweis aus Profil im Briefing berücksichtigen');
          })()
        ),

        el('div', { class: 'section-card' },
          el('h2', {}, el('span', { class: 'section-num', text: '06' }), 'Text-Briefing für ChatGPT'),
          el('p', { class: 'muted', text: 'Bestimme Schreibstil, Länge und die gewünschten Ausgabe-Abschnitte.' }),
          el('div', { class: 'fields-grid' },
            makeField({ id: 'f-tone', label: 'Schreibstil', type: 'select', value: art.fields.tone, options: TONE_OPTIONS, onInput: v => { art.fields.tone = v; touchArticle(); } }),
            makeField({ id: 'f-length', label: 'Textlänge', type: 'select', value: art.fields.length, options: LENGTH_OPTIONS, onInput: v => { art.fields.length = v; touchArticle(); } }),
            makeField({ id: 'f-notes', label: 'Eigene Notizen / Prioritäten', type: 'area', value: art.fields.notes, full: true, placeholder: 'Was soll ChatGPT unbedingt betonen?', onInput: v => { art.fields.notes = v; touchArticle(); } }),
            makeField({ id: 'f-avoid', label: 'Nicht erwähnen / vermeiden', type: 'area', value: art.fields.avoid, full: true, placeholder: 'z. B. keine Superlative, kein Preis im Text', onInput: v => { art.fields.avoid = v; touchArticle(); } })
          ),
          el('div', { class: 'field', style: 'margin-top:12px' },
            el('label', { text: 'Gewünschte ChatGPT-Ausgabe' }),
            el('div', { class: 'chips' },
              ...OUTPUT_OPTIONS.map(([k, label]) => {
                const cb = el('input', { type: 'checkbox', value: k, checked: (art.outputs || []).includes(k) });
                cb.addEventListener('change', () => {
                  const next = [];
                  for (const o of OUTPUT_OPTIONS) {
                    const box = mainCol.querySelector(`input[data-out="${o[0]}"]`);
                    if (box?.checked) next.push(o[0]);
                  }
                  if (!next.length) {
                    cb.checked = true;
                    next.push(k);
                    showToast('Mindestens eine Ausgabe bleibt aktiv.');
                  }
                  art.outputs = next;
                  touchArticle();
                });
                cb.dataset.out = k;
                return el('label', { class: 'chip' }, cb, label);
              })
            )
          )
        )
      );
    }
  }

  // --- TAB 2: PHOTOS & PRIVATE RECEIPTS ---
  if (Store.ui.editorTab === 'photos') {
    const photosGrid = el('div', { class: 'photos-grid' });
    const photos = art.photos || [];
    if (photos.length > 24) {
      mainCol.append(el('div', { class: 'notice warn', text: `Es sind ${photos.length} Fotos hinterlegt. eBay.de übernimmt maximal 24 Fotos pro Angebot — die ersten 24 werden im „Nur eBay-Fotos“-ZIP priorisiert.` }));
    }

    photos.forEach((p, idx) => {
      const imgWrap = el('div', { class: 'photo-img-wrap' }, el('span', { class: 'tiny', style: 'display:grid;place-items:center;height:100%', text: 'Lade…' }));
      getMediaObjectUrl(p.mediaId, 'thumb').then(url => {
        const im = el('img', { src: url, alt: p.note || p.name });
        imgWrap.replaceChildren(im);
        if (p.isCover) imgWrap.append(el('span', { class: 'photo-cover-tag', text: 'Titelbild' }));
      }).catch(() => {});

      imgWrap.addEventListener('click', async () => {
        try {
          const fullUrl = await getMediaObjectUrl(p.mediaId, 'orig');
          openDialog(
            el('div', {},
              el('div', { class: 'actions-row', style: 'justify-content:space-between;margin-bottom:10px' },
                el('strong', { text: `${idx + 1}. ${p.name}` }),
                el('button', { type: 'button', class: 'sm', text: 'Schließen', onclick: closeDialog })
              ),
              el('img', { src: fullUrl, alt: p.name, style: 'width:100%;max-height:70vh;object-fit:contain;background:var(--bg);border-radius:8px' }),
              el('div', { class: 'tiny', style: 'margin-top:8px', text: `${p.origWidth || '?'} × ${p.origHeight || '?'} px · ${formatBytes(p.bytes)} · Tag: ${p.tag || 'Sonstiges'}` })
            )
          );
        } catch (err) {
          showToast(err.message, { error: true });
        }
      });

      const tagSel = el('select', { 'aria-label': `Tag für Foto ${idx + 1}` },
        ...PHOTO_TAGS.map(t => el('option', { value: t, text: t, selected: p.tag === t }))
      );
      tagSel.addEventListener('change', e => {
        p.tag = e.target.value;
        touchArticle();
        if (p.tag === 'Typenschild / EAN') {
          showToast('Datenschutz-Hinweis: Seriennummern, Adressen oder Namen auf Typenschildern vor Upload unkenntlich machen.');
        }
      });

      const noteInp = el('input', { type: 'text', placeholder: 'Bildhinweis…', value: p.note || '', 'aria-label': `Notiz zu Foto ${idx + 1}` });
      noteInp.addEventListener('input', e => { p.note = e.target.value; touchArticle(); });

      const piiCb = el('input', { type: 'checkbox', checked: Boolean(p.piiChecked) });
      piiCb.addEventListener('change', () => { p.piiChecked = piiCb.checked; touchArticle(); });

      const resText = p.origWidth ? `${p.origWidth}×${p.origHeight}px` : formatBytes(p.bytes);
      const resWarn = p.origWidth && Math.max(p.origWidth, p.origHeight) < 500 ? ' (<500px!)' : '';

      photosGrid.append(
        el('div', { class: `photo-card ${p.isCover ? 'is-cover' : ''}` },
          imgWrap,
          el('div', { class: 'photo-body' },
            el('div', { class: 'tiny', style: 'overflow:hidden;text-overflow:ellipsis;white-space:nowrap', title: p.name, text: `${idx + 1}. ${p.name}` }),
            el('div', { class: `tiny tabular ${resWarn ? 'notice danger' : ''}`, style: resWarn ? 'padding:2px 5px' : '', text: resText + resWarn }),
            tagSel,
            noteInp,
            el('label', { class: 'tiny', style: 'display:flex;align-items:center;gap:5px;cursor:pointer' }, piiCb, 'Keine SN/Adresse sichtbar'),
            el('div', { class: 'actions-row' },
              el('button', {
                type: 'button',
                class: 'xs',
                disabled: idx === 0,
                text: '↑',
                onclick: () => { [art.photos[idx], art.photos[idx - 1]] = [art.photos[idx - 1], art.photos[idx]]; touchArticle(); notifyRender(); }
              }),
              el('button', {
                type: 'button',
                class: 'xs',
                disabled: idx === photos.length - 1,
                text: '↓',
                onclick: () => { [art.photos[idx], art.photos[idx + 1]] = [art.photos[idx + 1], art.photos[idx]]; touchArticle(); notifyRender(); }
              }),
              el('button', {
                type: 'button',
                class: `xs ${p.isCover ? 'primary' : ''}`,
                text: 'Cover',
                onclick: () => {
                  art.photos.forEach(x => { x.isCover = false; });
                  p.isCover = true;
                  art.photos.splice(idx, 1);
                  art.photos.unshift(p);
                  touchArticle();
                  notifyRender();
                }
              }),
              el('button', {
                type: 'button',
                class: 'xs danger',
                text: '×',
                onclick: async () => {
                  const removed = art.photos.splice(idx, 1)[0];
                  if (art.photos.length && !art.photos.some(x => x.isCover)) art.photos[0].isCover = true;
                  await markDirty('photo-delete', { immediate: true });
                  await removeMediaReferenceIfUnused(removed.mediaId);
                  notifyRender();
                }
              })
            )
          )
        )
      );
    });

    const receiptInp = el('input', { type: 'file', id: 'ed-receipt-input', accept: 'image/*,.pdf,application/pdf', multiple: 'true' });
    receiptInp.addEventListener('change', async e => {
      const files = [...(e.target.files || [])];
      if (!files.length) return;
      if (files.length + (art.receipts || []).length > 20) {
        receiptInp.value = '';
        showToast('Maximal 20 Belege pro Artikel.', { error: true });
        return;
      }
      let added = 0;
      beginUpload();
      try {
        for (const f of files) {
          try {
            const rec = await uploadPrivateReceipt(f);
            art.receipts ??= [];
            art.receipts.push(rec);
            added++;
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
        if (added) {
          const saved = await markDirty('receipt-upload', { immediate: true });
          if (saved?.ok && !Store.dirty) showToast(`${added} Beleg(e) gespeichert.`);
          else showToast('Belegzuordnung noch nicht bestätigt.', { error: true });
        }
      } finally {
        receiptInp.value = '';
        endUpload();
        notifyRender();
      }
    });

    const receiptsList = el('div', { style: 'display:grid;gap:8px;margin-top:10px' });
    (art.receipts || []).forEach((rc, rIdx) => {
      const note = el('input', { type: 'text', placeholder: 'Notiz (z. B. Kaufdatum, Händler)…', value: rc.note || '', style: 'max-width:280px' });
      note.addEventListener('input', e => { rc.note = e.target.value; touchArticle(); });
      receiptsList.append(
        el('div', { class: 'actions-row', style: 'justify-content:space-between;padding:8px;border:1px solid var(--line);border-radius:8px' },
          el('div', {},
            el('strong', { style: 'font-size:13px', text: rc.name }),
            el('div', { class: 'tiny', text: `${rc.mime} · ${formatBytes(rc.bytes)}` })
          ),
          el('div', { class: 'actions-row' },
            note,
            el('button', {
              type: 'button',
              class: 'xs soft',
              text: 'Öffnen',
              onclick: async () => {
                try {
                  const url = await getMediaObjectUrl(rc.mediaId, 'orig');
                  if (rc.mime === 'application/pdf') {
                    openDialog(el('div', {},
                      el('div', { class: 'actions-row', style: 'justify-content:space-between;margin-bottom:8px' },
                        el('strong', { text: rc.name }),
                        el('button', { type: 'button', class: 'sm', text: 'Schließen', onclick: closeDialog })
                      ),
                      el('iframe', { src: url, style: 'width:100%;height:70vh;border:1px solid var(--line);border-radius:8px' })
                    ));
                  } else {
                    openDialog(el('div', {},
                      el('div', { class: 'actions-row', style: 'justify-content:space-between;margin-bottom:8px' },
                        el('strong', { text: rc.name }),
                        el('button', { type: 'button', class: 'sm', text: 'Schließen', onclick: closeDialog })
                      ),
                      el('img', { src: url, alt: rc.name, style: 'width:100%;max-height:70vh;object-fit:contain' })
                    ));
                  }
                } catch (err) {
                  showToast(err.message, { error: true });
                }
              }
            }),
            el('button', {
              type: 'button',
              class: 'xs danger',
              text: 'Entfernen',
              onclick: async () => {
                const rem = art.receipts.splice(rIdx, 1)[0];
                await markDirty('receipt-delete', { immediate: true });
                await removeMediaReferenceIfUnused(rem.mediaId);
                notifyRender();
              }
            })
          )
        )
      );
    });

    mainCol.append(
      el('div', { class: 'section-card' },
        el('h2', {}, el('span', { class: 'section-num', text: '04' }), 'Produktfotos verwalten'),
        el('p', { class: 'muted', text: 'Klick auf ein Foto öffnet die Großansicht. Bitte Seriennummern, Rechnungsetiketten oder Adressen vor dem Hochladen prüfen bzw. abdecken.' }),
        buildPhotoUploadDropzone(false),
        photosGrid
      ),
      el('div', { class: 'section-card' },
        el('h2', {}, el('span', { class: 'section-num', text: '🔒' }), 'Private Kaufbelege & Nachweise (PStTG / Garantie)'),
        el('div', { class: 'notice', style: 'margin-bottom:10px', text: 'Strikt privat: Belege (PDF oder Foto) werden serverseitig rollengetrennt verwaltet und niemals ins ChatGPT-Briefing, HTML-Dossier oder eBay-Foto-ZIP exportiert.' }),
        el('label', { class: 'dropzone', tabindex: '0' },
          el('strong', { text: 'Kaufbeleg / Rechnung hinzufügen (PDF, JPG, PNG)' }),
          el('span', { class: 'tiny', text: 'Ideal für PStTG-Nachweise bei Privatverkauf' }),
          receiptInp
        ),
        receiptsList
      )
    );
  }

  // --- TAB 3: RESULT, AUTO-PARSE, CASSINI LINTER & EBAY HTML ---
  if (Store.ui.editorTab === 'result') {
    art.result ??= {};
    const rawAiArea = el('textarea', {
      id: 'res-raw-ai',
      style: 'min-height:130px',
      placeholder: 'Hier die komplette Antwort von ChatGPT einfügen…'
    }, art.result.rawAiResponse || '');
    rawAiArea.addEventListener('input', e => { art.result.rawAiResponse = e.target.value; touchArticle(); });

    const ebayTitleInp = el('input', {
      type: 'text',
      id: 'res-ebay-title',
      placeholder: 'z. B. Logitech MX Master 3S Kabellose Maus Graphit Bluetooth USB-C Sehr gut',
      value: art.result.ebayTitle || ''
    });

    const cassiniMetaHost = el('div', { id: 'res-cassini-host' });
    const htmlPreviewHost = el('div', { id: 'res-html-preview-host' });

    const descPlainArea = el('textarea', {
      id: 'res-desc-plain',
      style: 'min-height:160px',
      placeholder: 'Verkaufsbeschreibung (Klartext oder mit - Stichpunkten)…'
    }, art.result.descriptionPlain || '');

    const bulletsArea = el('textarea', {
      id: 'res-bullets',
      placeholder: '- Stichpunkt 1\n- Stichpunkt 2'
    }, art.result.bulletsText || '');

    const kleinanzeigenArea = el('textarea', {
      id: 'res-kleinanzeigen',
      placeholder: 'Optionale Kurzfassung für Kleinanzeigen…'
    }, art.result.kleinanzeigenText || '');

    const questionsArea = el('textarea', {
      id: 'res-questions',
      placeholder: 'Rückfragen von ChatGPT (werden nicht veröffentlicht)…'
    }, art.result.aiQuestions || '');

    function refreshResultLinters() {
      const lint = lintEbayTitle(art.result.ebayTitle, art.fields);
      const pct = Math.min(100, Math.round((lint.length / 80) * 100));
      const barCls = lint.length > 80 ? 'danger' : (lint.warnings.length ? 'warn' : (lint.length > 0 ? 'ok' : ''));
      cassiniMetaHost.replaceChildren(
        el('div', { class: 'cassini-meter' },
          el('span', { text: `${lint.length} / 80 Zeichen (${lint.remaining >= 0 ? `noch ${lint.remaining} frei` : `${Math.abs(lint.remaining)} zu viel!`})` }),
          el('span', { class: 'tiny muted', text: `Mobil-Vorschau (55 Z.): ${lint.mobilePreview || '—'}` })
        ),
        el('div', { class: `progress-bar ${barCls}` }, el('span', { style: `width:${pct}%` })),
        ...lint.errors.map(msg => el('div', { class: 'notice danger', style: 'margin-top:6px', text: msg })),
        ...lint.warnings.map(msg => el('div', { class: 'notice warn', style: 'margin-top:6px', text: msg }))
      );

      const htmlRes = lintAndBuildEbayHtml(art.result.descriptionPlain, art.result.bulletsText);
      art.result.descriptionHtml = htmlRes.html;
      const frame = el('div', { class: `ebay-preview-frame ${Store.ui.previewMobile ? 'mobile' : ''}` });
      const bodyPreview = el('div');
      bodyPreview.innerHTML = htmlRes.html || '<p class="muted">Noch kein Beschreibungstext vorhanden.</p>';
      frame.append(
        el('div', { class: 'eyebrow', text: Store.ui.previewMobile ? 'EBAY MOBIL-VORSCHAU (360 PX)' : 'EBAY DESKTOP-VORSCHAU' }),
        el('h3', { style: 'margin-top:6px', text: art.result.ebayTitle || cleanFieldValue(art.fields.title) || 'eBay-Titel' }),
        bodyPreview
      );

      htmlPreviewHost.replaceChildren(
        ...htmlRes.securityIssues.map(iss => el('div', { class: 'notice danger', style: 'margin-bottom:8px', text: `Technik/Sicherheit: ${iss}` })),
        ...htmlRes.policyWarnings.map(w => el('div', { class: 'notice warn', style: 'margin-bottom:8px', text: `eBay-Hinweis: ${w}` })),
        htmlRes.compliant && htmlRes.html ? el('div', { class: 'notice ok', style: 'margin-bottom:8px', text: 'Technisch statisches HTML & lokale Grundsatzprüfung ohne Befund (Beschreibung + Highlights geprüft; finale Kontrolle direkt in eBay durchführen).' }) : null,
        frame
      );
    }

    ebayTitleInp.addEventListener('input', e => {
      art.result.ebayTitle = e.target.value;
      art.result.updatedAt = new Date().toISOString();
      refreshResultLinters();
      touchArticle();
    });
    descPlainArea.addEventListener('input', e => {
      art.result.descriptionPlain = e.target.value;
      art.result.updatedAt = new Date().toISOString();
      refreshResultLinters();
      touchArticle();
    });
    bulletsArea.addEventListener('input', e => {
      art.result.bulletsText = e.target.value;
      art.result.updatedAt = new Date().toISOString();
      refreshResultLinters();
      touchArticle();
    });
    kleinanzeigenArea.addEventListener('input', e => {
      art.result.kleinanzeigenText = e.target.value;
      touchArticle();
    });
    questionsArea.addEventListener('input', e => {
      art.result.aiQuestions = e.target.value;
      touchArticle();
    });

    refreshResultLinters();

    const copyText = async (txt, msg) => {
      try {
        await navigator.clipboard.writeText(txt);
        showToast(msg);
      } catch {
        showToast('Kopieren nicht erlaubt – bitte manuell markieren.', { error: true });
      }
    };

    mainCol.append(
      el('div', { class: 'section-card' },
        el('h2', {}, el('span', { class: 'section-num', text: 'KI' }), 'ChatGPT-Antwort rückimportieren'),
        el('p', { class: 'muted', text: 'Füge die Antwort von ChatGPT komplett hier ein. Der Parser trennt automatisch Titel, Beschreibung, Highlights, Merkmale, Kleinanzeigen und Rückfragen.' }),
        rawAiArea,
        el('div', { class: 'actions-row', style: 'margin-top:10px' },
          el('button', {
            type: 'button',
            class: 'primary',
            id: 'res-parse-btn',
            text: 'Antwort automatisch aufteilen & übernehmen',
            onclick: () => {
              const parsed = parseAiResponse(rawAiArea.value);
              if (parsed.ebayTitle) {
                art.result.ebayTitle = parsed.ebayTitle;
                ebayTitleInp.value = parsed.ebayTitle;
              }
              if (parsed.descriptionPlain) {
                art.result.descriptionPlain = parsed.descriptionPlain;
                descPlainArea.value = parsed.descriptionPlain;
              }
              if (parsed.bulletsText) {
                art.result.bulletsText = parsed.bulletsText;
                bulletsArea.value = parsed.bulletsText;
              }
              if (parsed.kleinanzeigenText) {
                art.result.kleinanzeigenText = parsed.kleinanzeigenText;
                kleinanzeigenArea.value = parsed.kleinanzeigenText;
              }
              if (parsed.aiQuestions) {
                art.result.aiQuestions = parsed.aiQuestions;
                questionsArea.value = parsed.aiQuestions;
              }
              if (parsed.specifics.length) {
                art.specifics ??= [];
                for (const sp of parsed.specifics) {
                  if (!art.specifics.some(x => x.key.toLowerCase() === sp.key.toLowerCase())) {
                    art.specifics.push(sp);
                  }
                }
              }
              art.result.updatedAt = new Date().toISOString();
              if (art.status === 'entwurf' || art.status === 'bereit_ki') {
                art.status = 'text_fertig';
                statusSel.value = 'text_fertig';
              }
              refreshResultLinters();
              touchArticle('ai-parse');
              showToast(`KI-Antwort übernommen${parsed.specifics.length ? ` (+${parsed.specifics.length} Artikelmerkmale)` : ''}.`);
            }
          })
        )
      ),

      el('div', { class: 'section-card' },
        el('h2', {}, el('span', { class: 'section-num', text: 'SEO' }), 'Finaler eBay-Titel & Beschreibung'),
        el('div', { class: 'fields-grid' },
          el('div', { class: 'field field-full' },
            el('div', { class: 'actions-row', style: 'justify-content:space-between' },
              el('label', { for: 'res-ebay-title', text: 'eBay-Titel (max. 80 Zeichen)' }),
              el('button', { type: 'button', class: 'xs soft', text: 'Titel kopieren', onclick: () => copyText(art.result.ebayTitle || '', 'eBay-Titel kopiert.') })
            ),
            ebayTitleInp,
            cassiniMetaHost
          ),
          el('div', { class: 'field field-full' },
            el('div', { class: 'actions-row', style: 'justify-content:space-between' },
              el('label', { for: 'res-desc-plain', text: 'Verkaufsbeschreibung' }),
              el('div', { class: 'actions-row' },
                el('button', { type: 'button', class: 'xs soft', text: 'Reintext kopieren', onclick: () => copyText(art.result.descriptionPlain || '', 'Beschreibung (Reintext) kopiert.') }),
                el('button', { type: 'button', class: 'xs primary', text: 'eBay-HTML kopieren', onclick: () => copyText(art.result.descriptionHtml || '', 'Statisches eBay-HTML kopiert.') })
              )
            ),
            descPlainArea
          ),
          el('div', { class: 'field' }, el('label', { for: 'res-bullets', text: 'Highlights / Lieferumfang' }), bulletsArea),
          el('div', { class: 'field' },
            el('div', { class: 'actions-row', style: 'justify-content:space-between' },
              el('label', { for: 'res-kleinanzeigen', text: 'Kleinanzeigen-Kurztext' }),
              el('button', { type: 'button', class: 'xs', text: 'Kopieren', onclick: () => copyText(art.result.kleinanzeigenText || '', 'Kleinanzeigen-Text kopiert.') })
            ),
            kleinanzeigenArea
          ),
          el('div', { class: 'field field-full' }, el('label', { for: 'res-questions', text: 'Rückfragen von ChatGPT (nur intern)' }), questionsArea)
        )
      ),

      el('div', { class: 'section-card' },
        el('div', { class: 'actions-row', style: 'justify-content:space-between;margin-bottom:10px' },
          el('h2', { style: 'margin:0', text: 'eBay-HTML-Prüfer & Vorschau' }),
          el('div', { class: 'actions-row' },
            el('button', { type: 'button', class: `xs ${!Store.ui.previewMobile ? 'primary' : ''}`, text: 'Desktop', onclick: () => { Store.ui.previewMobile = false; notifyRender(); } }),
            el('button', { type: 'button', class: `xs ${Store.ui.previewMobile ? 'primary' : ''}`, text: 'Mobil (360px)', onclick: () => { Store.ui.previewMobile = true; notifyRender(); } })
          )
        ),
        htmlPreviewHost
      )
    );
  }

  // --- TAB 4: LISTING, PRICE, REFUNDS & TRACKING ---
  if (Store.ui.editorTab === 'listing') {
    art.listing ??= {};
    const setNum = (key, raw) => {
      const cleaned = String(raw || '').replace(',', '.').trim();
      art.listing[key] = cleaned === '' ? null : (Number.isFinite(Number(cleaned)) ? Number(cleaned) : null);
      touchArticle();
    };

    const outcomeSel = el('select', { id: 'lst-outcome' },
      ...SALE_OUTCOME_OPTIONS.map(o => el('option', { value: o.id, text: o.label, selected: (art.listing.saleOutcome || 'normal') === o.id }))
    );
    outcomeSel.addEventListener('change', e => {
      art.listing.saleOutcome = e.target.value;
      if (art.listing.saleOutcome === 'cancelled') {
        art.status = 'storniert';
        statusSel.value = 'storniert';
      }
      touchArticle('sale-outcome');
      notifyRender();
    });

    mainCol.append(
      el('div', { class: 'section-card' },
        el('h2', {}, el('span', { class: 'section-num', text: '€' }), 'Verkaufsdaten, Erstattungen, Gebühren & Sendungsverfolgung'),
        el('p', { class: 'muted', text: 'Interne Verkaufsdaten für dein Dashboard, den CSV-Export und die PStTG-Jahresübersicht (niemals im ChatGPT-Briefing).' }),
        el('div', { class: 'fields-grid' },
          makeField({ id: 'lst-url', label: 'Eigenes Live-eBay-Angebot (URL)', type: 'url', value: art.listing.ebayLiveUrl || '', full: true, placeholder: 'https://www.ebay.de/itm/…', onInput: v => { art.listing.ebayLiveUrl = v; touchArticle(); } }),
          makeField({ id: 'lst-listedAt', label: 'Eingestellt am', type: 'date', value: art.listing.listedAt || '', onInput: v => { art.listing.listedAt = v; touchArticle(); } }),
          makeField({ id: 'lst-soldAt', label: 'Verkauft am (Pflicht für PStTG-Jahr)', type: 'date', value: art.listing.soldAt || '', onInput: v => { art.listing.soldAt = v; touchArticle(); } }),
          el('div', { class: 'field' }, el('label', { for: 'lst-outcome', text: 'Verkaufsergebnis / Storno' }), outcomeSel),
          makeField({ id: 'lst-ask', label: 'Wunschpreis (€)', type: 'number', value: art.listing.askingPriceEur ?? '', placeholder: 'z. B. 180', onInput: v => setNum('askingPriceEur', v) }),
          makeField({ id: 'lst-sold', label: 'Erzielter Verkaufspreis (€)', type: 'number', value: art.listing.soldPriceEur ?? '', placeholder: 'z. B. 165', onInput: v => setNum('soldPriceEur', v) }),
          makeField({ id: 'lst-ship', label: 'Vom Käufer gezahlter Versand (€)', type: 'number', value: art.listing.shippingChargedEur ?? '', placeholder: 'z. B. 5.49', onInput: v => setNum('shippingChargedEur', v) }),
          makeField({ id: 'lst-refund', label: 'Teilerstattung / Minderung (€)', type: 'number', value: art.listing.refundedEur ?? '', placeholder: '0.00', onInput: v => setNum('refundedEur', v) }),
          makeField({ id: 'lst-fees', label: 'Einbehaltene Plattformgebühren (€)', type: 'number', value: art.listing.feesEur ?? '', placeholder: '0.00', onInput: v => setNum('feesEur', v) }),
          makeField({ id: 'lst-seller-ship', label: 'Eigene Versand- & Verpackungskosten (€)', type: 'number', value: art.listing.sellerShippingCostEur ?? '', placeholder: 'z. B. 5.49', onInput: v => setNum('sellerShippingCostEur', v) }),
          makeField({ id: 'lst-track', label: 'Sendungsnummer', value: art.listing.trackingNumber || '', placeholder: 'z. B. 00340434...', onInput: v => { art.listing.trackingNumber = v; touchArticle(); } }),
          makeField({ id: 'lst-buyer', label: 'Private Abwicklungs- / Käufernotiz', type: 'area', value: art.listing.privateBuyerNote || '', full: true, placeholder: 'z. B. Zahlung erhalten am…, Abholung vereinbart für…', onInput: v => { art.listing.privateBuyerNote = v; touchArticle(); } })
        )
      )
    );
  }

  // --- STICKY RIGHT BRIEFING RAIL (WITH CENTRAL EXPORT BARRIER) ---
  updateLiveRail();

  const rail = el('aside', { class: 'card editor-rail' },
    el('div', { class: 'eyebrow', text: 'EXPORT & CHATGPT-ÜBERGABE' }),
    el('h2', { text: 'Dein Listing-Briefing' }),
    readinessTextEl,
    Store.uploadFailures.size ? el('div', { class: 'notice warn' }, `Offene fehlgeschlagene Foto-Uploads: ${Store.uploadFailures.size}.`, el('button', { type: 'button', text: 'Fehlversuche bewusst verwerfen', onclick: () => { if (window.confirm('Fehlende Fotos nicht exportieren?')) { Store.uploadFailures.clear(); notifyRender(); } } })) : null,
    el('div', { class: 'progress-bar', style: 'margin:6px 0 12px' }, readinessBarEl),
    el('div', { style: 'display:grid;gap:7px' },
      el('button', {
        type: 'button',
        class: 'primary',
        id: 'ed-copy-prompt',
        'data-export-barrier': '1',
        text: 'Prompt kopieren',
        onclick: async () => {
          try {
            const sync = await ensureExportReady('copy-prompt');
            await navigator.clipboard.writeText(await apiExportArticlePrompt(art.id, sync.revision));
            showToast('ChatGPT-Prompt in Zwischenablage kopiert.');
          } catch (err) {
            showToast(err.message || 'Bitte TXT-Export verwenden.', { error: true });
          }
        }
      }),
      el('button', {
        type: 'button',
        id: 'ed-export-zip',
        'data-export-barrier': '1',
        text: 'ChatGPT-Paket (.zip · serverseitig)',
        onclick: async () => {
          try {
            const sync = await ensureExportReady('article-zip');
            const bytes = await apiExportArticleZip({ articleId: art.id, expectedRevision: sync.revision, photosOnly: false });
            const fname = `${slugSegment(art.fields.title, 'artikel', 45)}-chatgpt-paket.zip`;
            downloadBytes(bytes, fname, 'application/zip');
            showToast('ChatGPT-ZIP heruntergeladen.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      }),
      el('button', {
        type: 'button',
        id: 'ed-export-ebay-photos',
        'data-export-barrier': '1',
        text: 'Nur eBay-Fotos (.zip · max. 24)',
        onclick: async () => {
          if (!(art.photos || []).length) {
            showToast('Noch keine Produktfotos vorhanden.');
            return;
          }
          try {
            const sync = await ensureExportReady('ebay-photos-zip');
            const bytes = await apiExportArticleZip({ articleId: art.id, expectedRevision: sync.revision, photosOnly: true });
            const fname = `${slugSegment(art.fields.title, 'artikel', 45)}-ebay-fotos.zip`;
            downloadBytes(bytes, fname, 'application/zip');
            showToast('eBay-Fotos-ZIP heruntergeladen.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      }),
      el('button', {
        type: 'button',
        id: 'ed-export-txt',
        'data-export-barrier': '1',
        text: 'ChatGPT-Datei (.txt)',
        onclick: async () => {
          try {
            const sync = await ensureExportReady('txt-export');
            const slug = slugSegment(art.fields.title, 'artikel', 45);
            downloadBytes(await apiExportArticlePrompt(art.id, sync.revision), `${slug}-chatgpt.txt`, 'text/plain;charset=utf-8');
            showToast('TXT-Briefing heruntergeladen.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      }),
      el('button', {
        type: 'button',
        id: 'ed-export-dossier',
        'data-export-barrier': '1',
        text: 'Eigenständiges Dossier (.html)',
        onclick: async () => {
          try {
            const sync = await ensureExportReady('dossier-export');
            const bytes = await apiExportArticleDossier(art.id, sync.revision);
            const slug = slugSegment(art.fields.title, 'artikel', 45);
            downloadBytes(bytes, `${slug}-dossier.html`, 'text/html;charset=utf-8');
            showToast('HTML-Dossier heruntergeladen.');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      }),
      el('a', {
        class: 'btn soft',
        href: 'https://chatgpt.com/',
        target: '_blank',
        rel: 'noopener noreferrer',
        text: 'ChatGPT öffnen ↗'
      })
    ),
    el('details', { open: 'true', style: 'margin-top:12px' },
      el('summary', { style: 'cursor:pointer;font-weight:600;font-size:13px', text: 'Live-Vorschau des Prompts' }),
      promptPreEl
    )
  );

  container.append(
    headerCard,
    el('div', { class: 'editor-grid' }, mainCol, rail)
  );
}
