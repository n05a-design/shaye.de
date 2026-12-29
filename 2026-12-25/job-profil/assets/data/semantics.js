// V7 Semantic metadata, curated Core Discovery tiers, fixed branch routing,
// domain-aware lexical rules, and local job-matching dictionaries.

export const CORE_DISCOVERY_CONFIG = [
  { id: 'Q-V4-AF-01', inputType: 'text', placeholder: 'Ein klarer Satz ohne Jobtitel – z. B. „Ich übersetze komplexe Produkte und Marken in ruhige, verständliche Systeme.“', tip: 'Ideal für den Einstieg und später für dein Über-mich & Profil-Pass.' },
  { id: 'Q-A-009', inputType: 'text', placeholder: 'Rolle, Haltung, Kernstärken und typisches Arbeitsfeld in 2–4 Sätzen…', tip: 'Bildet die Basis für deine Positionierung und Executive Summary.' },
  { id: 'Q-V4-AA-01', inputType: 'text', placeholder: 'Ein Schlüsselmoment oder Projekt, das deinen Weg geprägt hat…', tip: 'Konkrete Momente wirken stärker als allgemeine Lebensläufe.' },
  { id: 'Q-H-001', inputType: 'chips', presets: ['Marken & Identitäten entwickeln', 'Designsysteme aufbauen', 'Editorial & Print gestalten', 'Digitale Produkte & UX/UI', 'Teams fachlich führen', 'Strategie & Positionierung', 'Prototyping & Code', 'Art Direction & Fotografie'], placeholder: 'Ergänze weitere Tätigkeiten oder beschreibe warum…', tip: 'Wähle passende Felder oder füge eigene Begriffe hinzu.' },
  { id: 'Q-V4-AB-08', inputType: 'text', placeholder: 'Woran erkennst du für dich den Unterschied zwischen bloßer Dekoration und wirksamer Gestaltung?', tip: 'Zeigt deine gestalterische Haltung und Reife.' },
  { id: 'Q-V5-AB-01', inputType: 'aesthetic', presets: ['Reduziert & typografisch', 'Systemisch & modular', 'Sinnlich & haptisch', 'Mutig & plakativ', 'Technologisch & präzise', 'Warm & menschlich'], placeholder: 'Nenne das Werk oder Detail, das deine Handschrift am besten zeigt…', tip: 'Verknüpfe gern ein Bild aus „Meine Arbeiten“ im Detail-Bereich.' },
  { id: 'Q-V4-AD-02', inputType: 'text', placeholder: 'Wann fühlt sich ein Projekt oder Jahr für dich wirklich gelungen an?', tip: 'Hilft beim Abgleich mit zukünftigen Arbeitgebern.' },
  { id: 'Q-V5-AE-02', inputType: 'text', placeholder: '1) Was ich stark beherrsche · 2) Was mir Energie gibt · 3) Wo ich Verantwortung will…', tip: 'Verhindert, dass du in Rollen landest, die du zwar kannst, aber nicht mehr willst.' },
  { id: 'Q-V5-AD-03', inputType: 'text', placeholder: 'Zwingend: … | Wünschenswert: …', tip: 'Konkrete Kriterien sparen spätere Fehl-Bewerbungen.' },
  { id: 'Q-I-010', inputType: 'chips', presets: ['Respektvolle Fehlerkultur', 'Direkter Zugang zu Entscheidern', 'Planbare Kernarbeitszeit', 'Hybrides / flexibles Arbeiten', 'Faire Bezahlung', 'Gestaltungsspielraum', 'Keine unbezahlten Überstunden', 'Klare Qualitätsansprüche'], placeholder: 'Was schließt ein Angebot sofort aus?', tip: 'Privat – fließt nur in deinen Stellenabgleich ein.' },
  { id: 'Q-B-005', inputType: 'timeline', placeholder: 'Stationen im Überblick (z. B. 2019–2024 Senior Designer bei …)', tip: 'Du kannst Stationen direkt hier als Timeline-Eintrag anlegen oder in Textform notieren.' },
  { id: 'Q-B-010', inputType: 'text', placeholder: 'Welche 3–5 Meilensteine haben dich beruflich am stärksten weitergebracht?', tip: 'Gute Grundlage für Interview-Storys.' },
  { id: 'Q-C-001', inputType: 'text', placeholder: 'Offizielle Bezeichnung laut Arbeitsvertrag oder Visitenkarte…', tip: 'Wird je Unternehmen getrennt gespeichert.' },
  { id: 'Q-C-002', inputType: 'text', placeholder: 'Was hast du faktisch getan – unabhängig vom Titel?', tip: 'Gerade bei kleinen Teams oft deutlich breiter als der Titel.' },
  { id: 'Q-C-006', inputType: 'scenario', presets: ['Design- und Konzeptfreigabe', 'Auswahl externer Dienstleister', 'Produkt-/Roadmap-Entscheidung', 'Budgetverantwortung (Teilbudget)', 'Markenrichtlinien durchsetzen', 'Technische Architektur mitbestimmen'], placeholder: 'Welche Entscheidungen konntest du selbstständig treffen?', tip: 'Wichtig für Senior- und Lead-Einordnungen.' },
  { id: 'Q-C-028', inputType: 'project-link', placeholder: 'Welche konkreten Verbesserungen gehen nachweislich auf deine Arbeit zurück?', tip: 'Verknüpfe passende Projekte direkt aus Collect.' },
  { id: 'Q-D-002', inputType: 'skill' },
  { id: 'Q-D-008', inputType: 'skill' },
  { id: 'Q-D-011', inputType: 'skill' },
  { id: 'Q-D-012', inputType: 'skill' },
  { id: 'Q-D-014', inputType: 'skill' },
  { id: 'Q-E-001', inputType: 'skill' },
  { id: 'Q-F-001', inputType: 'skill' },
  { id: 'Q-F-002', inputType: 'skill' },
  { id: 'Q-F-020', inputType: 'skill' },
  { id: 'Q-G-010', inputType: 'skill' },
  { id: 'Q-G-011', inputType: 'skill' },
  { id: 'Q-V4-AE-01', inputType: 'scale' },
  { id: 'Q-V4-AE-04', inputType: 'scale' },
  { id: 'Q-V4-AE-05', inputType: 'scale' },
  { id: 'Q-J-005', inputType: 'multichoice', presets: ['Ja, disziplinarische Führung eines Teams', 'Ja, fachliche Leitung / Art Direction ohne Personalverantwortung', 'Hybrid (Lead + eigene operative Gestaltung)', 'Nein, Fokus auf Senior Craft / Spezialist', 'Offen, abhängig vom Team & Mandat'], placeholder: 'Begründung oder Wunsch-Teamgröße ergänzen…' },
  { id: 'Q-J-006', inputType: 'multichoice', presets: ['Ja, mindestens 50 % selbst gestalten', 'Teilweise, bei Schlüsselkonzepten & Reviews', 'Eher Steuerung, Strategie und Team-Befähigung', 'Situationsabhängig'], placeholder: 'Wie soll dein Alltag idealerweise aussehen?' },
  { id: 'Q-J-018', inputType: 'text', placeholder: 'Zielspanne brutto/Jahr, Untergrenze und ggf. Modell (Vollzeit / Teilzeit / Freelance)…', tip: 'Bleibt strikt privat (nie in öffentlichen Exporten).' },
  { id: 'Q-J-025', inputType: 'chips', presets: ['Remote-first', 'Hybrid (2–3 Tage Büro)', 'Vor Ort (Region Stuttgart / DACH)', 'Vollzeit', '4-Tage-Woche / 80 %', 'Geringe Reisebereitschaft (< 15 %)', 'Max. 30–45 Min. Pendelzeit'], placeholder: 'Konkrete Präferenz zu Ort, Arbeitszeit und Mobilität…' },
  { id: 'Q-K-003', inputType: 'project-link', placeholder: 'Welche 2–4 Projekte belegen deine Stärken am deutlichsten?', tip: 'Ideal zum Verknüpfen mit deinen Case Studies.' },
  { id: 'Q-K-005', inputType: 'project-link', placeholder: 'Welche Zahlen, Effekte oder Feedbacks sind belastbar dokumentiert?', tip: 'Auch qualitative Resultate zählen, wenn die Baseline ehrlich bleibt.' },
  { id: 'Q-L-002', inputType: 'project-link', placeholder: 'Welchen echten Reifegrad haben Glide, Chess & Chains, Steps, Keyless oder weitere Projekte?', tip: 'Ehrliche Abgrenzung Idee vs. Prototyp vs. Release.' },
  { id: 'Q-M-002', inputType: 'multichoice', presets: ['Öffentlich im Web-Portfolio zeigbar (Freigabe liegt vor)', 'Nur vertraulich im PDF / Gespräch zeigbar', 'Nur anonymisiert darstellbar', 'Freigabe muss noch eingeholt werden'], placeholder: 'Unterscheide konkret zwischen Projekten oder Arbeitgebern…' },
  { id: 'Q-N-001', inputType: 'chips', presets: ['Creative Director', 'Design Director / Head of Design', 'Art Director', 'Lead Brand / Corporate Designer', 'Senior UX/UI / Product Designer', 'Design Systems Lead', 'Creative Technologist'], placeholder: 'Welche 1–2 Zielrollen haben Priorität, welche sind Alternativen?' },
  { id: 'Q-V3-R01-01', inputType: 'scenario', placeholder: 'Strategisches Ziel → abgeleitete Leitidee → bewusst verworfene Alternative…', tip: 'Starker Beleg für strategische Kreativführung.' },
  { id: 'Q-V3-R05-01', inputType: 'scenario', placeholder: 'Anzahl Personen, Zeitraum, fachlich vs. disziplinarisch, Berichtslinie…', tip: 'Klärt deinen Führungsnachweis sauber.' },
  { id: 'Q-V3-R07-01', inputType: 'text', placeholder: 'Designsystem, Templates, Guidelines oder Workflows, die ohne dich weiterliefen…', tip: 'Zeigt nachhaltige Systemwirkung.' }
];

