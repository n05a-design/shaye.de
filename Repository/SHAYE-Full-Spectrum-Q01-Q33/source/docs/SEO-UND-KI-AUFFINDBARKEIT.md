# SEO, Google Search & KI-Auffindbarkeit (Stand Dezember 2026)

**Status:** Technisch vorbereitet · **Produktiv noch inaktiv (HOLD).**

---

## 1. Offizielle Quellenlage (recherchiert 30.12.2026)

Grundlage sind ausschließlich offizielle Dokumentationen (keine erfundenen „2027-Spezialregeln“):

- Google Search Central – KI-gestützte Inhalte (`using-gen-ai-content`)
- Google Search Central – Generative AI Features (`ai-optimization-guide`)
- Google Search Essentials – Spam Policies (`spam-policies`, insb. *Scaled Content Abuse*)
- Google Search Essentials – Technical Requirements
- Google Sitemaps & Core Web Vitals (`LCP <= 2,5 s`, `INP <= 200 ms`, `CLS <= 0,1`)
- OpenAI Crawler-Dokumentation (`OAI-SearchBot`, `GPTBot`, `ChatGPT-User`)
- Alfahosting SFTP-Dokumentation

---

## 2. Vermeidung von „KI-Slop“-Abwertung

Google verbietet **nicht** die Nutzung von KI als Entwicklungswerkzeug beim Bau einer Website. Abgestraft wird laut offizieller *Scaled Content Abuse*-Richtlinie ausschließlich die **massenhafte automatisierte Erstellung minderwertiger, austauschbarer Inhalte ohne Mehrwert** (z. B. 2.000 automatisch generierte SEO-Seiten).

**Wie SHAYE davor geschützt ist:**
- Ausschließlich authentische, eigene Projekte, Fotografien, Schriftfamilien, Softwareprojekte und Texte.
- Keine automatisch generierten Keyword-Massenseiten, keine erfundenen Auftraggeber, Auszeichnungen oder Testimonials.
- Schlankes statisches HTML ohne versteckte manipulative Texte.
- Alle wichtigen Inhalte liegen direkt im HTML (nicht nur in Bildern, Canvas oder JS).

---

## 3. Technische SEO-Basis in V1.0.0-RC1

- **Individuelle `<title>` & `<meta name="description">`** pro Route.
- **Kanonische URLs (`rel="canonical"`) & Open Graph (`og:title`, `og:description`, `og:url`, `og:locale="de_DE"`)**.
- **Strukturierte Daten (`application/ld+json`)** über `src/lib/seo.ts`: ausschließlich wahrheitsgemäß und passend zum sichtbaren Inhalt (`WebSite`, `Person`, `ProfilePage`, `ContactPage`, `CreativeWork`, `Article`, `SoftwareApplication`, `CollectionPage`, `BreadcrumbList`). Keine internen Seiten (`/system/`, `/lab/`).
- **XML-Sitemap (`/sitemap.xml`)**: enthält im Produktionsprofil ausschließlich kanonische, veröffentlichte Inhaltsseiten. Keine künstlichen `lastmod`-Zeitstempel bei unveränderten Inhalten.
- **Trennung der Profile (Fail-Closed):**
  - Privat / Vorschau / Synthetisch: `noindex,nofollow` + `Disallow: /` (`preview.invalid` / `portfolio.invalid`).
  - Autorisierte Produktion mit `indexing: false`: `noindex,nofollow` + `Disallow: /`.
  - Autorisierte Produktion mit `indexing: true`: `index,follow` (außer `404.html`: `noindex,nofollow`) + KI-Such-differenzierte `robots.txt` + `Sitemap: https://shaye.de/sitemap.xml`.

---

## 4. KI-Suchsysteme & Crawler-Policy (`robots.txt`)

Suche und KI-Modelltraining sind getrennt geregelt (`scripts/release_manifest.py`):

| Crawler | Zweck | Regel in `indexing: true` |
|---|---|---|
| `*`, `Googlebot`, `Bingbot` | Klassische Suche & Google AI Features (Overviews / AI Mode) | `Allow: /` |
| `OAI-SearchBot` | Auffindbarkeit & Quellenlink in ChatGPT Search | `Allow: /` |
| `GPTBot` | KI-Modelltraining (OpenAI) | `Disallow: /` |
| `Google-Extended` | KI-Training / Gemini-Nutzung außerhalb klassischer Suche | `Disallow: /` |
| `CCBot` | Common Crawl (häufig für Training genutzt) | `Disallow: /` |

*Hinweis:* `ChatGPT-User` (wenn ein Nutzer aktiv eine URL abruft) unterliegt laut OpenAI nicht zwingend `robots.txt`.

### Bewusste Entscheidung zu `llms.txt`

**Keine `llms.txt` erstellt.** Begründung: Google dokumentiert offiziell, dass für Google Search und generative AI-Features keine speziellen Dateien wie `llms.txt` benötigt werden. Eine statische, semantisch saubere HTML-Struktur mit korrektem JSON-LD, `robots.txt` und `sitemap.xml` ist der wartbare offizielle Standard. Keine privaten Projektgrundlagen oder Agent-Skills werden jemals in öffentliche Kontextdateien gelegt.
