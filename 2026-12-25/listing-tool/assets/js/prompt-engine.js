// Listing Desk V2.0.1 Prompt Engine, Auto-Parser, Cassini Linter, eBay HTML Compliance, CSV Sanitizer & PStTG Stats
// Pure ES module (zero DOM dependency -> tested directly in Node.js and browser).

import { getCategoryGroup, getShippingPresetLabel, OUTPUT_OPTIONS } from './catalog.js';

const FILLER_WORDS = ['TOP', 'WOW', 'LOOK', 'L@@K', 'MEGA', 'SUPER', 'HAMMER', 'RAR', 'SELTEN', 'SCHNELL', 'ANGEBOT', 'GÜNSTIG'];

const TRANSLIT_MAP = {
  'ä': 'ae', 'Ä': 'ae',
  'ö': 'oe', 'Ö': 'oe',
  'ü': 'ue', 'Ü': 'ue',
  'ß': 'ss', 'ẞ': 'ss',
  'á': 'a', 'à': 'a', 'â': 'a', 'ã': 'a', 'å': 'a',
  'Á': 'a', 'À': 'a', 'Â': 'a', 'Ã': 'a', 'Å': 'a',
  'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e',
  'É': 'e', 'È': 'e', 'Ê': 'e', 'Ë': 'e',
  'í': 'i', 'ì': 'i', 'î': 'i', 'ï': 'i',
  'Í': 'i', 'Ì': 'i', 'Î': 'i', 'Ï': 'i',
  'ó': 'o', 'ò': 'o', 'ô': 'o', 'õ': 'o', 'ø': 'o',
  'Ó': 'o', 'Ò': 'o', 'Ô': 'o', 'Õ': 'o', 'Ø': 'o',
  'ú': 'u', 'ù': 'u', 'û': 'u',
  'Ú': 'u', 'Ù': 'u', 'Û': 'u',
  'ñ': 'n', 'Ñ': 'n', 'ç': 'c', 'Ç': 'c'
};

export function escHtml(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  }[c]));
}

export function safeHttpUrl(raw) {
  try {
    const u = new URL(String(raw || '').trim());
    return (u.protocol === 'http:' || u.protocol === 'https:') ? u.href : '';
  } catch {
    return '';
  }
}

export function cleanFieldValue(v) {
  const s = String(v ?? '').trim();
  return s === 'Nicht angegeben' ? '' : s;
}

/**
 * Deterministic ASCII slug segment — kept 100% identical to PHP PromptBuilder::slugSegment().
 */
export function slugSegment(raw, fallback = 'foto', maxLen = 40) {
  const noExt = String(raw || '').trim().replace(/\.[^.]*$/, '');
  let mapped = '';
  for (const ch of noExt) {
    mapped += TRANSLIT_MAP[ch] ?? ch;
  }
  const collapsed = mapped.toLowerCase().replace(/[^a-z0-9-]+/g, '-').replace(/-+/g, '-').replace(/^-+|-+$/g, '');
  const trimmed = maxLen > 0 ? collapsed.slice(0, maxLen).replace(/-+$/g, '') : collapsed;
  return trimmed || fallback;
}

/**
 * Builds an authoritative collision-free photo manifest matching PHP PromptBuilder::buildPhotoManifest().
 */
export function buildPhotoManifest(photos = [], mediaExtMap = {}) {
  const used = new Set();
  return (Array.isArray(photos) ? photos : []).map((p, idx) => {
    const mid = String(p?.mediaId || '');
    const origName = String(p?.name || 'foto.jpg');
    const rawExt = String(mediaExtMap[mid] || p?.ext || 'jpg').toLowerCase();
    const ext = ['jpg', 'png', 'webp', 'gif'].includes(rawExt) ? rawExt : 'jpg';
    const slug = slugSegment(origName, 'foto', 40);
    const prefix = `foto-${String(idx + 1).padStart(2, '0')}-${slug}`;
    let filename = `${prefix}.${ext}`;
    let n = 2;
    while (used.has(filename)) {
      filename = `${prefix}-${n}.${ext}`;
      n++;
    }
    used.add(filename);
    return {
      index: idx,
      mediaId: mid,
      filename,
      origName,
      tag: String(p?.tag || 'Sonstiges'),
      note: String(p?.note || ''),
      isCover: Boolean(p?.isCover)
    };
  });
}