export const CORE_ID_SET = new Set(CORE_DISCOVERY_CONFIG.map(x => x.id));
export const CORE_CONFIG_MAP = Object.fromEntries(CORE_DISCOVERY_CONFIG.map(x => [x.id, x]));

export const DISCOVERY_MODES = [
  'Core Discovery (40)',
  'Guided Discovery',
  'Creative Director',
  'Portfolio Discovery',
  'Technology Discovery',
  'Evidence Review',
  'Gap Discovery',
  'Freie Auswahl'
];

// Fixed V7 branch rules: now both group weights AND explicit question IDs affect routing.
export const BRANCH_RULES = [
  {
    id: 'lead',
    title: 'Hast du andere Kreative fachlich oder disziplinarisch geführt?',
    yesGroups: ['G', 'R'],
    noGroups: ['D', 'AC', 'AB'],
    yesIds: ['Q-V3-R05-01', 'Q-V3-R05-02', 'Q-V3-R05-03', 'Q-V3-R05-04', 'Q-G-010', 'Q-G-011'],
    noIds: ['Q-G-028', 'Q-G-023', 'Q-J-005', 'Q-J-006']
  },
  {
    id: 'product',
    title: 'Hast du eigene digitale Produkte, Apps oder Prototypen entwickelt?',
    yesGroups: ['L', 'F', 'T'],
    noGroups: ['D', 'E', 'J'],
    yesIds: ['Q-L-002', 'Q-L-003', 'Q-L-004', 'Q-L-005', 'Q-F-020', 'Q-F-022'],
    noIds: ['Q-J-009', 'Q-J-021', 'Q-D-011']
  },
  {
    id: 'impact',
    title: 'Liegen dir messbare Resultate deiner Arbeit vor (KPIs, Conversion, Umsatz, Effizienz)?',
    yesGroups: ['K', 'W'],
    noGroups: ['K', 'P', 'AB'],
    yesIds: ['Q-K-005', 'Q-K-007', 'Q-C-028'],
    noIds: ['Q-K-006', 'Q-K-010', 'Q-P-004']
  }
];

