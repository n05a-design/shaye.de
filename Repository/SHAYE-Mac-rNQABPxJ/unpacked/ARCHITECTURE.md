# Architektur und Pflege (SHAYE 0.9.0)

0.9.0 trennt privaten Entscheidungsentwurf, freigabebasierte Eingabeselektion und den festen synthetischen Testgraphen. Der reale Renderpfad bleibt gesperrt. Siehe docs/RELEASE-0.9.0.md.

## Datenfluss und Integrität

Der private Import benötigt das V1.2.0-Audit (`snapshot/2026-12-25`, `asset_matrix.csv`, `font_registry.csv`, `component_inventory.csv`, `rights_matrix.csv`, `dependency_graph.json`, `url_matrix.csv`). `scripts/import.py` verifiziert **jeden physischen Quellpfad** vor jeder Deduplizierung gegen alle relevanten Register (`rights_matrix`, `asset_matrix`, `font_registry`, `component_inventory`), erkennt Kollisionen gekürzter 20-Hex-IDs und führt Rechte pro Nutzung (`usages[]`, Rangfolge `restricted > unknown > cleared`).

| Ebene | Speicherort | Bedeutung |
|---|---|---|
| Original | externer Snapshot | Unveränderte schreibgeschützte Referenz |
| raw | `.local/raw.json` | Extrahierte Textblöcke, Pfad und SHA-256 |
| normalized | `.local/catalog.json` | Lokale Medien, Fonts, Videos (inkl. Dauer/Codec/Ausgabehash) und externe Screenshots |
| Cache-Manifest | `.local/cache_manifest.json` | Versionierte Pipeline-Hashes, Quell-/Ausgabehashes, atomare Writes |
| Externer Cache | `.local/external_cache/` | Schlüssel `sha256(repo@commit:path:blobSha)`; kein stiller Netzabruf im Normalimport |
| Redaktion | `content/*.json` | Typisierte Case-Module (`layouts.json`), feste IDs (`site.json`), Studien (`studies.json`), Entwurfsstatus (`editorial.json`), Tafelnamen (`plates.json`) |
| reviewed | `src/lib/schema.ts` | Reine fail-closed Zod- und Referenzvalidierung |
| published | `scripts/public-policy.mjs` | Separater transitiver Rechtegraph; `content/publication.json` ist leer (`0` Freigaben) |

## Bild-, Font- und Videoverarbeitung

- Bilder: Format-Allowlist (`WEBP`, `PNG`, `JPEG`), Pixel-Obergrenze (`50 MP`), `im.seek(0)`, EXIF-Transposition und Metadatenentfernung, Lanczos-Skalierung auf bis zu `480`, `960`, `1800` px mit Mindestdimension `>= 1` (`D21`), WebP Qualität `88`, Methode `4`.
- Videos: stummer Stream (`-an`, `-map_metadata -1`, `-c:v copy`, `-fflags +bitexact`) in **suchbare temporäre WebM-Dateien** geschrieben, sodass Containerdauer und Seek-Cues erhalten bleiben; `ffprobe` erzwingt exakt `["video"]` und Dauer `> 0`. Poster bei `0.5 s`.
- Fonts: `fontTools` prüft `fvar`-Achsen gegen `font_registry.csv` und extrahiert die `cmap`-Codepunkte. Routenspezifisches `@font-face` (`src/lib/media.ts`) lädt pro Seite nur tatsächlich genutzte Varianten; `font-weight`-Ranges werden nur emittiert, wenn CSS-gültig (`1..1000`).

## Modulare Frontend-Architektur (`R15`)

- `src/lib/schema.ts`: reine `validateCatalog()`-Funktion (gemeinsam genutzt von `src/catalog.ts` und `tests/test_schema.mjs`).
- `src/lib/routes.ts`: `SECTIONS`, `PRIMARY_NAV_SLUGS` (DOM-Reihenfolge === visuelle Reihenfolge, `Suche` zuletzt), `activeSectionFor()`.
- `src/lib/media.ts`: `fontsForRoute()`, `buildRouteFontCSS()`, `axisLabel()`.
- `src/lib/discovery.ts`: Suchkategorien.
- `src/catalog.ts`: konfigurierbar über `SHAYE_CONTENT_DIR` und `SHAYE_CATALOG_FILE` (ermöglicht `npm run build:fixture` ohne Codeänderung).
- `src/layouts/BaseLayout.astro`, `Header.astro`, `Footer.astro` sowie schlanker Dispatcher `src/pages/[...slug].astro` über `HomeView.astro`, `WorkIndexView.astro`, `PhotographyIndexView.astro`, `JournalPostView.astro`, `SystemLibraryView.astro`, `Case.astro`, `Foundry.astro`, `Gallery.astro`, `Discovery.astro`, `Lab.astro`, `Software.astro`, `Tester.astro` und `Media.astro` (explizite `slot`-`sizes` und gezieltes LCP-`fetchpriority="high"`).
- Progressive Enhancement in `src/client.ts`: OS-Theme-Listener (`matchMedia`), instanzbezogene Galerie/Lightbox mit synchronisierter `activeAssetId`, ID-basierte Filter (`data-series`), vollständiger Font-Tester-Reset, Lab-Steuerung (`Neu abspielen`, `Pause`, `Zurücksetzen`) und Such-Deep-Links unter Erhalt fremder Query-Parameter und Fragment (`popstate`).

## Build-, Prüf- und Exportgrenzen (`D22–D25`, `D32`, `R06`, `R09`)

