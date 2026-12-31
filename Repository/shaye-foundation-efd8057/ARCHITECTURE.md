# Architektur und Pflege (SHAYE 0.9.4)

**Design Freeze (31.12.2026 · PASS) & Content Completion.** Die persönliche Abnahme friert die Variante-E-Produktreferenz (`d9d371d`, `~/SHAYE-DF-01-04/`) ohne Architekturänderung ein. Künftige Inhalte aus Redaktion oder dem separat entwickelten [SHAYE Content Desk V2.5.2](docs/CONTENT_DESK.md) (`Repository/SHAYE-Content-Desk-V2.5.2/`, `PARTIAL`) nutzen ausschließlich die bestehenden Intake-, Inhalts- und Medienverträge gemäß [Content Completion](docs/CONTENT_COMPLETION.md) (`foundation_bridge.py` → `validateCatalog()`, `scripts/import.py`, `scripts/intake.py`, `scripts/asset-guard.mjs`). Keine neue CMS-, Backend- oder Runtime-Architektur. Veröffentlichung **`HOLD`**.

**Performance- & Build-Qualifikation (31.12.2026 · PASS).** `compose_distribution` bündelt die minifizierte E-Kompositions-CSS einmalig als inhaltsgehashte Datei `/_astro/composition.<hash>.css` statt inline in 45 HTML-Dateien; `tests/test_perf_budget.py` und `tests/perf_budgets.json` sichern HTML-/CSS-/JS-Budgets, `fetchpriority="high"` und Video-`preload="none"` dauerhaft ab. Details im [Performance-Vertrag](docs/PERFORMANCE_VERTRAG.md).

**DF-01 bis DF-04.** Private Ports 4396 und 4397. tests/df_index_visual.py übernimmt die drei bisherigen Prüfstellen aus ~/SHAYE-DF und ergänzt die Zustände des Index. tests/df_visual.py ergänzt die akzeptierten Vergleichsbilder um den neuen Stand. Die Bildquelle der übernommenen Zeilen steht in source.

**Historie · Audit III.** compose weist Rollen über data-ui und data-title zu. Die private Systemansicht lädt die Referenz auf Port 4377 und verknüpft unveränderte Bildschirmaufnahmen der Produktseiten mit Live-Zielen auf 4376. tests/audit3_visual.py erzeugt die Vergleichsdaten außerhalb der Distribution. Keine zusätzliche Produktionslaufzeit.

**RC1 · E.** Die Paketbasis bleibt 0.9.4. validateCatalog → Astro → variants/build.py → statische E-Dokumente. write_error entfernt strukturierte Daten der Startseite. scripts/synthetic10.py prüft deren Ausschluss. Nur render_generation → compare_headers ergänzt den privaten Bereich um review.html, review.js und review.css. Alle drei Quellen sind in der Studienidentität enthalten. Die Produktprojektion liest sie nicht. Die Live-Ansicht nutzt den separaten Produktursprung, Notizen sind an Origin und Commit gebunden. Die Studiengeneration bleibt vom content-Snapshot getrennt.

**V0.9.4.** scripts/release_manifest.py bindet die Ausgabe atomar an den Laufzustand. scripts/public_release.py prüft Eigentümerpin, aktuelle Auswahl und Ausgabebytes. [Releasevertrag](docs/RELEASE-0.9.4.md)

**V0.9.3.** scripts/public_release.py verwendet snapshot.plan und render_pair. Die unabhängige Freigabebindung prüft die ausgewählte Basis vor dem Rendern und die Ausgabe unmittelbar danach. [Releasevertrag](docs/RELEASE-0.9.3.md)

**V0.9.2.** Der [aktive Vertrag](docs/RELEASE-0.9.2.md) beschreibt die private E-Projektion, die isolierte Testausgabe und die gesperrte Produktion. Die bisherigen Versionen folgen als Verlauf.

**ODA R03.** scripts/release.mjs ist der Einstieg für den gesperrten Normalbetrieb und die isolierte Testprojektion. scripts/release_e.py bindet die geprüfte Ausgabe an ein Manifest neben dem statischen Baum. variants/references.py prüft die finalen Dokumente auf doppelte IDs und lokale sowie seitenübergreifende Sprungmarken. Die öffentliche Ausführung bleibt gesperrt.

**ODA R02.** Astro erzeugt eigenständige HTML-Dateien. Die isolierte Projektion ruft nach dem Build variants/build.py mit compose_distribution auf. Diese Stufe verwendet dieselbe E-Komposition wie die Vorschau. Die Prüfung verlangt data-design="E", schließt Studienmarker aus und bindet alle Ausgabehashes. Die Vorschau und der synthetische Test haben getrennte Eingaben. Die produktive Freigabe bleibt gesperrt.

PA2 behält Astro und die nachgelagerte Komposition bei. Eine private Generation enthält eine gemeinsame, beim Bau eingefrorene R-Ausgabe und die HTML-Ausgaben D/E. Alle drei Ursprünge verwenden nur die Medien dieser Generation. Keine Live-Kopplung an spätere dist-Builds. [Betrieb](docs/DESIGNSTUDIEN.md#pa2).

0.9.0 trennt privaten Entscheidungsentwurf, freigabebasierte Eingabeselektion und den festen synthetischen Testgraphen. Der reale Renderpfad bleibt gesperrt. Siehe docs/RELEASE-0.9.0.md.

## Private Gestaltungsebene

`variants/build.py` liest die durch Astro geprüften privaten HTML-Seiten aus dist. Seitenstruktur und Rollen werden vor Auslieferung in zwei getrennten HTML-Verzeichnissen aufgebaut. Der optionale Schalter `--study` des Vorschau-Servers liefert CSS, JS, Schriften und Medien aus R derselben Generation über SHAYE_STUDY_ASSETS. Ohne diesen Parameter verwendet der isolierte Testserver dist. HTML bleibt in der jeweils gewählten Studie. Die Vergleichsseite hat einen eigenen Server ohne Asset-Fallback. Kein Eintrag im öffentlichen Routenregister, kein Wechsel im Studio-Speicher. [Verfahren und Grenzen](docs/DESIGNSTUDIEN.md).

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