export const DISCOVERY_VALUES = [
  'Kreative Freiheit', 'Selbstbestimmung', 'Finanzielle Sicherheit', 'Innovation',
  'Verantwortung', 'Sinnhaftigkeit', 'Kontinuierliches Lernen', 'Anerkennung',
  'Work-Life-Balance', 'Unternehmerische Freiheit', 'Qualität', 'Fairness',
  'Zusammenarbeit', 'Verlässlichkeit', 'Neugier', 'Nachhaltigkeit'
];

export const FOLLOWUP_RULES = {
  skill: [
    ['example', 'Erzähl von einer konkreten Situation: Was war dein eigener Beitrag und was ist dabei entstanden?'],
    ['evidence', 'Was könnte diese Erfahrung belegen, und was ist noch nicht nachweisbar?'],
    ['future', 'Was daran möchtest du künftig häufiger, seltener oder anders machen?']
  ],
  text: [
    ['example', 'Welche konkrete Situation veranschaulicht deine Antwort am besten?'],
    ['contrast', 'Wann war es anders? Welche Bedingungen oder Gegenbeispiele sind wichtig?'],
    ['future', 'Was bedeutet diese Erkenntnis für deine nächsten beruflichen Entscheidungen?']
  ],
  scale: [
    ['context', 'In welcher Situation bevorzugst du den anderen Pol, und warum?']
  ]
};

