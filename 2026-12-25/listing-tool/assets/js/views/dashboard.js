// Listing Desk V2.0.1 Dashboard, Pipeline & PStTG Overview

import { apiExportBatchZip, downloadBytes } from '../api.js';
import { ARTICLE_STATUSES, getCategoryGroup, getStatusMeta } from '../catalog.js';
import { getMediaObjectUrl } from '../media.js';
import {
  buildSalesCsv,
  cleanFieldValue,
  computePsttgStats,
  computeReadiness
} from '../prompt-engine.js';
import { addHistoryEntry, createArticleRecord, ensureExportReady, markDirty, notifyRender, Store } from '../state.js';
import { el, formatDateDe, formatEur, showToast } from '../ui.js';

export function renderDashboard(container) {
  const state = Store.state;
  const articles = state.articles || [];
  const year = new Date().getFullYear();
  const stats = computePsttgStats(articles, year);

  const hero = el('div', { class: 'hero-card' },
    el('div', { class: 'eyebrow', text: 'ÜBERSICHT & VERKAUFSPIPELINE' }),
    el('h1', { text: 'Deine eBay-Artikel im Griff.' }),
    el('p', { class: 'muted', text: 'Erfasse Produkte unterwegs oder am Schreibtisch, erstelle ehrliche ChatGPT-Briefings und behalte Verkäufe, Erstattungen und PStTG-Orientierungswerte im Blick.' }),
    el('div', { class: 'actions-row', style: 'margin-top:12px' },
      el('button', {
        type: 'button',
        class: 'primary',
        id: 'dash-new-quick',
        text: '+ Schnellerfassung starten',
        onclick: () => {
          const art = createArticleRecord();
          state.articles.unshift(art);
          Store.activeArticleId = art.id;
          Store.ui.editorMode = 'quick';
          Store.ui.editorTab = 'form';
          Store.route = 'editor';
          addHistoryEntry('article_create', art.id, 'Neuer Artikel (Schnellerfassung)');
          markDirty('article-create');
          notifyRender();
        }
      }),
      el('button', {
        type: 'button',
        class: 'soft',
        id: 'dash-new-full',
        text: '+ Vollständiger Artikel',
        onclick: () => {
          const art = createArticleRecord();
          state.articles.unshift(art);
          Store.activeArticleId = art.id;
          Store.ui.editorMode = 'full';
          Store.ui.editorTab = 'form';
          Store.route = 'editor';
          addHistoryEntry('article_create', art.id, 'Neuer Artikel (Vollmodus)');
          markDirty('article-create');
          notifyRender();
        }
      }),
      el('button', {
        type: 'button',
        id: 'dash-csv-btn',
        'data-export-barrier': '1',
        text: 'Verkaufsliste (.csv)',
        onclick: async () => {
          if (!articles.length) {
            showToast('Noch keine Artikel vorhanden.');
            return;
          }
          try {
            await ensureExportReady('csv-export');
            downloadBytes(buildSalesCsv(articles), `listing-desk-uebersicht-${new Date().toISOString().slice(0, 10)}.csv`, 'text/csv;charset=utf-8');
            showToast('CSV-Übersicht exportiert (Formelschutz aktiv).');
          } catch (err) {
            showToast(err.message, { error: true });
          }
        }
      })
    )
  );

  const kpis = el('div', { class: 'kpi-grid' },
    el('div', { class: 'kpi-card' },
      el('div', { class: 'eyebrow', text: 'Artikel gesamt' }),
      el('div', { class: 'kpi-val', text: String(articles.length) }),
      el('div', { class: 'tiny', text: `${stats.draftCount} offen · ${stats.activeCount} aktiv · ${stats.cancelledCount} storniert` })
    ),
    el('div', { class: 'kpi-card' },
      el('div', { class: 'eyebrow', text: `PStTG Verkäufe ${year}` }),
      el('div', { class: 'kpi-val', text: `${stats.salesCount} / 30` }),
      el('div', { class: `progress-bar ${stats.salesPercent >= 85 ? 'warn' : ''}` }, el('span', { style: `width:${stats.salesPercent}%` })),
      el('div', { class: 'tiny', style: 'margin-top:4px', text: `${stats.salesPercent} % (§ 4 Abs. 5 PStTG, ohne Stornos)` })
    ),
    el('div', { class: 'kpi-card' },
      el('div', { class: 'eyebrow', text: `PStTG Vergütung ${year}` }),
      el('div', { class: 'kpi-val', text: formatEur(stats.psttgConsiderationEur) }),
      el('div', { class: `progress-bar ${stats.revenuePercent >= 85 ? 'warn' : ''}` }, el('span', { style: `width:${stats.revenuePercent}%` })),
      el('div', { class: 'tiny', style: 'margin-top:4px', text: `Grenze < 2.000 € (${stats.revenuePercent} %) · Brutto ${formatEur(stats.grossTotalEur)}` })
    ),
    el('div', { class: 'kpi-card' },
      el('div', { class: 'eyebrow', text: `Realer Netto-Erlös ${year}` }),
      el('div', { class: 'kpi-val', text: formatEur(stats.netProceedsEur) }),
      el('div', { class: 'tiny', text: `Gebühren ${formatEur(stats.platformFeesEur)} · Erstatt. ${formatEur(stats.refundedEur)} · Eig. Versand ${formatEur(stats.sellerShippingCostEur)}` })
    )
  );

  const psttgHint = el('div', {
    class: `notice ${stats.thresholdReached ? 'warn' : ''}`,
    style: 'margin-bottom:12px',
    text: stats.thresholdReached
      ? 'Orientierung (PStTG/DAC7): Eine der Freigrenzen (< 30 Verkäufe UND < 2.000 € Vergütung im Kalenderjahr nach § 4 Abs. 5 PStTG) ist erreicht bzw. überschritten. Dies ist eine reine Meldepflicht der Plattform, kein Verkaufsverbot und keine steuerliche Beratung.'
      : 'Orientierung (§ 4 Abs. 5, § 5 Abs. 2 PStTG): Stornierte Verkäufe werden herausgerechnet; gezählt werden nur Verkäufe mit explizitem Verkaufsdatum. Keine steuerliche oder rechtliche Beratung.'
  });

  const missingDateWarn = stats.missingSoldDateCount > 0
    ? el('div', {
      class: 'notice warn',
      style: 'margin-bottom:14px',
      text: `Hinweis: ${stats.missingSoldDateCount} verkaufte(r) Artikel haben noch kein explizites Verkaufsdatum („Verkauft am“) und werden in der PStTG-Jahresstatistik ${year} nicht mitgezählt.`
    })
    : null;

  const searchInp = el('input', {
    type: 'search',
    id: 'dash-search',
    placeholder: 'Artikel, Marke, Kategorie oder Notiz suchen…',
    value: Store.ui.searchQuery,
    style: 'max-width:340px'
  });
  searchInp.addEventListener('input', e => {
    Store.ui.searchQuery = e.target.value;
    renderFilteredArea();
  });

  const statusSel = el('select', { id: 'dash-status-filter', style: 'width:auto;min-width:170px' },
    el('option', { value: 'alle', text: 'Alle Status', selected: Store.ui.statusFilter === 'alle' }),
    ...ARTICLE_STATUSES.map(s => el('option', { value: s.id, text: s.label, selected: Store.ui.statusFilter === s.id }))
  );
  statusSel.addEventListener('change', e => {
    Store.ui.statusFilter = e.target.value;
    renderFilteredArea();
  });

  const viewToggle = el('div', { class: 'actions-row' },
    el('button', {
      type: 'button',
      class: `sm ${Store.ui.dashboardMode === 'cards' ? 'primary' : ''}`,
      text: 'Karten',
      onclick: () => { Store.ui.dashboardMode = 'cards'; notifyRender(); }
    }),
    el('button', {
      type: 'button',
      class: `sm ${Store.ui.dashboardMode === 'table' ? 'primary' : ''}`,
      text: 'Tabelle',
      onclick: () => { Store.ui.dashboardMode = 'table'; notifyRender(); }
    })
  );

  const filterBar = el('div', { class: 'filter-bar' },
    el('div', { class: 'actions-row', style: 'flex:1' }, searchInp, statusSel),
    viewToggle
  );

  const batchHost = el('div', { style: 'margin-bottom:12px' });
  const listHost = el('div');

  const getFiltered = () => {
    const q = Store.ui.searchQuery.trim().toLowerCase();
    return [...articles]
      .sort((a, b) => String(b.updatedAt || '').localeCompare(String(a.updatedAt || '')))
      .filter(a => {
        if (Store.ui.statusFilter !== 'alle' && a.status !== Store.ui.statusFilter) return false;
        if (!q) return true;
        const hay = `${a.fields?.title || ''} ${a.fields?.brand || ''} ${a.fields?.category || ''} ${a.fields?.notes || ''} ${a.result?.ebayTitle || ''}`.toLowerCase();
        return hay.includes(q);
      });
  };

  function renderBatchBar() {
    batchHost.replaceChildren();
    const count = Store.ui.selectedIds.size;
    if (count === 0) return;

    const statusPick = el('select', { style: 'width:auto' },
      ...ARTICLE_STATUSES.map(s => el('option', { value: s.id, text: s.label }))
    );

    batchHost.append(
      el('div', { class: 'card actions-row', style: 'padding:10px 14px;justify-content:space-between' },
        el('strong', { text: `${count} Artikel ausgewählt` }),
        el('div', { class: 'actions-row' },
          statusPick,
          el('button', {
            type: 'button',
            class: 'sm',
            text: 'Status setzen',
            onclick: () => {
              for (const a of articles) {
                if (Store.ui.selectedIds.has(a.id)) {
                  a.status = statusPick.value;
                  if (a.status === 'storniert' && a.listing) a.listing.saleOutcome = 'cancelled';
                  a.updatedAt = new Date().toISOString();
                }
              }
              addHistoryEntry('batch_status', '', `${count} Artikel auf Status ${statusPick.value} gesetzt`);
              markDirty('batch-status');
              notifyRender();
            }
          }),
          el('button', {
            type: 'button',
            class: 'sm primary',
            'data-export-barrier': '1',
            text: 'Sammel-ZIP exportieren',
            onclick: async () => {
              try {
                const sync = await ensureExportReady('batch-zip-export');
                const selectedIds = articles.filter(a => Store.ui.selectedIds.has(a.id)).map(a => a.id);
                const bytes = await apiExportBatchZip({ articleIds: selectedIds, expectedRevision: sync.revision });
                downloadBytes(bytes, `listing-desk-sammelpaket-${new Date().toISOString().slice(0, 10)}.zip`, 'application/zip');
                showToast(`Sammel-ZIP mit ${selectedIds.length} Artikeln heruntergeladen.`);
              } catch (err) {
                showToast(err.message, { error: true });
              }
            }
          }),
          el('button', {
            type: 'button',
            class: 'sm',
            text: 'Auswahl aufheben',
            onclick: () => { Store.ui.selectedIds.clear(); renderFilteredArea(); }
          })
        )
      )
    );
  }

  function openArticle(art) {
    Store.activeArticleId = art.id;
    Store.state.settings.lastArticleId = art.id;
    Store.route = 'editor';
    notifyRender();
  }

  function renderFilteredArea() {
    renderBatchBar();
    listHost.replaceChildren();
    const list = getFiltered();

    if (list.length === 0) {
      listHost.append(
        el('div', { class: 'card', style: 'text-align:center;padding:32px' },
          el('h3', { text: articles.length ? 'Keine passenden Artikel gefunden' : 'Noch keine Artikel angelegt' }),
          el('p', { class: 'muted', text: articles.length ? 'Passe Suche oder Statusfilter an.' : 'Lege deinen ersten Artikel an oder importiere ein Listing-Desk v1.1 JSON-Backup.' })
        )
      );
      return;
    }

    if (Store.ui.dashboardMode === 'table') {
      const tbl = el('table', { class: 'data-table' },
        el('thead', {},
          el('tr', {},
            el('th', { text: '' }),
            el('th', { text: 'Artikel' }),
            el('th', { text: 'Status' }),
            el('th', { text: 'Gruppe' }),
            el('th', { text: 'Fotos' }),
            el('th', { text: 'Preis / Erlös' }),
            el('th', { text: 'Verkauft am' })
          )
        ),
        el('tbody', {},
          ...list.map(a => {
            const st = getStatusMeta(a.status);
            const cb = el('input', { type: 'checkbox', checked: Store.ui.selectedIds.has(a.id), style: 'width:auto' });
            cb.addEventListener('change', () => {
              if (cb.checked) Store.ui.selectedIds.add(a.id);
              else Store.ui.selectedIds.delete(a.id);
              renderBatchBar();
            });
            return el('tr', {},
              el('td', {}, cb),
              el('td', {},
                el('button', {
                  type: 'button',
                  class: 'xs',
                  text: cleanFieldValue(a.fields?.title) || 'Unbenannter Artikel',
                  onclick: () => openArticle(a)
                })
              ),
              el('td', {}, el('span', { class: `badge ${st.id}`, text: st.label })),
              el('td', { text: getCategoryGroup(a.categoryGroup).label }),
              el('td', { class: 'tabular', text: `${(a.photos || []).length}` }),
              el('td', { class: 'tabular', text: a.listing?.soldPriceEur != null ? formatEur(a.listing.soldPriceEur) : (cleanFieldValue(a.fields?.price) || '—') }),
              el('td', { class: 'tabular', text: a.listing?.soldAt ? formatDateDe(a.listing.soldAt) : '—' })
            );
          })
        )
      );
      listHost.append(el('div', { class: 'card', style: 'overflow-x:auto' }, tbl));
      return;
    }

    const grid = el('div', { class: 'article-cards' });
    for (const a of list) {
      const st = getStatusMeta(a.status);
      const ready = computeReadiness(a);
      const title = cleanFieldValue(a.fields?.title) || 'Unbenannter Artikel';
      const cover = (a.photos || []).find(p => p.isCover) || a.photos?.[0] || null;
      const thumbBox = el('div', { class: 'art-thumb' },
        cover ? el('span', { class: 'tiny', text: 'Lade Bild…' }) : el('span', { class: 'tiny', text: 'Kein Foto' })
      );
      if (cover?.mediaId) {
        getMediaObjectUrl(cover.mediaId, 'thumb').then(url => {
          thumbBox.replaceChildren(el('img', { src: url, alt: title }));
        }).catch(() => {
          thumbBox.replaceChildren(el('span', { class: 'tiny', text: 'Bild nicht ladbar' }));
        });
      }

      const cb = el('input', { type: 'checkbox', checked: Store.ui.selectedIds.has(a.id), style: 'width:auto', 'aria-label': `Artikel ${title} auswählen` });
      cb.addEventListener('change', () => {
        if (cb.checked) Store.ui.selectedIds.add(a.id);
        else Store.ui.selectedIds.delete(a.id);
        renderBatchBar();
      });

      grid.append(
        el('article', { class: 'art-card' },
          thumbBox,
          el('div', { class: 'art-body' },
            el('div', { class: 'actions-row', style: 'justify-content:space-between' },
              el('span', { class: `badge ${st.id}`, text: st.label }),
              cb
            ),
            el('h3', { class: 'art-title', text: title }),
            el('div', { class: 'tiny', text: `${getCategoryGroup(a.categoryGroup).label} · ${(a.photos || []).length} Foto(s) · ${ready.score}/${ready.total} Punkte` }),
            el('div', { class: 'progress-bar' }, el('span', { style: `width:${ready.percent}%` })),
            el('div', { class: 'actions-row', style: 'margin-top:auto;padding-top:6px;justify-content:space-between' },
              el('span', { class: 'tiny tabular', text: formatDateDe(a.updatedAt) }),
              el('button', { type: 'button', class: 'sm soft', text: 'Bearbeiten →', onclick: () => openArticle(a) })
            )
          )
        )
      );
    }
    listHost.append(grid);
  }

  renderFilteredArea();
  container.append(hero, kpis, psttgHint, missingDateWarn, filterBar, batchHost, listHost);
}