- `scripts/asset-guard.mjs` prüft exakte relative Pfade, Typen, fehlende/zusätzliche Dateien, Symlinks und in einer separaten Funktion alle SHA-256-Hashes sowie den `HOLD`-Status.
- `astro.config.mjs` bindet `shayePrivateGuard` direkt in `astro:build:start` und `astro:server:start` ein; `npm run build` und `npm run dev` prüfen denselben Guard vorab.
- `scripts/serve.mjs` ist ein lokaler Loopback-Vorschau-Server (`GET`/`HEAD`, `405`, Single-Byte-Range `206`/`416`, query-erhaltender `308`-Redirect, `Host`- und `realpathSync`-Grenzen, CSP inkl. `media-src 'self'; font-src 'self';`, `Referrer-Policy: no-referrer`). Kein Produktionsserver.
- `tests/verify_refs.py` prüft HTML-Attribute, Cross-Page-Fragmente, `poster`, `object[data]`, `srcset`, externe Protokolle und CSS-`url(...)`. Sämtliche Python-Gates nutzen explizite Fehler statt `assert` (`python -O`-fest).
- `tests/expectations.json` versioniert alle Sollwerte.
- `scripts/review.py` exportiert Quellcode **bytegleich** (ohne globale Regex-Ersetzung) und prüft ihn read-only gegen private Pfade/E-Mails; redaktionelle CSV-Notizen behalten `?` und `#`, CSV-Formeln werden auch mit führendem Whitespace abgewiesen.
- `scripts/public-policy.mjs` simuliert nur ein enges Einzelfallmodell. Der echte gerenderte Graph fehlt. Alle realen Exporte bleiben auch nach positiver Simulation in `scripts/release.mjs` gesperrt.

## Home und Projektbilder

HomeView liest die Reihenfolge aus site.curatedCases. Fragmentlinks und CSS :target / :has wählen einen Einstieg ohne zusätzliche HTML-Routen. A übernimmt das erste Werk aus der Folge. Nur die aktive C-Ansicht zeigt den vorhandenen manuellen Bildwechsel. direction.css erweitert die vorhandenen Tokens. Im Hero steuert crop den CSS-Wert object-fit und focal ein Prozentpaar für object-position zwischen 0 und 100. Ohne Angaben gilt die Bildmitte, bei Cover flächenfüllend, bei Poster und Split eingepasst. Der mobile Satz stellt den Titel bei State und SHAYE unter das Bild.


## Lokales Studio

Die führende Spezifikation steht in docs/STUDIO_ARCHITECTURE.md, die Feldabdeckung in docs/FELDER.md. Das Studio liegt außerhalb von src und public. Es teilt die Schemafunktion und die Astro-Komponenten über den isolierten Vorschau-Build. design/design-contract.json führt die isolierte Studio-Projektion. Die gemeinsamen Farbrollen werden gegen die vorhandenen Website-Tokens geprüft. Keine neue Laufzeitabhängigkeit.

## 0.7.0 · Getrennte Ausgabewege

Private Astro-Seiten, Studio-Vorschau und synthetischer Testgraph bleiben getrennt. [Ausgabegraph](docs/GRAPH-0.7.0.md) beschreibt die fest gebundene Testsyntax und ihre Grenzen. Das öffentliche Release bleibt deaktiviert. Zur Übernahme in eine neue Entwurfsgeneration siehe [Studio-Vertrag](docs/STUDIO_ARCHITECTURE.md). Labordaten und Prüfgrenzen stehen im [Qualitätsbericht](docs/QUALITY-0.7.0.md).

## 0.8.0 · Synthetische Astro-Projektion

[Infrastrukturvertrag](docs/INFRA-0.8.0.md) führt Quellgrenze, Rollen und Rollback. Die einzige Änderung der vorhandenen Darstellung betrifft Vorschauhinweis und Profiltrennung. Das Studio behält seinen privaten Revisionsvertrag. Die öffentliche Testkomposition wird aus registrierten Quellen in einem neuen Arbeitsordner gebaut.

Die Modusleiste wird in Gallery.astro mit einer Scripting-Medienabfrage vor dem Initialisieren geometrisch berücksichtigt. tests/gallery08.py misst die obere Bildkante vor und nach der Aktivierung. Die CI-Vorprüfung validiert im entpackten Review die Prüfsummen und die Quittung zuerst. Ohne Freigabe bleibt die Zahl realer Ausgabedateien null.

## R10 · Isolierte Testprojektion
scripts/inventory.mjs verwendet validateCatalog, portfolioSections und fontsForRoute. scripts/projection09.py hält Feldidentitäten und Quellhashes getrennt. Nur scripts/synthetic10.py verbindet den vollständig fixierten Testkatalog mit dem Renderer. In einer leeren Arbeitswurzel stehen ausschließlich im Testmanifest gebundene Dateien. src/render.ts ist privat voreingestellt. Nur die temporäre Kopie erhält das Testprofil. Kein Umschalter im Browser. Der gesamte erlaubte Fixture-Bestand wird vor dem Rendern geprüft, keine Auswahl beliebiger Teilmengen. Der feste Plan bindet auch UI-Quellen, Suchindex, SEO, Medien, CSS und Vite-Chunks. Der tatsächliche Aufruf für reale Daten bleibt gesperrt.

## Delta R10
scripts/snapshot.mjs selektiert das validierte Modell. scripts/snapshot.py bindet die Eingaben, Verwendungen, Teilrouten und Testdownloads an einen synthetischen Grant. Die Autorität bleibt im Test. scripts/evidence10.py prüft das separate feste Profil vor dem Review. scripts/attribution.py arbeitet privat auf dem historischen Register. scripts/intake.py erstellt ausschließlich Kandidaten für Studio. Das reale Release bleibt gesperrt.
