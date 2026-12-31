# SHAYE · Content Completion & Intake-Schnittstellen

**Status:** Vorbereitet (Übergang nach verbindlichem Design Freeze vom 31.12.2026) · **Veröffentlichung:** `HOLD`

## 1. Meilenstein & Leitplanken

Mit der vollständigen persönlichen Designfreigabe (`PASS` / `ACCEPTED` für alle Gestaltungsbereiche einschließlich `DF-01` bis `DF-04`) ist die gestalterische Entwicklungsphase abgeschlossen. Der nächste Meilenstein ist **Content Completion**:

- **Verbindliche Produktreferenz:** Entwicklungsbranch `development`, Produktcommit `d9d371de82e6d80fbd174780069db0f4d9879afea0817eac78693b77f38f3e17` (`d9d371d`), Regressionstests `52458203c4f48573b4aeeb75c085f09f494a8da1967ffe7dc5b32c9b10048101` (`5245820`), Dokumentationsstand vor Freeze-Festschreibung `09dc9fd940a8f59833b20fbdc68b8b344f7266d5d78cd565b3a2a4a130bd654f` (`09dc9fd`), versiegelter privater Abnahmestand `/Users/shaye/SHAYE-DF-01-04/` (`SHA256SUMS` `19f9ca396adb9b683e5f6b12170821f750ea728dbed36daf25d88731864e8c06`, `1901` Prüfsummen, Manifest `60c8be4177b17649858991228e023ee23639143d216329d67a82020483e46aa1`, Content-Snapshot `9a9736b986d445e9959040be2a61be6ec97a25e362d070947734516b7d192106`, Katalog `d093e3b78db49a659afcf2e5dd05f7d927f95048d0fddcf530e433d6f8155b5e`).
- **Architekturprinzip:** Die bestehende statische Astro-/Zod-/E-Kompositionsarchitektur wird unverändert weiterverwendet. **Keine** neue verpflichtende CMS-, Backend- oder Runtime-Architektur.
- **Rollentrennung zum SHAYE Content Desk (`V2.5.2`):** Das separat entwickelte **SHAYE Content Desk V2.5.2** (abgelegt unter `Repository/SHAYE-Content-Desk-V2.5.2/` im Ablage-Repository `shaye.de`, SHA-256 `81cee8c96a3e8c1fc7524b47af3d6f667508d2092814fbd7b10e30ea58c9f496`, Details in [Content Desk](CONTENT_DESK.md)) dient künftig der strukturierten Vorbereitung neuer Inhalte, Metadaten und Medienpakete. Diese Website (`shaye-foundation`) übernimmt vorbereitete Inhalte ausschließlich über ihre bestehenden, fail-closed geprüften Intake-, Inhalts- und Medienverträge (`foundation_bridge.py`, `verify_intake.py`, `intake_contract.json` → `scripts/intake.py`, `validateCatalog()`, `scripts/asset-guard.mjs`). Das Content Desk bleibt technisch auf `V2.5.2` (`168/168` synthetisch `PASS`, native Host-Qualifikation `PARTIAL`, Praxisabnahme `0/6` offen) und unverändert.
- **Inhaltliche Redlichkeit:** Es werden keine persönlichen Inhalte, Projektbeschreibungen, Medien, Leistungsbelege oder Rechtefreigaben erfunden oder durch Platzhalter ersetzt.
- **Veröffentlichung:** Bleibt unabhängig von Content Completion strikt auf **`HOLD`**.

Schwerpunkte der Phase **Content Completion**:
1. Ergänzung weiterer kreativer Arbeiten.
2. Ausbau individueller Case Studies (Aufgabe, eigener Beitrag, belegtes Ergebnis, Dramaturgie).
3. Erweiterung und Pflege fotografischer Serien (inkl. Alttexten und Auflösungsprüfung).
4. Weitere Schriftfamilien, Anwendungsproben und ggf. Dokumentation (N05A Type Foundry).
5. Vervollständigung der Softwareprojekte (Marketing-Metadaten, versionsgleiche Screenshots).
6. Ausbau und redaktionelle Klärung der Journal-Beiträge (inkl. Styleguide-Lücke & Transkriptionen).
7. Redaktionelle Qualität, Medienzuordnung und Vollständigkeit der vorhandenen Inhalte.

---

## 2. Bestehende Website-Schnittstellen (Intake, Inhalte & Medien)