export function photoFilename(photo, index, ext = 'jpg') {
  const cleanExt = ['jpg', 'png', 'webp', 'gif'].includes(String(ext).toLowerCase()) ? String(ext).toLowerCase() : 'jpg';
  const slug = slugSegment(photo?.name || 'foto', 'foto', 40);
  return `foto-${String(index + 1).padStart(2, '0')}-${slug}.${cleanExt}`;
}

export function computeReadiness(article) {
  const f = article?.fields || {};
  const checks = [
    Boolean(cleanFieldValue(f.title)),
    Boolean(cleanFieldValue(f.url) || cleanFieldValue(f.referenceNotes)),
    Boolean(cleanFieldValue(f.condition)),
    Boolean(cleanFieldValue(f.functionality)),
    Boolean(cleanFieldValue(f.wear) || cleanFieldValue(f.defects)),
    Boolean(cleanFieldValue(f.included) || cleanFieldValue(f.features)),
    Boolean(cleanFieldValue(f.shippingPreset) || cleanFieldValue(f.shipping)),
    Array.isArray(article?.photos) && article.photos.length > 0
  ];
  const score = checks.filter(Boolean).length;
  return {
    score,
    total: checks.length,
    percent: Math.round((score / checks.length) * 100)
  };
}

export function buildChatGptPrompt(article, sellerProfile = {}) {
  const f = article?.fields || {};
  const catGroup = getCategoryGroup(article?.categoryGroup);
  const manifest = buildPhotoManifest(article?.photos || []);
  const lines = [
    'AUFTRAG: Erstelle ein verkaufsstarkes, ehrliches eBay.de-Angebot auf Deutsch für meinen konkreten Artikel.',
    'Nutze meine Angaben, die separat angehängten eigenen Produktfotos und den Referenzlink (wenn abrufbar).',
    '',
    'VERBINDLICHE REGELN',
    '- Meine Angaben und Fotos betreffen exakt mein Exemplar; das Referenzangebot dient nur zur sachlichen Produktidentifikation. Übernimm weder fremden Zustand, Zubehör, Preis noch fremde Texte ungeprüft.',
    '- Trenne allgemeine Herstellerdaten vom konkreten Zustand meines Artikels. Keine erfundenen Daten, keine unbestätigten Funktionsversprechen, keine reißerischen Superlative.',
    '- Vorhandene Mängel fair und klar benennen; aus Fotos keine Funktion oder Echtheit ableiten. Leere Felder bedeuten „unbekannt“, nicht automatisch „nein“.',
    '- Keine personenbezogenen Daten, keine Adressen und keine ablesbaren Seriennummern aus Fotos übernehmen.',
    '- Titel-Regel (Cassini-SEO): maximal 80 Zeichen inkl. Leerzeichen, wichtigste Suchbegriffe nach links (Marke + Modell + Produktart + Merkmale + Farbe/Größe), keine Füllwörter (TOP, WOW, !!!).',
    '- HTML-/Text-Regel: Keine externen Links, keine E-Mail-Adressen, keine Telefonnummern, keine aktiven Inhalte.',
    '- Eigene Notizen haben bei Widersprüchen Vorrang, sofern sie sachlich korrekt sind.',
    ''
  ];

  const appendGroup = (heading, entries) => {
    const clean = entries.filter(([, val]) => Boolean(val));
    if (!clean.length) return;
    lines.push(heading);
    for (const [label, val] of clean) {
      lines.push(`${label}: ${val}`);
    }
    lines.push('');
  };

  appendGroup('PRODUKT & REFERENZ', [
    ['Artikelbezeichnung / Modell', cleanFieldValue(f.title)],
    ['Produktgruppe', catGroup.label],
    ['eBay-Referenzlink', cleanFieldValue(f.url)],
    ['Produktdaten aus Referenzangebot', cleanFieldValue(f.referenceNotes)],
    ['Marke / Hersteller', cleanFieldValue(f.brand)],
    ['Kategorie', cleanFieldValue(f.category)],
    ['Modellnummer / Variante', cleanFieldValue(f.variant)],
    ['EAN / MPN / ISBN', cleanFieldValue(f.identifier)]
  ]);

  const catExtras = (catGroup.extraFields || []).map(ef => [
    ef.label,
    cleanFieldValue(article?.categoryFields?.[ef.key])
  ]);

  appendGroup('ZUSTAND & FUNKTION', [
    ['Allgemeiner Zustand', cleanFieldValue(f.condition)],
    ['Funktionsstatus', cleanFieldValue(f.functionality)],
    ['Gebrauchsspuren / optischer Zustand', cleanFieldValue(f.wear)],
    ['Mängel / fehlende Teile', cleanFieldValue(f.defects)],
    ['Alter / Nutzung / Vorgeschichte', cleanFieldValue(f.history)],
    ...catExtras
  ]);

  const specText = Array.isArray(article?.specifics) && article.specifics.length
    ? article.specifics.map(s => `${s.key}: ${s.value}`).join(' | ')
    : '';

  appendGroup('DETAILS & LIEFERUMFANG', [
    ['Besonderheiten / Verkaufsargumente', cleanFieldValue(f.features)],
    ['Maße / Material / technische Daten', cleanFieldValue(f.specs)],
    ['Erfasste Artikelmerkmale', specText],
    ['Im Lieferumfang enthalten', cleanFieldValue(f.included)],
    ['Ausdrücklich nicht enthalten', cleanFieldValue(f.excluded)],
    ['Verpackung / Nachweise (für Text)', cleanFieldValue(f.documents)]
  ]);

  const shipPresetLabel = getShippingPresetLabel(f.shippingPreset);
  appendGroup('VERKAUF & ABWICKLUNG', [
    ['Verkaufsart', cleanFieldValue(f.saleType)],
    ['Haushalt / Kontext', cleanFieldValue(sellerProfile.householdNote)],
    ['Übergabe', cleanFieldValue(f.shipping)],
    ['Versandart', shipPresetLabel],
    ['Versandkosten-Angabe', cleanFieldValue(f.shippingCost)],
    ['Preisidee (nur Kontext, nicht in Beschreibung drucken)', cleanFieldValue(f.price)],
    ['Abholort / Region', cleanFieldValue(f.location)],
    ['Abwicklung / Versandhinweise', cleanFieldValue(f.saleNotes)],
    ['Rechtlicher Hinweis (nur falls gewünscht)', f.includeLegalDisclaimer ? cleanFieldValue(sellerProfile.legalDisclaimerText) : '']
  ]);

  if (cleanFieldValue(f.saleType) === 'Gewerblicher Verkauf') {
    appendGroup('GPSR / PRODUKTSICHERHEIT (GEWERBLICH)', [
      ['Herstellerangaben', cleanFieldValue(sellerProfile.gpsrManufacturer)],
      ['EU-Verantwortliche Person', cleanFieldValue(sellerProfile.gpsrEuResponsible)],
      ['Warn-/Sicherheitshinweise', cleanFieldValue(f.gpsrNotes || sellerProfile.gpsrSafetyNote)]
    ]);
  }

  appendGroup('TEXT-BRIEFING', [
    ['Schreibstil', cleanFieldValue(f.tone)],
    ['Textlänge', cleanFieldValue(f.length)],
    ['Eigene Notizen / Prioritäten', cleanFieldValue(f.notes)],
    ['Nicht erwähnen / vermeiden', cleanFieldValue(f.avoid)]
  ]);

  lines.push('EIGENE PRODUKTFOTOS (Hinweis: Private Kaufbelege sind nicht beigefügt)');
  if (manifest.length) {
    manifest.forEach(pm => {
      const tag = pm.tag ? `[${pm.tag}]` : '';
      const cover = pm.isCover ? '(Titelbild)' : '';
      const note = pm.note?.trim() ? `— ${pm.note.trim()}` : '';
      const parts = [pm.filename, cover, tag, note].filter(Boolean);
      lines.push(`${pm.index + 1}. ${parts.join(' ')}`);
    });
  } else {
    lines.push('Keine Fotos im Briefing hinterlegt.');
  }
  lines.push('');

  const requested = Array.isArray(article?.outputs) && article.outputs.length ? article.outputs : ['title', 'description'];
  lines.push('GEWÜNSCHTE AUSGABE & FORMAT (bitte exakt mit diesen Trennmarken antworten)');
  for (const [k, label] of OUTPUT_OPTIONS) {
    if (requested.includes(k)) {
      lines.push(`- ${label}`);
    }
  }
  lines.push('');
  lines.push('Nutze für deine Antwort exakt diese Abschnitts-Überschriften (nicht benötigte Abschnitte einfach weglassen):');
  if (requested.includes('title')) lines.push('=== EBAY-TITEL ===');
  if (requested.includes('description')) lines.push('=== VERKAUFSBESCHREIBUNG ===');
  if (requested.includes('bullets')) lines.push('=== HIGHLIGHTS ===');
  if (requested.includes('specifics')) lines.push('=== ARTIKELMERKMALE ===');
  if (requested.includes('kleinanzeigen')) lines.push('=== KLEINANZEIGEN ===');
  if (requested.includes('questions')) lines.push('=== RÜCKFRAGEN ===');

  return lines.join('\n');
}

