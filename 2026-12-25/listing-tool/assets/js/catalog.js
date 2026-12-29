// Listing Desk V2.0.1 Catalog & Domain Reference (eBay.de)

export const ARTICLE_STATUSES = [
  { id: 'entwurf', label: 'Entwurf', hint: 'Unvollständig / in Erfassung' },
  { id: 'bereit_ki', label: 'Bereit für ChatGPT', hint: 'Angaben & Fotos komplett' },
  { id: 'text_fertig', label: 'Text erstellt', hint: 'Titel & Beschreibung gespeichert' },
  { id: 'eingestellt', label: 'Auf eBay aktiv', hint: 'Angebot ist online' },
  { id: 'verkauft', label: 'Verkauft', hint: 'Zahlung / Abwicklung läuft' },
  { id: 'versendet', label: 'Versendet / Abgeschlossen', hint: 'Übergeben & erledigt' },
  { id: 'storniert', label: 'Storniert / Rückabgewickelt', hint: 'Kein meldepflichtiger Verkauf' },
  { id: 'archiviert', label: 'Archiviert', hint: 'Pausiert oder erledigt' }
];

export const SALE_OUTCOME_OPTIONS = [
  { id: 'normal', label: 'Regulärer Verkauf' },
  { id: 'partial_refund', label: 'Teilerstattung / Minderung' },
  { id: 'cancelled', label: 'Storniert / Vollständig erstattet' }
];

export const OUTPUT_OPTIONS = [
  ['title', 'eBay-Titel (max. 80 Zeichen, Cassini-SEO)'],
  ['description', 'Verkaufsbeschreibung (knackig & strukturiert)'],
  ['bullets', 'Highlights & Lieferumfang als Stichpunkte'],
  ['specifics', 'Vorschläge für eBay-Artikelmerkmale'],
  ['kleinanzeigen', 'Alternative Kurzfassung für Kleinanzeigen'],
  ['questions', 'Offene Rückfragen bei wesentlichen Unklarheiten']
];

export const PHOTO_TAGS = [
  'Titelbild',
  'Vorderseite',
  'Rückseite',
  'Detail / Mangel',
  'Lieferumfang',
  'Verpackung / OVP',
  'Typenschild / EAN',
  'Sonstiges'
];

export const SHIPPING_PRESETS = [
  { id: 'dhl_paeckchen_s', label: 'DHL Päckchen S (bis 2 kg, unversichert)', hint: '35 × 25 × 10 cm' },
  { id: 'dhl_paeckchen_m', label: 'DHL Päckchen M (bis 2 kg, unversichert)', hint: '60 × 30 × 15 cm' },
  { id: 'dhl_paket_2kg', label: 'DHL Paket 2 kg (versichert + Sendungsverfolgung)', hint: '60 × 30 × 15 cm' },
  { id: 'dhl_paket_5kg', label: 'DHL Paket 5 kg (versichert + Sendungsverfolgung)', hint: '120 × 60 × 60 cm' },
  { id: 'dhl_paket_10kg', label: 'DHL Paket 10 kg (versichert + Sendungsverfolgung)', hint: '120 × 60 × 60 cm' },
  { id: 'hermes_s', label: 'Hermes S-Paket (versichert, längste + kürzeste ≤ 50 cm)', hint: 'bis 25 kg' },
  { id: 'hermes_m', label: 'Hermes M-Paket (versichert, längste + kürzeste ≤ 80 cm)', hint: 'bis 25 kg' },
  { id: 'grossbrief', label: 'Deutsche Post Großbrief / Maxibrief', hint: 'Flache Artikel, Bücher, Kabel' },
  { id: 'warensendung', label: 'Deutsche Post Warensendung', hint: 'Günstig, längere Laufzeit' },
  { id: 'nur_abholung', label: 'Nur Abholung vor Ort', hint: 'Kein Versand' },
  { id: 'individuell', label: 'Individuell / siehe Hinweise', hint: '' }
];