Führende technische Validierung ist `validateCatalog()` in `src/lib/schema.ts`. Alle künftigen Exporte aus dem SHAYE Content Desk oder manuelle Redaktionspakete müssen diese Verträge exakt erfüllen.

### A. Redaktionelle Quell-JSONs (`content/*.json`)

| Datei | Zweck & verbindlicher Vertrag (`src/lib/schema.ts`) |
|---|---|
| `content/editorial.json` | Case-ID → `label`, `originStatus` (`concept_unconfirmed` \| `archive_draft` \| `confirmed`), `roleConfirmed` (Boolean), `outcomeConfirmed` (Boolean), `sections` (erlaubte Schlüssel: `context`, `challenge`, `research`, `strategy`, `idea`, `direction`, `system`, `execution`, `outcome`, `role`, `responsibility`). |
| `content/layouts.json` | Case-ID → `tone` (`identity`, `cobalt`, `monochrome`, `signal`, `steel`, `carbon`, `surface`) und `modules[]`. Das erste Modul muss `cover`, `split` oder `poster` sein (optional `crop`: `cover`/`contain`, `focal`: `[x, y]` 0–100, `caption`). Weitere Typen: `overview`, `palette`, `type`, `full`, `comparison` (mind. 2 eindeutige Assets), `grid`, `process`, `sketch`, `moodboard`, `spreads`, `video` (eindeutige Video-IDs), `system` (erfordert `editorial.sections.system`), `closing` (erfordert `editorial.sections.outcome`). |
| `content/captions.json` | Pflicht-Bildunterschriften je `series`- und `case`-ID sowie `mediaId` (`m-<20hex>` → nicht-leerer String). Jedes Bild einer Serie oder Case Study benötigt einen Eintrag. |
| `content/site.json` | `curatedCases` (mind. 1, im Studio 1–5 eindeutige Fall-IDs), `heroSlides` (neues Format `{ target, kind: "case"\|"series"\|"family"\|"post"\|"software", asset, alt, scope: "private"\|"distribution" }` oder Bestandsform `{ series, asset, alt }`), `curatedFoundry`, `systemDemo` (`caseId`, `seriesId`, `familyId`), `familyConfig` (`primaryVariant`, `pairedFamily` je Familie), `seriesCovers`, `postCovers`, `defaultDisplayFont`, `labMotionFont`. |
| `content/journal.json` | Themenliste (`string[]`, nicht leer) je Beitrags-Slug ohne Präfix `blog/`. |
| `content/plates.json` | Tafelnamen (`string[]`) je Post-ID. Die Länge muss exakt `page.images.length` entsprechen. |
| `content/projects.json` | Software-Repositories (`id`, `title`, `summary`, `tech[]`, `license`, `url`, `docs`, `release[]`, `downloads[]`, `screenshots[{ repo, commit, path, blobSha, sha256 }]`, `head`, `created`, `pushed`, `status`, `checked`, optional `weight`). Optionaler `marketing`-Block: `editorial`, `version`, `purpose`, `audience`, `role`, `short`, `description`, `limitations`, `materials[]` (SHA-256), `verifiedHead`, `screenshotVersion`, `linksChecked`, optional `linkEvidence`. Bereitschaftsprüfung über `softwareReady()`. |
| `content/software.json` | Feature-Listen je Software-ID (mind. 2 nicht-leere Einträge). |
| `content/profile.json` | `name`, `positioning`, `contact.{email, note}`, `career[]`, `education[]`, `skills[]`, `responsibilities[]` (je Eintrag `{ period, text, evidence, approved: boolean }`), `cv: null`, `portfolio: null`. |
| `content/studies.json` | Interne Lab-Studien (`title`, `label`, `mode`, optional `asset`/`video`/`font`). Bleiben privat (`includeLab`-Steuerung). |
| `content/publication.json` | Fail-closed Freigaberegister (`version`, `approvedRoutes`, `approvedAssets`, `approvedFiles`). Darf **niemals** durch das Content Desk oder das Studio automatisch befüllt werden. Bleibt bis zur expliziten Release-Autorisierung leer (`0` Freigaben). |

### B. Katalog-, Medien- & Asset-Vertrag (`.local/catalog.json`, `.local/public/media/`)