// 14 explicit semantic clusters replacing blind word-overlap matching.
export const SEMANTIC_CLUSTERS = [
  {
    id: 'SEM-01',
    title: 'Selbstverständnis & Positionierung',
    description: 'Wer du bist, wie du dich beschreibst und was andere in 30 Sekunden erkennen sollen.',
    ids: ['Q-A-001', 'Q-A-006', 'Q-A-009', 'Q-A-010', 'Q-A-012', 'Q-O-002', 'Q-V4-AA-01', 'Q-V4-AF-01', 'Q-V5-AF-03']
  },
  {
    id: 'SEM-02',
    title: 'Werte, Haltung & Zielkonflikte',
    description: 'Verbindet klassische Werte-Fragen mit der V7 Werte-Priorisierung.',
    ids: ['Q-A-005', 'Q-A-013', 'Q-V3-R14-03', 'Q-V4-AD-02', 'Q-V4-AD-04', 'Q-V5-AD-01']
  },
  {
    id: 'SEM-03',
    title: 'Interessen, Motivation & Energie',
    description: 'Was dich antreibt – verknüpft mit deiner Motivationsmatrix.',
    ids: ['Q-A-007', 'Q-H-001', 'Q-H-008', 'Q-H-013', 'Q-V4-AA-10', 'Q-V4-AD-01', 'Q-V5-AA-01', 'Q-V5-AA-02', 'Q-V5-AF-02']
  },
  {
    id: 'SEM-04',
    title: 'Öffentlich vs. Privat & Datenschutz',
    description: 'Abgrenzung zwischen interner Reflexion und sichtbarer Personal Brand.',
    ids: ['Q-A-016', 'Q-O-005', 'Q-O-010', 'Q-M-002', 'Q-M-003', 'Q-M-007', 'Q-V4-AD-07', 'Q-V5-AF-01']
  },
  {
    id: 'SEM-05',
    title: 'Gestalterische Handschrift & Qualitätsbegriff',
    description: 'Ästhetik, Konzepttiefe, Leitideen und verworfenes Design.',
    ids: ['Q-D-015', 'Q-D-039', 'Q-O-003', 'Q-V3-R01-01', 'Q-V4-AB-08', 'Q-V5-AB-01', 'Q-V5-AB-02', 'Q-V5-AB-03']
  },
  {
    id: 'SEM-06',
    title: 'Branding, Corporate & Editorial',
    description: 'Markenaufbau, Identitätssysteme, Typografie und Print/Editorial.',
    ids: ['Q-D-001', 'Q-D-002', 'Q-D-003', 'Q-D-004', 'Q-D-005', 'Q-D-006', 'Q-D-008', 'Q-D-009', 'Q-D-032']
  },
  {
    id: 'SEM-07',
    title: 'UX/UI, Designsysteme & Digitale Produkte',
    description: 'Digitale Gestaltung, Prototyping, Accessibility und eigene Produktentwicklung.',
    ids: ['Q-D-010', 'Q-D-011', 'Q-D-012', 'Q-D-014', 'Q-D-035', 'Q-D-036', 'Q-D-037', 'Q-D-038', 'Q-D-041', 'Q-F-002', 'Q-F-020', 'Q-F-022', 'Q-F-024', 'Q-L-002']
  },
  {
    id: 'SEM-08',
    title: 'Führung, Mandat & Zusammenarbeit',
    description: 'Fachliche vs. disziplinarische Leitung, Stakeholder und Teamkultur.',
    ids: ['Q-C-006', 'Q-G-007', 'Q-G-008', 'Q-G-009', 'Q-G-010', 'Q-G-011', 'Q-G-012', 'Q-J-005', 'Q-V3-R05-01', 'Q-V5-AC-03']
  },
  {
    id: 'SEM-09',
    title: 'Creative Operations, KI & Technologie',
    description: 'Produktion, Automatisierung, Code-Nähe und verantwortlicher KI-Einsatz.',
    ids: ['Q-F-001', 'Q-F-004', 'Q-F-008', 'Q-F-013', 'Q-F-014', 'Q-F-015', 'Q-F-032', 'Q-V3-R07-01']
  },
  {
    id: 'SEM-10',
    title: 'Wirkung, KPIs & Projektbelege',
    description: 'Messbare und qualitative Ergebnisse sowie saubere Attribution.',
    ids: ['Q-C-028', 'Q-K-003', 'Q-K-005', 'Q-K-006', 'Q-K-007', 'Q-K-008', 'Q-K-009']
  },
  {
    id: 'SEM-11',
    title: 'Zukunft, Zeithorizont & Karriereziele',
    description: '1-, 3-, 5- und 10-Jahres-Perspektiven gebündelt statt vereinzelt.',
    ids: ['Q-J-001', 'Q-J-002', 'Q-J-003', 'Q-J-004', 'Q-J-006', 'Q-N-001', 'Q-V5-AE-02']
  },
  {
    id: 'SEM-12',
    title: 'Rahmenbedingungen, Gehalt & No-Gos',
    description: 'Arbeitsmodell, Ort, Pendelzeit, Vergütung und zwingende Ausschlusskriterien.',
    ids: ['Q-I-003', 'Q-I-010', 'Q-J-014', 'Q-J-015', 'Q-J-018', 'Q-J-025', 'Q-V5-AD-02', 'Q-V5-AD-03']
  },
  {
    id: 'SEM-13',
    title: 'Rechte, Lizenzen & Freigaben',
    description: 'Rechtliche Klärung von Arbeitsproben, Kundenmaterial und KI-Anteilen.',
    ids: ['Q-M-001', 'Q-M-004', 'Q-M-005', 'Q-M-006', 'Q-M-008', 'Q-M-009', 'Q-K-010']
  },
  {
    id: 'SEM-14',
    title: 'Portfolio- & Bewerbungsbereitschaft',
    description: 'Kuratierung, Case-Study-Auswahl und Zielrollen-Fokus.',
    ids: ['Q-K-011', 'Q-O-001', 'Q-O-004', 'Q-O-007', 'Q-O-009']
  }
];