export const CATEGORY_GROUPS = [
  {
    id: 'allgemein',
    label: 'Allgemein / Sonstiges',
    conditions: [
      'Nicht angegeben', 'Neu', 'Neu: Sonstige (siehe Artikelbeschreibung)',
      'Wie neu', 'Gebraucht', 'Sehr gut', 'Gut', 'Akzeptabel', 'Als Ersatzteil / defekt'
    ],
    extraFields: []
  },
  {
    id: 'elektronik',
    label: 'Elektronik & Technik',
    conditions: [
      'Nicht angegeben', 'Neu', 'Neu: Sonstige (ohne OVP / geöffnet)',
      'Generalüberholt / Refurbished', 'Gebraucht', 'Als Ersatzteil / defekt'
    ],
    extraFields: [
      { key: 'batteryHealth', label: 'Akku-Zustand / Laufzeit', placeholder: 'z. B. 92 % Kapazität, hält ca. 6 Std., oder Netzbetrieb' },
      { key: 'factoryReset', label: 'Werkseinstellungen / Account-Abmeldung', placeholder: 'z. B. zurückgesetzt, Apple-ID/Google-Konto entfernt' },
      { key: 'connectors', label: 'Anschlüsse / Softwarestand', placeholder: 'z. B. USB-C, HDMI 2.1, Firmware aktuell' }
    ]
  },
  {
    id: 'kleidung',
    label: 'Kleidung, Schuhe & Accessoires',
    conditions: [
      'Nicht angegeben', 'Neu mit Etikett', 'Neu ohne Etikett', 'Neu mit Mängeln',
      'Gebraucht: Hervorragend', 'Gebraucht: Gut', 'Gebraucht: Akzeptabel'
    ],
    extraFields: [
      { key: 'size', label: 'Größe / Passform', placeholder: 'z. B. M / EU 42 / W32 L32' },
      { key: 'material', label: 'Material / Pflegehinweis', placeholder: 'z. B. 100 % Baumwolle, 30 °C waschbar' },
      { key: 'measurements', label: 'Exakte Maße (cm)', placeholder: 'z. B. Achsel-zu-Achsel 54 cm, Länge 70 cm' }
    ]
  },
  {
    id: 'moebel',
    label: 'Möbel & Wohnen',
    conditions: [
      'Nicht angegeben', 'Neu', 'Neu: Sonstige / Ausstellungsstück',
      'Gebraucht', 'Mit Mängeln / Bastlerobjekt'
    ],
    extraFields: [
      { key: 'dimensions', label: 'Maße (B × H × T in cm)', placeholder: 'z. B. 160 × 75 × 80 cm' },
      { key: 'material', label: 'Material / Oberfläche', placeholder: 'z. B. Eiche massiv geölt, Metallgestell schwarz' },
      { key: 'disassemblable', label: 'Zerlegbarkeit / Transport', placeholder: 'z. B. Beine abschraubbar, passt in Kombi' },
      { key: 'pickupFloor', label: 'Abholhinweis (Etage / Aufzug)', placeholder: 'z. B. 2. OG mit Aufzug, Tragehilfe vor Ort' }
    ]
  },
  {
    id: 'sammler',
    label: 'Sammlerstücke, Spiele & Sets',
    conditions: [
      'Nicht angegeben', 'Neu / OVP versiegelt', 'Neu: Sonstige / geöffnet',
      'Gebraucht', 'Unvollständig / Konvolut'
    ],
    extraFields: [
      { key: 'edition', label: 'Auflage / Baujahr / Serie', placeholder: 'z. B. Erstauflage 2019, limitierte Edition' },
      { key: 'completeness', label: 'Vollständigkeit geprüft', placeholder: 'z. B. alle 1.240 Teile inkl. Anleitung nachgezählt' },
      { key: 'packagingCondition', label: 'Zustand von Karton / Siegel', placeholder: 'z. B. leichte Lagerspuren an den Ecken' }
    ]
  },
  {
    id: 'werkzeug',
    label: 'Werkzeug & Heimwerken',
    conditions: [
      'Nicht angegeben', 'Neu', 'Neu: Sonstige',
      'Gebraucht', 'Als Ersatzteil / defekt'
    ],
    extraFields: [
      { key: 'powerSupply', label: 'Antrieb / Spannung / Leistung', placeholder: 'z. B. 18 V Akku, 750 W Netzbetrieb' },
      { key: 'batterySystem', label: 'Akku-System / Kompatibilität', placeholder: 'z. B. Bosch Professional 18V (Solo ohne Akku)' },
      { key: 'accessoriesIncluded', label: 'Koffer / Aufsätze / Blätter', placeholder: 'z. B. inkl. L-BOXX und 3 Sägeblättern' }
    ]
  },
  {
    id: 'medien',
    label: 'Bücher, Platten, Games & Medien',
    conditions: [
      'Nicht angegeben', 'Neu', 'Wie neu', 'Sehr gut', 'Gut', 'Akzeptabel'
    ],
    extraFields: [
      { key: 'isbn', label: 'ISBN / Katalognummer / System', placeholder: 'z. B. ISBN 978-3-..., PS5 / Vinyl LP' },
      { key: 'language', label: 'Sprache / Ausgabe / USK', placeholder: 'z. B. Deutsch, Hardcover, 1. Auflage' },
      { key: 'mediaCondition', label: 'Seiten / Disc / Cover-Zustand', placeholder: 'z. B. keine Eselsohren, Disc ohne Kratzer' }
    ]
  }
];