Verarbeitet und registriert über `scripts/import.py`; strukturell und kryptografisch geprüft durch `scripts/asset-guard.mjs` (`validatePrivateAssets` / `verifyAssetHashes`) sowie `src/lib/schema.ts`:

- **Seitenvertrag (`pageSchema`):** `id` (`^[a-z0-9-]+$`), `slug`, `title`, `kind` (`case`, `series`, `family`, `post`, `profile`, `experiment`), `summary`, `stage` (`raw`, `normalized`, `reviewed`, `published`), `rights` (`unknown`, `restricted`, `cleared`), `images[]` (registrierte `mediaId`), `source`, optional `weight`, `tags[]`, `alt` (nur `series`, an `page.images` gebunden).
  - Optionales `professional`-Objekt (nur für `kind: "case"`): `employer`, `period`, `context`, `role`, `contribution`, `audience` (`private` \| `application` \| `portfolio`), `editorial` (`draft` \| `reviewed` \| `ready` \| `approved` \| `published` \| `withdrawn`), `confidentialityChecked` (Boolean), optional `team`, `result`, `employerEvidence`.
  - Fail-closed-Regel: `stage: "published"` erfordert `rights: "cleared"`.
- **Bilder (`mediaSchema`):** Inhaltsadressierte ID `m-<sha256[:20]>`, WebP Qualität `88` (EXIF-frei, max. `50 MP`, Lanczos-Breitenstufen aufsteigend bis `480` / `960` / `1800` px, URL `/media/<id>-<width>.webp`). Jedes Medium trägt `usages[]` (`{ use, path, sha256, rights, release: "HOLD" }`). Aggregierte Rechte folgen der strengsten Nutzung (`restricted > unknown > cleared`).
- **Schriften (`variantSchema`):** ID `f-<sha256[:20]>`, URL `/media/<id>.woff2`, `parent` (Familien-ID), `name`, `original`, `version`, `sha256`, `outputSha256`, `codes[]` (`cmap`), `axes` (`min <= default <= max`), `rights`, `release: "HOLD"`. **Design-Freeze-Grenze für SE-Rift (`f-0a37f7b438c7484c5d35`):** Im regulären Satz bei `wght > 450` ausschließlich `wdth = 0`; Initialen-Animation nur bei `wght = 450` (`wdth 0 → 90`).
- **Videos (`videoSchema`):** ID `v-<sha256[:20]>`, URL `/media/<id>.webm` (einzelner stummer Videostream, Metadaten entfernt, seek-fähig), `duration > 0`, `codec`, `poster` (`mediaId`), `sha256`, `outputSha256`, `rights`, `release: "HOLD"`.
- **Downloads (`downloadSchema`):** `id`, `name`, `bytes`, `sha256`, `rights`. Aktuell sämtliche 7 Demo-Archive `restricted`.

### C. Direkter Foto-Intake (`scripts/intake.py`)

Der einzige automatisierte direkte Aufnahmeweg für neue Serien:

- **Eingangsordner:** `.local/inbox/<batch>/` (`batch` und Serien-`id`: `^[a-z][a-z0-9-]{0,40}$`).
- **Medienformat:** Statische sRGB-Arbeitskopien ohne eingebettetes ICC-Profil (`jpg`, `jpeg`, `png`, `webp`), max. `100 MB` je Datei, flache Dateinamen (`^[\w -]+\.(jpg|jpeg|png|webp)$`). Originale außerhalb des Eingangs sichern.
- **Metadatendatei `series.json`:**
  ```json
  {
    "id": "beispiel-serie",
    "title": "Titel",
    "summary": "Kurzbeschreibung",
    "tags": [],
    "photos": [
      {
        "file": "bild.webp",
        "alt": "Motivbeschreibung für den Alternativtext",
        "caption": "Sichtbare Bildunterschrift",
        "rightsBasis": "Nachweis der Rechtegrundlage",
        "selected": true
      }
    ]
  }
  ```
- **Ausführung & Verhalten:** `node scripts/python.mjs scripts/intake.py <batch> [vorheriger-key]`. Erzeugt eine **isolierte, hashgebundene Basis** unter `.local/intake-<64hex>/` (inkl. `selection.html`, `intake.json`, geprüfter `catalog.json`, `content/*.json`, `public/media/`) und validiert über `studio/domain.mjs` + `scripts/asset-guard.mjs`. Öffnen über `SHAYE_INTAKE=<key> STUDIO_PORT=4356 npm run studio`. **Keine** automatische Änderung der Hauptbasis oder von Rechten.