// Preserves essential 2-char domain acronyms during lexical similarity scanning.
export const SHORT_DOMAIN_TOKENS = new Set([
  'ux', 'ui', 'ki', 'ai', '3d', '2d', 'cd', 'ci', 'pr', 'hr', 'ar', 'vr', 'pm', 'qa', 'tv'
]);

export const ASSET_COLLECTIONS = [
  'Branding', 'Editorial', 'Webdesign', 'Kampagnen', 'Fotografie', 'Produkte', 'Motion & 3D', 'Sonstiges'
];

// DE/EN synonym dictionary for local Job Matching (matches requirements -> skill IDs & KB clusters).
export const JOB_SYNONYMS = [
  { label: 'Corporate Design / Brand Identity', terms: ['corporate design', 'brand identity', 'branding', 'markenidentität', 'markenführung', 'corporate identity', 'ci', 'cd', 'logo', 'rebranding', 'markenaufbau', 'brand strategy'], skillIds: ['Q-D-001', 'Q-D-002', 'Q-D-003', 'Q-D-004', 'Q-D-005'], reqIds: ['R02', 'R23'] },
  { label: 'Art Direction & Creative Vision', terms: ['art direction', 'creative direction', 'creative director', 'art director', 'bildsprache', 'bildregie', 'leitidee', 'kreativkonzept', 'creative vision', 'kampagne', 'campaign'], skillIds: ['Q-D-025', 'Q-D-039', 'Q-D-043', 'Q-V3-R01-01'], reqIds: ['R01', 'R04'] },
  { label: 'UX/UI & Digital Product Design', terms: ['ux', 'ui', 'ux/ui', 'ui/ux', 'user experience', 'user interface', 'product design', 'produktdesign', 'webdesign', 'digital design', 'prototyping', 'wireframe', 'usability', 'nutzerzentriert', 'app design'], skillIds: ['Q-D-010', 'Q-D-011', 'Q-D-012', 'Q-D-036', 'Q-D-037', 'Q-D-038', 'Q-F-020', 'Q-F-022'], reqIds: ['R12'] },
  { label: 'Designsysteme & Design Tokens', terms: ['designsystem', 'design system', 'design systems', 'komponenten', 'design tokens', 'component library', 'styleguide', 'pattern library', 'governance'], skillIds: ['Q-D-014', 'Q-D-041', 'Q-F-024'], reqIds: ['R07', 'R12', 'R23'] },
  { label: 'Figma & Kollaboratives UI-Tooling', terms: ['figma', 'sketch', 'figjam', 'prototypen in figma'], skillIds: ['Q-F-002', 'Q-F-024'], reqIds: ['R12'] },
  { label: 'Adobe Creative Cloud (InDesign, Illustrator, Photoshop)', terms: ['adobe', 'creative cloud', 'indesign', 'illustrator', 'photoshop', 'acrobat', 'after effects', 'premiere'], skillIds: ['Q-F-001', 'Q-F-023'], reqIds: ['R23'] },
  { label: 'Editorial, Print & Reinzeichnung', terms: ['editorial', 'print', 'magazin', 'broschüre', 'exposé', 'typografie', 'typography', 'layout', 'druckproduktion', 'reinzeichnung', 'preflight', 'farbmanagement', 'packaging'], skillIds: ['Q-D-006', 'Q-D-008', 'Q-D-009', 'Q-D-015', 'Q-D-032', 'Q-D-033', 'Q-D-044'], reqIds: ['R17', 'R23'] },
  { label: 'Motion, Video & 3D', terms: ['motion', 'animation', 'video', 'videoproduktion', 'film', '3d', 'visualisierung', 'rendering'], skillIds: ['Q-D-020', 'Q-D-021', 'Q-D-022', 'Q-D-042'], reqIds: ['R18'] },
  { label: 'Creative Leadership & Teamführung', terms: ['führung', 'leadership', 'teamleitung', 'personalverantwortung', 'disziplinarisch', 'fachliche führung', 'mentoring', 'coaching', 'teamlead', 'head of', 'director', 'delegation'], skillIds: ['Q-G-010', 'Q-G-011', 'Q-G-012', 'Q-V3-R05-01'], reqIds: ['R05'] },
  { label: 'Stakeholder, Beratung & Pitch', terms: ['stakeholder', 'präsentation', 'pitch', 'kundenberatung', 'geschäftsführung', 'c-level', 'workshop', 'moderation', 'überzeugungskraft'], skillIds: ['Q-G-007', 'Q-G-008', 'Q-E-005'], reqIds: ['R06', 'R10'] },
  { label: 'Marketingstrategie & Immobilien/Vertrieb', terms: ['marketingstrategie', 'positionierung', 'zielgruppe', 'wettbewerb', 'content-strategie', 'customer journey', 'immobilien', 'vertrieb', 'performance', 'social media', 'employer branding'], skillIds: ['Q-E-001', 'Q-E-002', 'Q-E-003', 'Q-E-006', 'Q-E-007', 'Q-E-008', 'Q-E-010', 'Q-D-026', 'Q-D-027'], reqIds: ['R02', 'R04', 'R09'] },
  { label: 'KI-Workflows & Automatisierung', terms: ['ki', 'künstliche intelligenz', 'ai', 'generative ai', 'genai', 'prompt', 'midjourney', 'chatgpt', 'automatisierung', 'ai workflows', 'ki-workflows'], skillIds: ['Q-F-012', 'Q-F-013', 'Q-F-014', 'Q-F-015', 'Q-F-016', 'Q-F-032'], reqIds: ['R11', 'R16'] },
  { label: 'Webentwicklung, HTML/CSS/JS & Code-Nähe', terms: ['html', 'css', 'javascript', 'frontend', 'webentwicklung', 'cms', 'wordpress', 'webflow', 'git', 'github', 'softwareentwicklung', 'api', 'no-code', 'react'], skillIds: ['Q-F-003', 'Q-F-004', 'Q-F-005', 'Q-F-007', 'Q-F-008', 'Q-F-025'], reqIds: ['R12'] },
  { label: 'Barrierefreiheit (WCAG) & Qualitätssicherung', terms: ['barrierefreiheit', 'accessibility', 'wcag', 'a11y', 'qualitätssicherung', 'qa', 'inklusiv'], skillIds: ['Q-D-034', 'Q-D-035', 'Q-F-028'], reqIds: ['R13'] },
  { label: 'Creative Operations, Produktion & Budget', terms: ['creative ops', 'operations', 'produktionsprozess', 'dienstleister', 'agentursteuerung', 'budget', 'projektmanagement', 'skalierung', 'briefing', 'qualität'], skillIds: ['Q-G-001', 'Q-G-002', 'Q-V3-R07-01'], reqIds: ['R07', 'R08'] },
  { label: 'KPIs, Messbarkeit & Business Impact', terms: ['kpi', 'messbar', 'conversion', 'roi', 'umsatz', 'effectiveness', 'analytics', 'datengetrieben', 'impact', 'ergebnisorientiert'], skillIds: ['Q-K-005', 'Q-C-028', 'Q-F-031'], reqIds: ['R09'] },
  { label: 'Designethik, Nachhaltigkeit & Recht', terms: ['ethik', 'nachhaltig', 'sustainability', 'urheberrecht', 'lizenz', 'datenschutz', 'dsgvo', 'compliance'], skillIds: ['Q-F-027', 'Q-M-004', 'Q-V3-R14-03'], reqIds: ['R14', 'R22'] },
  { label: 'Sprachen (Deutsch / Englisch)', terms: ['englisch', 'english', 'fließend', 'verhandlungssicher', 'zweisprachig', 'deutsch', 'international'], skillIds: ['Q-A-015', 'Q-D-040'], reqIds: ['R15'] }
];