export const FUNCTIONALITY_OPTIONS = [
  'Nicht angegeben',
  'Voll funktionsfähig (getestet)',
  'Teilweise getestet',
  'Nicht getestet',
  'Eingeschränkt funktionsfähig',
  'Defekt',
  'Nicht relevant'
];

export const TONE_OPTIONS = [
  'Knackig, sachlich und ansprechend',
  'Professionell und hochwertig',
  'Locker und sympathisch',
  'Technisch und präzise',
  'Besonders kurz und direkt'
];

export const LENGTH_OPTIONS = [
  'Kompakt (ca. 60–120 Wörter)',
  'Sehr kurz (ca. 30–60 Wörter)',
  'Ausführlicher (ca. 120–200 Wörter)'
];

export const SALE_TYPE_OPTIONS = [
  'Nicht angegeben',
  'Privatverkauf',
  'Gewerblicher Verkauf'
];

export const SHIPPING_TYPE_OPTIONS = [
  'Nicht angegeben',
  'Versand oder Abholung',
  'Versand',
  'Abholung'
];

export const EBAY_BEST_PRACTICES = [
  {
    title: '1. Titel & Auffindbarkeit (max. 80 Zeichen)',
    points: [
      'Titel sind auf 80 Zeichen begrenzt; die ersten ca. 55 Zeichen werden mobil oft zuerst sichtbar.',
      'Bewährte Struktur: Marke + Modell + Produktart + konkrete Merkmale (Farbe, Größe, Speicher) + Zustand.',
      'Relevante Artikelmerkmale (Item Specifics) verbessern die Filterbarkeit; ein bestimmter Ranking-Platz ist jedoch nie garantiert.'
    ]
  },
  {
    title: '2. Fotos & Datenschutz (eBay.de Standard)',
    points: [
      'eBay.de unterstützt bis zu 24 Bilder (Mindestgröße 500 px längste Seite; ≥ 1.600 px empfohlen für Zoom).',
      'Keine fremden Bilder/Texte übernehmen (Urheberrecht!) und keine Werbetexte, Rahmen oder Wasserzeichen hinzufügen.',
      'Listing Desk entfernt EXIF/GPS-Daten per Canvas. Prüfe Typenschild-Fotos vor Upload zusätzlich auf sichtbare Seriennummern oder Adressen.'
    ]
  },
  {
    title: '3. Aktive Inhalte & HTML-Grundsätze',
    points: [
      'eBay untersagt aktive Inhalte (JavaScript, <iframe>, <object>, <embed>, on*-Handler, Plugins) sowie externe Kontakt-/Zahlungsumgehung.',
      'Listing Desk erzeugt ausschließlich statisches Basis-HTML (<p>, <h3>, <ul>, <li>, <strong>) und trennt technische HTML-Sicherheit von fachlichen eBay-Hinweisen.',
      'Vor Veröffentlichung empfiehlt sich zusätzlich eine Prüfung direkt in der eBay-Angebotsvorschau.'
    ]
  },
  {
    title: '4. Recht & Steuern (Orientierung, keine Rechts-/Steuerberatung)',
    points: [
      'PStTG (§ 4 Abs. 5, § 5 Abs. 2): Plattformen melden ab ≥ 30 Verkäufen ODER ≥ 2.000 € Vergütung (abzüglich einbehaltener Gebühren & Stornos/Erstattungen) pro Kalenderjahr.',
      '§ 23 EStG: Gegenstände des täglichen Gebrauchs sind von der 1-Jahres-Frist ausgenommen; sonstige private Wirtschaftsgüter innerhalb 1 Jahr haben eine Freigrenze von 1.000 € (nicht Freibetrag!). Bei häufigem/planmäßigem Handel droht ggf. Gewerblichkeit.',
      'BGB §§ 309 Nr. 7, 444: Bei wiederholter Nutzung einer Haftungsausschluss-Vorlage sind Ausnahmen für Körper/Leben/Gesundheit und grobes Verschulden zwingend; Arglist/Garantien bleiben unberührt. EU-GPSR (VO (EU) 2023/988) gilt für gewerbliche Anbieter.'
    ]
  }
];

export function getCategoryGroup(id) {
  return CATEGORY_GROUPS.find(g => g.id === id) || CATEGORY_GROUPS[0];
}

export function getStatusMeta(id) {
  return ARTICLE_STATUSES.find(s => s.id === id) || ARTICLE_STATUSES[0];
}

export function getShippingPresetLabel(id) {
  return SHIPPING_PRESETS.find(p => p.id === id)?.label || '';
}