### D. Strukturierte Redaktionsablage & Studio-Overlay

- **Übergabestruktur für Content-Desk-Ausgaben** (gemäß [Redaktion](REDAKTION.md) und [Arbeitsblatt](ARBEIT.md), von Git ausgeschlossen):
  - `.local/inbox/_redaktion/design/` (persönliche Designarbeiten & Case Studies)
  - `.local/inbox/_redaktion/ebner/` (berufliche Arbeiten; nur mit geklärter Ablage/Vertraulichkeit/Nutzung)
  - `.local/inbox/_redaktion/software/{glide,steps,chess-and-chains}/` (Produkttexte, Screenshots, Versionsnachweise)
  - `.local/inbox/_redaktion/n05a-type-foundry/` (Familien, Schnitte, Achsen, Proben, Rechte getrennt für Web/Weitergabe)
  - `.local/inbox/_redaktion/weitere/<kurzname>/` (weitere Inhaltstypen)
- **Lokales Studio (`Overlay v1`, [Feldabdeckung](FELDER.md)):** Direkt editierbar sind ausschließlich vorhandene Projektabschnittstexte (außer `role`/`outcome`), Modulreihenfolge & registrierte Bildzuordnung, Serien-`captions`, `site.curatedCases` (1–5) sowie Journal-Kapitelbezeichnungen (`plates`). Rechte, Freigaben, Rollen-/Ergebnisbestätigungen, neue Projekte und neue Medien bleiben schreibgeschützt und erfordern die Aufnahme über die Quellverträge.

### E. Pflicht-Prüfpfad bei künftiger Inhaltsintegration

Bei jeder späteren Übernahme vorbereiteter Inhalte in die Hauptbasis (ohne erneute allgemeine Designrevision):

```sh
node tests/test_schema.mjs
node tests/test_asset_guard.mjs
npm run check
npm run build
npm test
npm run release -- --private-static
```

Anschließend gezielte Sichtprüfung ausschließlich der **neuen oder geänderten Inhalte** gegen den eingefrorenen E-Vertrag (`docs/DESIGN_RICHTLINIEN.md`: Typografie, Raster, beide Themes, Kontrast, Fokus, Links, `cover`/`contain`, mobile Ansicht).

---

## 3. Priorisierte Bestandsaufnahme fehlender bzw. unvollständiger Inhalte

**Stichtag:** 31.12.2026 (unmittelbar ermittelt aus `.local/catalog.json` und `content/*.json`, Snapshot `9a9736b986d445e9959040be2a61be6ec97a25e362d070947734516b7d192106`). Keine Platzhalter eingesetzt.