export function parseAiResponse(rawText) {
  const text = String(rawText || '').replace(/\r\n/g, '\n').trim();
  const out = {
    ebayTitle: '',
    descriptionPlain: '',
    bulletsText: '',
    kleinanzeigenText: '',
    aiQuestions: '',
    specifics: []
  };
  if (!text) return out;

  const markers = [
    { key: 'title', re: /^(?:===|#+\s*|\*\*)?\s*(?:eBay[-\s]?Titel|Titel(?:\s*\(.*?\))?)\s*(?:===|\*\*)?\s*:?\s*$/im },
    { key: 'description', re: /^(?:===|#+\s*|\*\*)?\s*(?:Verkaufsbeschreibung|Beschreibung|Angebotstext)\s*(?:===|\*\*)?\s*:?\s*$/im },
    { key: 'bullets', re: /^(?:===|#+\s*|\*\*)?\s*(?:Highlights(?:\s*(?:&|und)\s*Lieferumfang)?|Stichpunkte)\s*(?:===|\*\*)?\s*:?\s*$/im },
    { key: 'specifics', re: /^(?:===|#+\s*|\*\*)?\s*(?:(?:Vorschläge\s+für\s+)?(?:eBay[-\s]?)?Artikelmerkmale)\s*(?:===|\*\*)?\s*:?\s*$/im },
    { key: 'kleinanzeigen', re: /^(?:===|#+\s*|\*\*)?\s*(?:Kleinanzeigen(?:-Text|-Kurzfassung)?)\s*(?:===|\*\*)?\s*:?\s*$/im },
    { key: 'questions', re: /^(?:===|#+\s*|\*\*)?\s*(?:Offene\s+)?Rückfragen\s*(?:===|\*\*)?\s*:?\s*$/im }
  ];

  const lines = text.split('\n');
  const sections = [];
  let currentKey = 'description';
  let buf = [];

  const flush = () => {
    const content = buf.join('\n').trim();
    if (content) sections.push({ key: currentKey, content });
    buf = [];
  };

  for (const line of lines) {
    const trimmed = line.trim();
    const matched = markers.find(m => m.re.test(trimmed));
    if (matched) {
      flush();
      currentKey = matched.key;
      continue;
    }
    const inlineTitle = trimmed.match(/^(?:\*\*)?(?:eBay[-\s]?Titel|Titel)(?:\*\*)?\s*:\s*(.+)$/i);
    if (inlineTitle && !out.ebayTitle) {
      flush();
      out.ebayTitle = inlineTitle[1].replace(/^["„]|["“]$/g, '').trim();
      currentKey = 'description';
      continue;
    }
    buf.push(line);
  }
  flush();

  for (const sec of sections) {
    if (sec.key === 'title' && !out.ebayTitle) {
      out.ebayTitle = sec.content.split('\n')[0].replace(/^["„`]|["“`]$/g, '').trim();
    } else if (sec.key === 'description') {
      out.descriptionPlain = out.descriptionPlain ? `${out.descriptionPlain}\n\n${sec.content}` : sec.content;
    } else if (sec.key === 'bullets') {
      out.bulletsText = sec.content;
    } else if (sec.key === 'kleinanzeigen') {
      out.kleinanzeigenText = sec.content;
    } else if (sec.key === 'questions') {
      out.aiQuestions = sec.content;
    } else if (sec.key === 'specifics') {
      for (const row of sec.content.split('\n')) {
        const clean = row.replace(/^[-*•]\s*/, '').trim();
        const idx = clean.indexOf(':');
        if (idx > 0) {
          const k = clean.slice(0, idx).replace(/\*\*/g, '').trim();
          const v = clean.slice(idx + 1).trim();
          if (k && v) out.specifics.push({ key: k, value: v });
        }
      }
    }
  }

  if (!out.descriptionPlain && !out.ebayTitle) {
    out.descriptionPlain = text;
  }
  return out;
}

export function lintEbayTitle(title, fields = {}) {
  const clean = String(title || '').trim();
  const length = Array.from(clean).length;
  const warnings = [];
  const errors = [];

  if (length === 0) {
    warnings.push('Noch kein eBay-Titel eingetragen.');
  } else if (length > 80) {
    errors.push(`Titel ist ${length - 80} Zeichen zu lang (max. 80 Zeichen auf eBay.de).`);
  }

  const words = clean.split(/\s+/).filter(Boolean);
  const foundFillers = words.filter(w => FILLER_WORDS.includes(w.replace(/[!?.:,]+/g, '').toUpperCase()));
  if (foundFillers.length) {
    warnings.push(`Werbe-Füllwörter vermeiden: ${[...new Set(foundFillers)].join(', ')}`);
  }

  if (/[!]{2,}|[★☆✔✓🔥⚡]/.test(clean)) {
    warnings.push('Keine mehrfachen Ausrufezeichen oder Werbe-Sonderzeichen im Titel verwenden.');
  }

  const allCapsWords = words.filter(w => w.length >= 4 && w === w.toUpperCase() && /[A-ZÄÖÜ]/.test(w) && !/^(USB|HDMI|LED|OLED|SSD|HDD|WLAN|MP3|DVD|VHS|EAN|OVP|NEU)$/.test(w));
  if (allCapsWords.length >= 2) {
    warnings.push('Durchgehende Großschreibung (ALL CAPS) wirkt wie Spam.');
  }

  const brand = String(fields?.brand || '').trim();
  if (brand && clean && !clean.toLowerCase().slice(0, 35).includes(brand.toLowerCase())) {
    warnings.push(`Marke „${brand}“ besser in die ersten 55 Zeichen nach vorne setzen (Mobil-Ansicht).`);
  }

  return {
    length,
    max: 80,
    mobilePreview: Array.from(clean).slice(0, 55).join('') + (length > 55 ? '…' : ''),
    remaining: 80 - length,
    valid: length > 0 && length <= 80 && errors.length === 0,
    errors,
    warnings
  };
}

function scanTextForHtmlIssues(text, label, securityIssues, policyWarnings) {
  if (!text) return;
  if (/<\s*(script|svg|iframe|object|embed|applet|form|style|link|meta|base|audio|video)\b/i.test(text)) {
    securityIssues.push(`${label}: Unzulässige aktive/eingebettete HTML-Tags (<script>, <svg>, <iframe>, <style>, etc.) erkannt.`);
  }
  if (/\son[a-z]+\s*=/i.test(text)) {
    securityIssues.push(`${label}: Inline-Eventhandler (on*=) sind unzulässig.`);
  }
  if (/(?:javascript|vbscript|data)\s*:/i.test(text) || /expression\s*\(/i.test(text)) {
    securityIssues.push(`${label}: Gefährliche URI-/CSS-Ausdrücke (javascript:, data:, expression()) erkannt.`);
  }
  if (/https?:\/\/|www\./i.test(text)) {
    policyWarnings.push(`${label}: Externe URL/Webadresse erkannt — eBay-Grundsätze untersagen i. d. R. externe Links.`);
  }
  if (/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i.test(text)) {
    policyWarnings.push(`${label}: E-Mail-Adresse erkannt — Kontaktdaten dürfen nicht im Angebotstext stehen.`);
  }
  if (/(?:\+49|0049|0\d{2,4})[\s./-]?\d{4,}/i.test(text)) {
    policyWarnings.push(`${label}: Mögliche Telefonnummer erkannt — Kontaktdaten dürfen nicht im Angebotstext stehen.`);
  }
}

/**
 * Generates strictly escaped, static eBay HTML from BOTH description AND bullets,
 * separating technical HTML safety from eBay policy hints (LD201-008).
 */
export function lintAndBuildEbayHtml(rawTextOrHtml, bulletsText = '') {
  const source = String(rawTextOrHtml || '').trim();
  const bulletsClean = String(bulletsText || '').trim();
  const securityIssues = [];
  const policyWarnings = [];

  scanTextForHtmlIssues(source, 'Beschreibung', securityIssues, policyWarnings);
  scanTextForHtmlIssues(bulletsClean, 'Highlights/Lieferumfang', securityIssues, policyWarnings);

  const sanitizePlainSegment = raw => {
    // Strip any raw HTML tags first so no markup slips through, then escape & allow **bold**
    const stripped = String(raw || '')
      .replace(/<\s*(script|style|svg)[^>]*>[\s\S]*?<\/\s*\1\s*>/gi, ' ')
      .replace(/<[^>]+>/g, ' ')
      .replace(/\b(?:javascript|vbscript|data)\s*:/gi, '');
    return escHtml(stripped).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  };

  const blocks = [];
  const paragraphs = source
    .replace(/<\s*(script|style|svg)[^>]*>[\s\S]*?<\/\s*\1\s*>/gi, ' ')
    .replace(/<[^>]+>/g, ' ')
    .split(/\n{2,}/)
    .map(p => p.trim())
    .filter(Boolean);

  for (const para of paragraphs) {
    const lines = para.split('\n').map(l => l.trim()).filter(Boolean);
    if (lines.every(l => /^[-*•]\s+/.test(l))) {
      const items = lines.map(l => `  <li>${sanitizePlainSegment(l.replace(/^[-*•]\s+/, ''))}</li>`).join('\n');
      blocks.push(`<ul>\n${items}\n</ul>`);
    } else if (lines.length === 1 && /^#{1,3}\s+/.test(lines[0])) {
      blocks.push(`<h3>${sanitizePlainSegment(lines[0].replace(/^#{1,3}\s+/, ''))}</h3>`);
    } else {
      blocks.push(`<p>${lines.map(sanitizePlainSegment).join('<br>\n')}</p>`);
    }
  }

  if (bulletsClean) {
    const bLines = bulletsClean
      .replace(/<\s*(script|style|svg)[^>]*>[\s\S]*?<\/\s*\1\s*>/gi, ' ')
      .replace(/<[^>]+>/g, ' ')
      .split('\n')
      .map(l => l.replace(/^[-*•]\s*/, '').trim())
      .filter(Boolean);
    if (bLines.length) {
      blocks.push('<h3>Highlights &amp; Lieferumfang</h3>');
      blocks.push(`<ul>\n${bLines.map(l => `  <li>${sanitizePlainSegment(l)}</li>`).join('\n')}\n</ul>`);
    }
  }

  const technicalSafe = securityIssues.length === 0;
  const policyClean = policyWarnings.length === 0;
  const issues = [...securityIssues, ...policyWarnings];

  return {
    html: blocks.join('\n\n'),
    technicalSafe,
    policyClean,
    securityIssues,
    policyWarnings,
    issues,
    compliant: technicalSafe && policyClean
  };
}

export function buildArticleDossierHtml(article, sellerProfile = {}, photoDataUrls = []) {
  const f = article?.fields || {};
  const title = cleanFieldValue(f.title) || 'Unbenannter Artikel';
  const refUrl = safeHttpUrl(f.url);
  const manifest = buildPhotoManifest(article?.photos || []);
  const prompt = buildChatGptPrompt(article, sellerProfile);

  const photosHtml = manifest.map(pm => {
    const src = photoDataUrls[pm.index] || '';
    const imgTag = src ? `<img src="${escHtml(src)}" alt="${escHtml(pm.note || pm.origName)}">` : '<div class="missing">Vorschau separat im ZIP</div>';
    return `<figure>${imgTag}<figcaption>${escHtml(pm.filename)}${pm.tag ? ' · ' + escHtml(pm.tag) : ''}${pm.note ? ' · ' + escHtml(pm.note) : ''}</figcaption></figure>`;
  }).join('');

  return `<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${escHtml(title)} – Artikel-Dossier</title>
<style>
body{font:15px/1.55 system-ui,-apple-system,sans-serif;max-width:960px;margin:28px auto;padding:0 18px;color:#161e2b}
h1{font-size:28px;line-height:1.18;margin:6px 0 10px}
small,figcaption{color:#5b6677}
a{color:#2152cc}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f5f7;padding:16px;border-radius:8px;font:13px/1.5 ui-monospace,Consolas,monospace}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px}
figure{margin:0;break-inside:avoid}
img{width:100%;max-height:300px;object-fit:contain;background:#f4f5f7;border-radius:6px}
figcaption{font-size:12px;margin-top:4px;overflow-wrap:anywhere}
@media print{body{margin:0;padding:0}pre{background:none;padding:0}.grid{grid-template-columns:repeat(2,1fr)}}
</style>
</head>
<body>
<small>LISTING DESK V2 · ARTIKEL-DOSSIER · ${escHtml(new Date().toLocaleDateString('de-DE'))}</small>
<h1>${escHtml(title)}</h1>
${refUrl ? `<p>Referenz: <a href="${escHtml(refUrl)}" rel="noopener noreferrer">${escHtml(refUrl)}</a></p>` : ''}
<section><h2>ChatGPT-Briefing</h2><pre>${escHtml(prompt)}</pre></section>
<section><h2>Eigene Produktfotos (${manifest.length})</h2><div class="grid">${photosHtml || '<p>Keine Fotos hinterlegt.</p>'}</div></section>
<small>Hinweis: Private Kaufbelege und interne Preis-/Trackingdaten sind nicht Teil dieses Dossiers.</small>
</body>
</html>`;
}

/**
 * Computes annual PStTG (§ 4 Abs. 5, § 5 Abs. 2) orientation figures.
 * - Uses ONLY explicit listing.soldAt (NEVER falls back to updatedAt!).
 * - Excludes cancelled / fully reversed sales from salesCount & PStTG consideration.
 * - Separates gross sales, buyer shipping, refunds, platform fees, seller shipping costs, PStTG consideration, and net proceeds.
 */
export function computePsttgStats(articles = [], year = new Date().getFullYear()) {
  const yearPrefix = String(year);
  let salesCount = 0;
  let cancelledCount = 0;
  let missingSoldDateCount = 0;
  let grossSalesEur = 0;
  let shippingChargedEur = 0;
  let refundedEur = 0;
  let platformFeesEur = 0;
  let sellerShippingCostEur = 0;
  let activeCount = 0;
  let draftCount = 0;

  for (const a of articles) {
    if (a.status === 'eingestellt') activeCount++;
    if (a.status === 'entwurf' || a.status === 'bereit_ki' || a.status === 'text_fertig') draftCount++;

    const outcome = a.listing?.saleOutcome || (a.status === 'storniert' ? 'cancelled' : 'normal');
    const isCancelled = a.status === 'storniert' || outcome === 'cancelled';
    const hasSaleState = a.status === 'verkauft' || a.status === 'versendet' || Boolean(a.listing?.soldAt) || a.listing?.soldPriceEur != null;

    if (isCancelled) {
      if (String(a.listing?.soldAt || '').startsWith(yearPrefix) || (!a.listing?.soldAt && a.status === 'storniert')) {
        cancelledCount++;
      }
      continue;
    }

    if (!hasSaleState) continue;

    const soldDate = String(a.listing?.soldAt || '').trim();
    if (!/^\d{4}-\d{2}-\d{2}$/.test(soldDate)) {
      missingSoldDateCount++;
      continue;
    }
    if (!soldDate.startsWith(yearPrefix)) continue;

    salesCount++;
    grossSalesEur += Number(a.listing?.soldPriceEur || 0);
    shippingChargedEur += Number(a.listing?.shippingChargedEur || 0);
    refundedEur += Number(a.listing?.refundedEur || 0);
    platformFeesEur += Number(a.listing?.feesEur || 0);
    sellerShippingCostEur += Number(a.listing?.sellerShippingCostEur || 0);
  }

  const r2 = n => Math.round(n * 100) / 100;
  const grossTotalEur = r2(grossSalesEur + shippingChargedEur);
  // § 5 Abs. 2 PStTG: gezahlte/gutgeschriebene Vergütung abzüglich einbehaltener Gebühren und Erstattungen
  const psttgConsiderationEur = r2(Math.max(0, grossTotalEur - refundedEur - platformFeesEur));
  const netProceedsEur = r2(grossTotalEur - refundedEur - platformFeesEur - sellerShippingCostEur);

  return {
    year,
    salesCount,
    cancelledCount,
    missingSoldDateCount,
    salesLimit: 30,
    salesPercent: Math.min(100, Math.round((salesCount / 30) * 100)),
    grossSalesEur: r2(grossSalesEur),
    shippingChargedEur: r2(shippingChargedEur),
    grossTotalEur,
    refundedEur: r2(refundedEur),
    platformFeesEur: r2(platformFeesEur),
    sellerShippingCostEur: r2(sellerShippingCostEur),
    psttgConsiderationEur,
    grossRevenueEur: psttgConsiderationEur, // alias for UI readability
    revenueLimitEur: 2000,
    revenuePercent: Math.min(100, Math.round((psttgConsiderationEur / 2000) * 100)),
    feesEur: r2(platformFeesEur),
    netEur: netProceedsEur,
    netProceedsEur,
    thresholdReached: salesCount >= 30 || psttgConsiderationEur >= 2000,
    activeCount,
    draftCount
  };
}

/**
 * Neutralizes CSV/Spreadsheet formula injection per OWASP CSV Injection guidance (LD201-010).
 */
export function sanitizeCsvCell(val, { numeric = false } = {}) {
  if (val === null || val === undefined) return '""';
  if (numeric && typeof val === 'number' && Number.isFinite(val)) {
    return `"${String(val)}"`;
  }
  let s = String(val).replace(/\r\n/g, ' ').replace(/[\r\n]/g, ' ');
  const trimmedStart = s.replace(/^[\s\u00A0]+/, '');
  if (/^[=+\-@\t\uFF1D\uFF0B\uFF0D\uFF20]/.test(trimmedStart) || /^[\t]/.test(s)) {
    s = "'" + s;
  }
  return `"${s.replace(/"/g, '""')}"`;
}

export function buildSalesCsv(articles = []) {
  const header = [
    'ID', 'Status', 'Ergebnis', 'Artikelbezeichnung', 'Kategorie', 'Marke', 'Zustand',
    'Verkaufsdatum', 'Verkaufspreis_EUR', 'Kaeuferversand_EUR', 'Erstattung_EUR',
    'Plattformgebuehren_EUR', 'Eigene_Versandkosten_EUR', 'Sendungsnummer', 'Belege_Anzahl'
  ].map(h => sanitizeCsvCell(h)).join(';');

  const rows = articles.map(a => [
    sanitizeCsvCell(a.id),
    sanitizeCsvCell(a.status),
    sanitizeCsvCell(a.listing?.saleOutcome || 'normal'),
    sanitizeCsvCell(a.fields?.title || ''),
    sanitizeCsvCell(a.fields?.category || ''),
    sanitizeCsvCell(a.fields?.brand || ''),
    sanitizeCsvCell(a.fields?.condition || ''),
    sanitizeCsvCell(a.listing?.soldAt || ''),
    sanitizeCsvCell(a.listing?.soldPriceEur ?? '', { numeric: typeof a.listing?.soldPriceEur === 'number' }),
    sanitizeCsvCell(a.listing?.shippingChargedEur ?? '', { numeric: typeof a.listing?.shippingChargedEur === 'number' }),
    sanitizeCsvCell(a.listing?.refundedEur ?? '', { numeric: typeof a.listing?.refundedEur === 'number' }),
    sanitizeCsvCell(a.listing?.feesEur ?? '', { numeric: typeof a.listing?.feesEur === 'number' }),
    sanitizeCsvCell(a.listing?.sellerShippingCostEur ?? '', { numeric: typeof a.listing?.sellerShippingCostEur === 'number' }),
    sanitizeCsvCell(a.listing?.trackingNumber || ''),
    sanitizeCsvCell((a.receipts || []).length, { numeric: true })
  ].join(';'));

  return '\uFEFF' + [header, ...rows].join('\n');
}
