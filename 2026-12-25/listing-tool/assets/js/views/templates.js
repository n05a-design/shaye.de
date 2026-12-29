// Listing Desk V2 Seller Profile, Templates & eBay.de Reference View

import {
  CATEGORY_GROUPS,
  EBAY_BEST_PRACTICES,
  getCategoryGroup,
  LENGTH_OPTIONS,
  OUTPUT_OPTIONS,
  SALE_TYPE_OPTIONS,
  SHIPPING_PRESETS,
  TONE_OPTIONS
} from '../catalog.js';
import { addHistoryEntry, createArticleRecord, markDirty, notifyRender, Store } from '../state.js';
import { el, showToast } from '../ui.js';

export function renderTemplates(container) {
  const state = Store.state;
  state.sellerProfile ??= {};
  const p = state.sellerProfile;
  const templates = state.templates || [];

  const hero = el('div', { class: 'hero-card' },
    el('div', { class: 'eyebrow', text: 'VERKÄUFERPROFIL, VORLAGEN & REGELN' }),
    el('h1', { text: 'Einmal festlegen, bei jedem Artikel nutzen.' }),
    el('p', { class: 'muted', text: 'Deine Standardwerte für Versand, Haushaltshinweis, Schreibstil und optionale Rechtstexte fließen automatisch in neue Artikel und ChatGPT-Briefings ein.' })
  );

  // Seller Profile Card
  const makeSel = (opts, val, onChange, id = '') => {
    const s = el('select', { id });
    for (const o of opts) {
      const value = typeof o === 'string' ? o : o.id;
      const label = typeof o === 'string' ? o : o.label;
      s.append(el('option', { value, text: label, selected: value === val }));
    }
    s.addEventListener('change', e => onChange(e.target.value));
    return s;
  };

  const locInp = el('input', { type: 'text', id: 'prof-location', value: p.location || '', placeholder: 'z. B. Stuttgart (ohne private Adresse)' });
  locInp.addEventListener('input', e => { p.location = e.target.value; markDirty('profile'); });

  const hhInp = el('input', { type: 'text', id: 'prof-household', value: p.householdNote || '', placeholder: 'z. B. Nichtraucherhaushalt, keine Haustiere' });
  hhInp.addEventListener('input', e => { p.householdNote = e.target.value; markDirty('profile'); });

  const shipNotesInp = el('textarea', { id: 'prof-shipnotes', placeholder: 'z. B. Sorgfältig gepolstert, Versand innerhalb 1–2 Werktagen' }, p.defaultShippingNotes || '');
  shipNotesInp.addEventListener('input', e => { p.defaultShippingNotes = e.target.value; markDirty('profile'); });

  const legalCb = el('input', { type: 'checkbox', id: 'prof-legal-cb', checked: Boolean(p.includeLegalDisclaimer) });
  legalCb.addEventListener('change', () => { p.includeLegalDisclaimer = legalCb.checked; markDirty('profile'); });

  const legalArea = el('textarea', { id: 'prof-legal-text' }, p.legalDisclaimerText || '');
  legalArea.addEventListener('input', e => { p.legalDisclaimerText = e.target.value; markDirty('profile'); });

  const gpsrMan = el('input', { type: 'text', value: p.gpsrManufacturer || '', placeholder: 'Nur bei gewerblichem Verkauf: Herstellername, Anschrift, E-Mail' });
  gpsrMan.addEventListener('input', e => { p.gpsrManufacturer = e.target.value; markDirty('profile'); });

  const gpsrEu = el('input', { type: 'text', value: p.gpsrEuResponsible || '', placeholder: 'Falls Hersteller außerhalb EU: EU-Verantwortliche Person' });
  gpsrEu.addEventListener('input', e => { p.gpsrEuResponsible = e.target.value; markDirty('profile'); });

  const profCard = el('div', { class: 'section-card', style: 'margin-bottom:16px' },
    el('h2', { text: 'Mein Verkäuferprofil (Standardwerte)' }),
    el('div', { class: 'fields-grid' },
      el('div', { class: 'field' }, el('label', { text: 'Standard-Verkaufsart' }), makeSel(SALE_TYPE_OPTIONS.filter(x => x !== 'Nicht angegeben'), p.sellerType || 'Privatverkauf', v => { p.sellerType = v; markDirty('profile'); notifyRender(); }, 'prof-seller-type')),
      el('div', { class: 'field' }, el('label', { for: 'prof-location', text: 'Standard-Abholort / Region' }), locInp),
      el('div', { class: 'field' }, el('label', { for: 'prof-household', text: 'Haushalts-Hinweis' }), hhInp),
      el('div', { class: 'field' }, el('label', { text: 'Standard-Versandart' }), makeSel(SHIPPING_PRESETS, p.defaultShippingPreset || 'dhl_paket_2kg', v => { p.defaultShippingPreset = v; markDirty('profile'); }, 'prof-ship-preset')),
      el('div', { class: 'field' }, el('label', { text: 'Standard-Schreibstil' }), makeSel(TONE_OPTIONS, p.defaultTone || TONE_OPTIONS[0], v => { p.defaultTone = v; markDirty('profile'); }, 'prof-tone')),
      el('div', { class: 'field' }, el('label', { text: 'Standard-Textlänge' }), makeSel(LENGTH_OPTIONS, p.defaultLength || LENGTH_OPTIONS[0], v => { p.defaultLength = v; markDirty('profile'); }, 'prof-length')),
      el('div', { class: 'field field-full' }, el('label', { for: 'prof-shipnotes', text: 'Standard-Abwicklungshinweise' }), shipNotesInp),
      el('div', { class: 'field field-full' },
        el('label', { text: 'Standardmäßig gewünschte ChatGPT-Ausgaben' }),
        el('div', { class: 'chips' },
          ...OUTPUT_OPTIONS.map(([k, label]) => {
            const cb = el('input', { type: 'checkbox', checked: (p.defaultOutputs || []).includes(k) });
            cb.addEventListener('change', () => {
              const cur = new Set(p.defaultOutputs || []);
              if (cb.checked) cur.add(k); else cur.delete(k);
              if (!cur.size) { cur.add('description'); cb.checked = true; }
              p.defaultOutputs = [...cur];
              markDirty('profile');
            });
            return el('label', { class: 'chip' }, cb, label);
          })
        )
      ),
      el('div', { class: 'field field-full' },
        el('label', { class: 'chip' }, legalCb, 'Privatverkauf-Haftungsausschluss standardmäßig im Briefing vorschlagen (Opt-in)'),
        legalArea,
        el('span', { class: 'hint', text: 'Orientierungstext inkl. gesetzlich erforderlicher Ausnahme für Körper/Leben/Gesundheit und grobe Fahrlässigkeit/Vorsatz. Keine Rechtsberatung.' })
      ),
      p.sellerType === 'Gewerblicher Verkauf' ? el('div', { class: 'field' }, el('label', { text: 'GPSR Herstellerdaten (gewerblich)' }), gpsrMan) : null,
      p.sellerType === 'Gewerblicher Verkauf' ? el('div', { class: 'field' }, el('label', { text: 'GPSR EU-Verantwortlicher (gewerblich)' }), gpsrEu) : null
    ),
    el('div', { class: 'actions-row', style: 'margin-top:12px' },
      el('button', {
        type: 'button',
        class: 'primary',
        id: 'prof-save-btn',
        text: 'Verkäuferprofil speichern',
        onclick: async () => {
          await markDirty('profile-save', { immediate: true });
          showToast('Verkäuferprofil gespeichert.');
        }
      })
    )
  );

  // Templates Grid
  const tplGrid = el('div', { class: 'article-cards', style: 'margin-bottom:16px' });
  for (const tpl of templates) {
    tplGrid.append(
      el('div', { class: 'card' },
        el('div', { class: 'eyebrow', text: getCategoryGroup(tpl.categoryGroup).label }),
        el('h3', { style: 'margin-top:4px', text: tpl.name }),
        el('p', { class: 'tiny', text: tpl.description || 'Ohne Beschreibung' }),
        el('div', { class: 'actions-row', style: 'margin-top:10px' },
          el('button', {
            type: 'button',
            class: 'sm primary',
            text: 'Artikel aus Vorlage starten →',
            onclick: () => {
              const art = createArticleRecord({ template: tpl });
              state.articles.unshift(art);
              Store.activeArticleId = art.id;
              Store.route = 'editor';
              Store.ui.editorTab = 'form';
              Store.ui.editorMode = 'full';
              addHistoryEntry('article_from_template', art.id, `Aus Vorlage „${tpl.name}“ erstellt`);
              markDirty('template-create');
              notifyRender();
            }
          }),
          !tpl.id.startsWith('tpl_') ? el('button', {
            type: 'button',
            class: 'xs danger',
            text: 'Löschen',
            onclick: () => {
              state.templates = state.templates.filter(t => t.id !== tpl.id);
              markDirty('template-delete');
              notifyRender();
            }
          }) : null
        )
      )
    );
  }

  // Save current article as template
  const tplNameInp = el('input', { type: 'text', placeholder: 'Name für neue Vorlage (z. B. Kameraobjektive)…', style: 'max-width:320px' });
  const tplSection = el('div', { class: 'section-card', style: 'margin-bottom:16px' },
    el('h2', { text: 'Artikel-Vorlagen' }),
    el('p', { class: 'muted', text: 'Starte neue Artikel mit vordefinierten Zustands-, Kategorie- und Hinweis-Feldern.' }),
    tplGrid,
    el('div', { class: 'actions-row' },
      tplNameInp,
      el('button', {
        type: 'button',
        class: 'soft',
        text: '+ Aktuellen Artikel als Vorlage speichern',
        onclick: () => {
          const cur = (state.articles || []).find(a => a.id === Store.activeArticleId);
          if (!cur) {
            showToast('Kein aktiver Artikel zum Speichern als Vorlage.', { error: true });
            return;
          }
          const name = tplNameInp.value.trim() || (cur.fields?.title ? `Vorlage: ${cur.fields.title}` : 'Eigene Vorlage');
          state.templates.push({
            id: 'custom_' + Math.random().toString(36).slice(2, 10),
            name,
            description: `Gruppe ${getCategoryGroup(cur.categoryGroup).label} · übernommen aus Artikel`,
            categoryGroup: cur.categoryGroup,
            fields: {
              category: cur.fields?.category || '',
              condition: cur.fields?.condition || 'Nicht angegeben',
              functionality: cur.fields?.functionality || 'Nicht angegeben',
              excluded: cur.fields?.excluded || '',
              shipping: cur.fields?.shipping || 'Versand oder Abholung',
              shippingPreset: cur.fields?.shippingPreset || 'dhl_paket_2kg',
              avoid: cur.fields?.avoid || ''
            },
            categoryFields: { ...(cur.categoryFields || {}) }
          });
          tplNameInp.value = '';
          markDirty('template-save');
          notifyRender();
          showToast(`Vorlage „${name}“ gespeichert.`);
        }
      })
    )
  );

  // Best Practices Reference
  const guideCard = el('div', { class: 'section-card' },
    el('h2', { text: 'eBay.de Wissensreferenz & Prüfpunkte' }),
    el('div', { class: 'fields-grid' },
      ...EBAY_BEST_PRACTICES.map(sec =>
        el('div', { class: 'card' },
          el('h3', { text: sec.title }),
          el('ul', { style: 'margin:6px 0 0 18px;padding:0;display:grid;gap:4px' },
            ...sec.points.map(pt => el('li', { class: 'tiny', style: 'color:var(--ink)', text: pt }))
          )
        )
      )
    )
  );

  container.append(hero, profCard, tplSection, guideCard);
}