| Priorität | Bereich | Ist-Stand (belegt) | Konkret fehlend / offen |
|---|---|---|---|
| **P1** | **Profil & Positionierung** (`content/profile.json`, `tim`) | `name`, `positioning`, `contact.email` (`mailme@shaye.de`) vorhanden. `career`: `0`, `education`: `0`, `skills`: `0`, `responsibilities`: `0`, `cv: null`, `portfolio: null`. `tim`: `5` Bilder (alle max. `800×400` px). | Belegte Stationen (`career`, `education`, `skills`, `responsibilities` mit `evidence` & `approved`), ggf. CV/Portfolio-PDF-Entscheidung, Bestätigung der E-Mail-Erreichbarkeit, höher aufgelöste Profilbildquelle des identischen Motivs. |
| **P1** | **Kuratierte Hauptarbeiten** (`curatedCases` & `heroSlides`) | `curatedCases`: `oase` (`concept_unconfirmed`, 5 Abschnitte), `state-of-the-x` (`concept_unconfirmed`, 5 Abschnitte), `shaye-design` (`archive_draft`, 4 Abschnitte), `frontend-magazin` (`archive_draft`, nur 1 Abschnitt: `direction`). Alle 4: `roleConfirmed: false`, `outcomeConfirmed: false`. `heroSlides`: `4` Einträge, sämtlich `scope: "private"` (`0` `distribution`). `0` Case Studies mit `professional`-Block. | Bestätigung von Ursprung, eigenem Beitrag (`roleConfirmed`) und belegtem Ergebnis (`outcomeConfirmed`); Ausbau von `frontend-magazin`; ggf. Aufnahme beruflicher Arbeiten (z. B. Ebner GmbH nach Rechte-/Vertraulichkeitsklärung); finale Hero-Motive & Auswahl für `distribution`. |
| **P2** | **Übrige 8 Case Studies** | `jennifer-subke`, `walk-on` (`concept_unconfirmed`), `digitale-skulptur`, `alarmstufe-brot`, `kinderbuch`, `poster-und-prints`, `logos`, `shaye`: jeweils nur **1 Abschnitt** (`direction`), `roleConfirmed: false`, `outcomeConfirmed: false`, `stage: "normalized"`, `rights: "unknown"`. | Vertiefende Texte (Aufgabe, Prozess, eigener Anteil, Ergebnis), Bestätigung Auftrag vs. Konzept/Wettbewerb, ggf. neue kreative Arbeiten als eigenständige Case Studies. |
| **P3** | **Fotografische Serien** (5 Serien, 70 Bilder) | `architektur` (`13`), `landschaft` (`13`), `portrait` (`13`), `streetart` (`17`), `tierfotografie` (`14`). `captions`: `70/70` vorhanden. Dedizierte `alt`-Einträge im Katalog (`page.alt`): **`0/70`**. | Dedizierte, beschreibende `alt`-Texte getrennt von `caption`; Prüfung einer höher aufgelösten Vorlage für das Architektur-Auftaktmotiv; weitere fotografische Serien nach Bedarf; Personen-/Aufnahmerechte separat. |
| **P4** | **N05A Type Foundry & Schriftproben** (4 Familien, 10 Varianten) | `rift` (`3`), `opaque` (`1`), `frontend` (`1`), `ulmer-fraktur` (`5`). Alle `10` Varianten: `rights: "unknown"`. Alle `7` `.rar`-Demo-Downloads: `rights: "restricted"`. | Weitere Schriftfamilien, kuratierte Anwendungs-/Schriftproben, ggf. Rift-Bachelorarbeit; getrennte Klärung von Webnutzung und Download-Bedingungen. |
| **P5** | **Softwareprojekte** (4 Repositories) | `glide-to-do` (`1` Shot, `marketing`: nein), `chess-and-chains` (`1` Shot, `marketing`: nein), `steps` (`0` Shots, `marketing`: nein), `keyless` (`0` Shots, `tech: []`, `marketing`: nein). Zuletzt geprüft: `2026-12-26`. `softwareReady()`: **`0/4`**. | `marketing`-Blöcke (Zweck, Zielgruppe, Rolle, Grenzen, geprüfter Commit/Version, Linkbelege), versionsgleiche Screenshots für `steps` und `keyless`, belegte Funktionsbeschreibung/Tech-Stack für `keyless`. |
| **P6** | **Journal** (7 Beiträge, 61 Tafeln) | `blog-branding` (`13`), `blog-balance` (`7`), `blog-design-thinking` (`7`), `blog-farbenlehre` (`13`), `blog-hierarchie` (`9`), `blog-marketing` (`10`), `blog-styleguide` (`2`). | Entscheidung zur historischen Lücke `styleguide8.webp`–`styleguide12.webp`; barrierefreie Volltext-Transkriptionen für die 6 Infografik-Beiträge; endgültige Freigabe der Journal-Übersicht (bisher Arbeitsfassung); neue Journal-Beiträge. |
| **P7** | **Getrennte Veröffentlichungs- & Rechte-Gates (`HOLD`)** | `273/273` Medien `rights: "unknown"`, `10/10` Fonts `rights: "unknown"`, `7/7` Videos `rights: "unknown"`, `7/7` Downloads `rights: "restricted"`, `0` Einträge in `content/publication.json`. Impressum & Datenschutz offen (`BLOCKED`). | Redaktionelle Freigabe, Einzelrechte je Verwendung (60 Gruppen / 203 Verwendungen), Impressum & Datenschutz, Entscheidung über 263 historische Alt-URLs (davon 73 mögliche Entfernungen / 7 fehlende Ziele) und 14 historische Hosts, Live-Hosting/SFTP-Qualifikation & explizite Release-Autorisierung. |

> **Hinweis:** Bestand und Zahlen wurden rein lesend aus dem eingefrorenen Stand ermittelt. Der Design Freeze gilt unabhängig davon vollständig (`PASS`). Die Veröffentlichung bleibt **`HOLD`**.
