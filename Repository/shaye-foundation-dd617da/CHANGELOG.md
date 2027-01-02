## Q01–Q33 · technische Nachprüfung unter HOLD

- Prüfe Quellen und Ausgabemanifeste, CSS-Cache, Metadaten, Ladeprioritäten und lokale HTTP-Varianten. Aggregiere echte Builds, synthetische Skalierung, Browser, Lighthouse, Regressionen und Negativkontrollen im privaten Prüfregister.
- Der persönliche Design Freeze bleibt akzeptiert. Q04 ist wegen des offenen Pillow-Advisory fehlgeschlagen, Q28 ohne externen Runner blockiert. Details in PROJECT_STATE.md und docs/PERFORMANCE_VERTRAG.md.
- **Ganzheitliche Prüfung & Optimierung (31.12.2026 · HOLD):**
  - Reale macOS-Darwin-Host-Qualifikation für `SHAYE Content Desk V2.5.2` (`qualify_host.py` + `verify_host.py --expected-os Darwin`, `17/17 PASS` über Chromium, Firefox und WebKit inkl. IndexedDB-Persistenz, Reload-Löschung und Browser-Neustart; privater Nachweisordner `~/SHAYE-Host-252-20261231-164859/`) sowie `foundation_bridge.py inventory` (`44` Routen) verifiziert (`docs/CONTENT_DESK.md`, Praxisabnahme `1/6`).
  - Fest codierte Benutzerpfade in `scripts/` und `tests/` portabel über `Path.home()` / Umgebungsvariablen ersetzt (`0` Treffer), `19` statische `ruff`-Befunde auf `0` bereinigt, `/type/` Mobile Lighthouse per 5-Lauf-Median auf Performance `100` (`99–100`, LCP `1257,2 ms`, CLS `0`) bestätigt (`0` visuelle Änderungen), `Pillow 13.0.0` (`CVE-2026-137940`) ohne Upstream-Fix und ohne `ImageMath`-Nutzung dokumentiert; `npm run check`, `tsc --noEmit`, `npm test`, `npm run probes`, `test_perf_budget.py`, `24/24` Mutationen und `git fsck --full` bestanden.
- **SHAYE Content Desk V2.5.2 (31.12.2026 · HOLD):** Eigenständiger Offline-Eingabehelfer (`SHAYE-Content-Desk-V2.5.2.zip`, SHA-256 `81cee8c9...`) mit neuem unabhängigem Host-Verifier (`verify_host.py`), erweiterter nativer Persistenz-/Löschprüfung, `168/168` synthetischer Regression und `foundation_bridge.py` in `docs/CONTENT_DESK.md` dokumentiert und in die Ablage (`Repository/SHAYE-Content-Desk-V2.5.2/`) aufgenommen.

# Änderungsprotokoll

## V1.0.0-RC1 · Performance, Code Quality & Static Build Qualification · 31.12.2026 · HOLD

- **E-Kompositions-CSS & Styles:** `/system/`-Review-Regeln aus `variants/E.css` nach `variants/review.css` ausgelagert, Duplikate bereinigt, `Gallery.astro`-Inline-Style in `src/styles/identity.css` überführt (`26` Inline-`<style>`-Tags entfernt), minifiziertes E-CSS in `compose_distribution` als `/_astro/composition.<hash>.css` externalisiert und `404.html`-Font-CSS verschlankt (`-1,82 MB` Gesamtausgabe, `-77,4 %` HTML roh).
- **LCP, `sizes` & Client:** `fetchpriority="high"` auf `.billboard` (`series`/`profile`/`fotografie`/`work`), `Discovery.astro` (`eager` für erste 2, `priority` für 1.) und `/blog/` (`eager` für erste 2); `44vw`/`86vw` für `.grid .card` in E; `src/client.ts` von `innerText`-Reflows und wiederholten DOM-Abfragen bereinigt.
- **Build & Hosting-Vorlage:** Redundante Vor-/Nachprüfungen in `scripts/build.mjs` und `scripts/private_static.py` entfernt; `docs/hosting/alfahosting.htaccess.template` (`FilesMatch` + `Vary: Accept-Encoding`) korrigiert.
- **Dauerhafte Qualifikation:** `tests/perf_budgets.json`, `tests/test_perf_budget.py`, `tests/perf_qualify.py` und `docs/PERFORMANCE_VERTRAG.md` ergänzt; synthetische Pins (`tests/projection-oda04.json`, `tests/public-fixture.json`, `tests/test_public_release.py`) auditiert nachgeführt. Visueller Pixel-Abgleich gegen `~/SHAYE-DF-01-04/` (`32/32`, `0,0 %` Differenz), Reproduzierbarkeit, Cache, Skalierung und `DF-01`–`DF-04` bestanden. Veröffentlichung bleibt **`HOLD`**.

## V1.0.0-RC1 · Verbindlicher Design Freeze & Content Readiness · 31.12.2026 · HOLD

- Eigentümerentscheidung vom 31.12.2026 dokumentiert: vollständige persönliche Designfreigabe (`PASS` / `ACCEPTED`) für alle Gestaltungsbereiche einschließlich `DF-01` bis `DF-04` auf Basis von Produkt `d9d371d`, Regressionstests `5245820` und `/Users/shaye/SHAYE-DF-01-04/` (`1901` Prüfsummen).
- Gestalterische Entwicklungs- und Konsolidierungsphase in `ROADMAP.md`, `PROJECT_STATE.md`, `docs/ENTSCHEIDUNGEN.md`, `docs/DESIGN_RICHTLINIEN.md` und `docs/OA-RC1-MATRIX.md` abgeschlossen; historische Prüfergebnisse unverändert bewahrt.
- Phase **Content Completion** über `docs/CONTENT_COMPLETION.md` vorbereitet (Schnittstellen für künftige Content-Desk-Ausgaben, bestehende Intake-/Inhalts-/Medienverträge, priorisierte Bestandsaufnahme offener Inhalte ohne Platzhalter). Keine Änderung am SHAYE Content Desk, an Produktcode, `content/*.json`, `package.json` (`0.9.4`) oder `dist/`.
- Veröffentlichung bleibt strikt **`HOLD`**.

## Historie · RC1 · Design Freeze vorbereitet · 31.12.2026

VR4 ist gestalterisch akzeptiert. [Alle vier Details](http://127.0.0.1:4397/system/#design-freeze) in ~/SHAYE-DF-01-04 bleiben bis zur persönlichen Bestätigung offen. Produkt d9d371d hält den Theme-Schalter rechts neben dem Index und die gesamte Kopfzeile beim Öffnen stabil. Es erhält 753bdff. Dieser Stand trennt die Schriftproben von der Linklinie, verstärkt die große Fotomarke und richtet die Kopfmarke am Raster aus. [Matrix](docs/OA-RC1-MATRIX.md) · [Vertrag](docs/DESIGN_RICHTLINIEN.md). Keine Produktionsfreigabe.

## Historie · Audit III · HOLD

[Website](http://127.0.0.1:4376/) · [14 Punkte](http://127.0.0.1:4377/system/#audit-iii) · [Konsistenz](http://127.0.0.1:4377/system/#konsistenz). Produkt e0c0abd einschließlich der privaten Systemkorrektur 1da2b1a. ~/SHAYE-VR4 bleibt lokal. Gemeinsame E-Rollen, Markenrichtung, Galerie, Vorschauen, Profil und Lesesatz geändert. [Matrix](docs/OA-RC1-MATRIX.md) und [Bedienung](SHAYE_BEDIENUNG_UND_WARTUNG.md). Sichtbare Änderungen und Journal-Satz persönlich prüfen. VR3 und frühere Berichte bleiben historisch.

## V1.0.0-RC1 · Visual Review III

13 gezielte Korrekturen in E. Markenbreite und getrennte Bewegungsrollen, präzise Tester, verlinkte Kategorien, Fotografie ohne Zwischentext, Suchcover mit eigener Verwendungsbindung, zwei Galerieansichten und Journal im Profil. Die private Nachabnahme bleibt getrennt vom Produkt. [Matrix](docs/OA-RC1-MATRIX.md) · HOLD.

## V1.0.0-RC1 · Private Nachabnahme

- E-System mit Live-Breiten, Schriftrollen und lokalen, exportierbaren Prüfnotizen je Stand.
- K-Grenze im Rift-Tester benannt. Fehlerdokument ohne geerbtes JSON-LD. Synthetische Pins an den geprüften Ausgabediff angepasst.
- Portable RC1-Prüfungen, korrigierter Schnittwechseltest und synthetischer Pflegeablauf. Keine Migration der Inhalte oder Freigabe.

## 1.0.0-RC1 · Owner Design Revision & Product Completion · 30.12.2026

- Alle 23 persönlichen Auditbefunde (`OA-RC1-01` bis `OA-RC1-23`) systemisch umgesetzt:
  - SE-Rift `K`-Interpolationsfehler (`OA-RC1-12`/`22`), optische Harmonisierung (`OA-RC1-02`/`15`), Ulmer Fraktur `Filled`-Standard & `font-optical-sizing: none` (`OA-RC1-03`/`17`), `f_t`-Ligatur auf „Schriftfamilien“ (`OA-RC1-16`).
  - Startseite: Rift `futr: 100` Hover/Fokus/Touch (`OA-RC1-04`), größerer gelber Showcase mit `wght`/`wdth`/`mono` & konsolidierten Links (`OA-RC1-05`), `object-fit: cover` für Oase-Hero (`OA-RC1-13`).
  - Tester: nur SE-Rift-Variable, wirkungsloser Rift-Regler ausgeblendet, Zeilenhöhe max `1.4`, Hinweis unter Container (`OA-RC1-07`).
  - Navigation/Header/Medien: N05A bestätigt (`OA-RC1-09`), einheitliches „Text vor Bild“ (`OA-RC1-10`), gemischter Satz + einheitliche First-Letter-Wide-Animation (`OA-RC1-11`/`18`), Underline `.15em` & Profil-Outline entfernt (`OA-RC1-14`), Masonry als Standard (`OA-RC1-08`), „5 Serien“ visuell entfernt (`OA-RC1-19`), kontextbezogene Medienbezeichnungen (`OA-RC1-20`), Hero-Studien unterscheidbar (`OA-RC1-01`).
  - Profil & Kontakt: aligned 2-Spalten-Profillayout (`OA-RC1-21`), Opaque-Link lesbar (`OA-RC1-06`), radikal minimalistische Kontaktbühne ohne Footer-CTA (`OA-RC1-23`).
- Theme-Kontrolle (`meta[name="color-scheme"]`, `only light`/`only dark`) gegen automatischen Browser-Dark-Mode ergänzt.
- Produktionsvorbereitung: `src/lib/seo.ts` JSON-LD, KI-Such-differenzierte `robots.txt` (`OAI-SearchBot` erlaubt, Trainingsbots gesperrt), Alfahosting `.htaccess`-Vorlage, Live-TLS-1.3-Prüfung, Anforderungsmatrix (`OA-RC1-MATRIX.csv/.md`), 17 Eigentümer-Antworten und interaktive Nachabnahme unter `/system/#nachabnahme`.
- Veröffentlichung bleibt auf **HOLD**.

## 0.9.4 · Production Qualification

Atomare Manifestübernahme, PENDING-Markierung, externe Pin-Kontrolle und explizite Indexierungsentscheidung. Lokale Hosting- und Wiederherstellungsprobe. [Releasevertrag](docs/RELEASE-0.9.4.md)

## 0.9.3 · Owner Acceptance & Release Preparation

Der öffentliche E-Adapter bindet die Auswahl, die Nutzungen und jede Ausgabedatei an eine externe Freigabe. Der synthetische Test enthält eine eigenständige Fehlerseite. Die reale Veröffentlichung bleibt gesperrt. [Releasevertrag](docs/RELEASE-0.9.3.md)

## 0.9.2 · Real Static Distribution · 29.12.2026

- Privaten E-Export mit isolierter Projektion, doppeltem Build und Manifest ergänzen.
- 44 Portfoliorouten und eine Fehlerseite als statische HTML-Dokumente erzeugen.
- Alle fünf persönlichen Entscheidungen auf der privaten Systemseite zusammenführen.
- Foundry-Titel auf unterstützte Schriftachsen begrenzen.
- Testvertrag, Bedienung und Hostinggrenzen aktualisieren. Produktion HOLD.

## 0.9.1 · ODA R03 · 29.12.2026

- Regulärer Release-Einstieg mit isolierter E-Testprojektion und Manifest. Der öffentliche Export bleibt gesperrt.
- Finalen Dokumentbestand auf doppelte IDs und kodierte Sprungmarken prüfen.
- Lokale Ersatzschrift der Wortmarke metrisch anpassen und experimentelle Rift-Achsen kennzeichnen.
- Eigenständiger Testvertrag für R03. Frühere Quittungen gelten für ihre jeweiligen Quellen.

## 0.9.0 · ODA R02 · 29.12.2026

- Projektgalerien erhalten Modul-IDs und verweisen für wiederholte Tafeln auf das jeweilige Bild im oberen Modul.
- E wird in der isolierten Testausgabe verbindlich komponiert. Der Slider unterstützt ausgewählte Zieltypen und einen Texteinstieg bei leerer Auswahl.
- Testverträge für die geänderte Transportausgabe und das synthetische E-Profil aktualisiert. Produktionsfreigabe weiterhin HOLD.

## 0.9.0 · ODA-01 · 29.12.2026

Privater E-Stand mit kontrollierten Schriftachsen, Mindestlaufweiten, Index-Kurzname, Titelpriorität im Journal, fokussierter Projektgalerie, korrigierten Bildflächen und Oase im Auftakt. Die synthetische ODA-Projektion schließt Lab und System aus. Frühere fest gebundene Testprofile benötigen eine neue Qualifikation. HOLD.

## Unveröffentlicht · PA2

GHA01–08. Geschlossene Studiengeneration mit gemeinsamer Astro-Kopie, Byteprüfung beim Neustart, Browserquittungen, erneute Intake-Prüfung und getrennte Bildreferenzen. IR01 vereinheitlicht die Ziffernprobe der historischen Ulmer Fraktur auf 2 und 5. Kein Schrift-, Daten- oder Versionswechsel.

## Unveröffentlicht · PA1 · HOLD

52 transparente Motive erhalten explizite Träger in Ansicht und Dialog. Das Schrift-Lab verwendet zum Panel passende Kontraste. Die Videoabmessungen stehen vor dem Laden fest. Systemseiten zeigen aktive Farbwerte und verweisen auf echte Startabschnitte. Neue Darstellungs- und Negativprüfungen, getrennte Vergleichsbilder und aktualisierte synthetische Bindungen. Rollenvertrag, Studio-Schema, Inhalte, Rechte und Produktversion unverändert.

## Unveröffentlicht · Zwei vollständige Designstudien · HOLD

D und E ergänzen den Bestand über die gemeinsame private Astro-Ausgabe. Lokaler Routenvergleich mit Bildschirm- und Farbauswahl, Ganzseiten und exportierbaren Notizen. Prüfungen für Inhaltsgleichheit, Studio-Vorschau, Medien, Browser, Fokus und Darstellung hinzugefügt. [Nachweise](docs/DESIGNSTUDIEN.md).

## Unveröffentlicht · WX01–05 · HOLD

Trennt Arbeiten und Software in der Navigation, verknüpft die Startstudien mit dem Profil und inszeniert Oase und SHAYE Design individuell. Ergänzt Archivsprünge, kompaktere Bildansichten und Kontaktwege. Der Nutzungsnachweis umfasst nun auch die Identität auf Home und Projektseiten. [Prüfstand](docs/WEBSITE-WX.md).

## 0.9.0 · Release Candidate

Verknüpft synthetische Ausgabebytes, Requests und URL-Entscheidungen. Prüft zwei unterschiedliche Releases und die Archivmitgliedschaft. Ergänzt den lokalen Entscheidungsentwurf und die Auswahl vor dem Rendern. RC1 blockiert. Feature Freeze und HOLD bleiben bestehen.

## 0.8.0 · Infrastruktur und lokale Release-Prüfung

- Reserviere die umbruchabhängige Höhe der Galeriebedienung bis zur Initialisierung. Erhalte die Ansicht ohne JavaScript.
- Gleiche serverseitige HTTP-Transfers und Videoquelle mit den erlaubten Ressourcen ab. Erhalte das historische Webpfad-Alias beim CSV-Export.

- Prüfe Fallidentitäten, Rohdaten und Laborgrenzen gegen einen separaten Plan. Verknüpfe Ergebnisse mit Quelldigests und Build.
- Trenne die Footer-Version der Vorschau vom synthetischen Profil. Verwende gemeinsame Komponenten mit eigenem Katalog.
- Prüfe Bytegraph, Abrufe, Zugriffsgrenzen, Releasewechsel, Rücknahme und URL-Kandidaten lokal. Keine neue öffentliche Freigabe.
- Vergleiche DPR, Bildauswahl und Layoutverschiebungen. Unveränderte Studio-Revisionen und Designrollen.

## 0.7.0 · Performance, Accessibility, SEO und Ausgabegraph

- Zwei isolierte synthetische Seiten mit festem Sollmanifest, Nutzungsgraph und HTTP-Gegenprobe. Reale Freigaben bleiben leer.
- Getrennte Messwerte für Transfer und Inhaltsgröße, kalte und warme Profile. Frühe Menüsteuerung, responsive Bildauswahl und Videoabruf bei Bedarf.
- Vollständige Fokusringe in der Galerie und Umbruch der Tablet-Navigation bei Textvergrößerung.
- Vorschau unter reservierter Metadaten-Domain, Robots-Sperre, Social-Metadaten und 263 nicht aktive URL-Kandidaten.
- Strengere Auswahlprüfung und über Staging bestätigte neue Studio-Generationen. Bestehende Ketten bleiben unverändert.

## R06 · Nachtrag zum abgeschlossenen Stand 0.6.1

- Glide-System V1.141.39, Shell 0.24.1 und Bento 0.12.0 als methodische Referenz qualifiziert. Quellen, Transfers, Spiegel und negative Prüffälle ergänzt.
- Fokusabstand im Studio und Platz für nachladende Miniaturen gesichert. Tastaturprüfung für echte Zoomstufe und simulierte Textvergrößerung ergänzt.
- Historische Vorlagen separat gehalten, V0.7.0 konkretisiert. Keine Änderung an Produktversion, Schriften, Rechten oder Veröffentlichungsmenge.

## 0.6.1 · Studio Consolidation & Editorial Integrity

- Eigene Speicherquittung, Statusabfrage, getrennte Konflikt- und Vorschauzustände, kontrollierter Prozesswechsel.
- Private Basisprüfung und Generationen, Vergleich, Sicherung und Wiederherstellung.
- Journal-Kapitel, Fehler am Feld, Budgetanzeige, kompakte Aktionsleiste und System-Theme. Alte Revisionen bleiben lesbar.
- R05-Proben, parallele Prozesse, Abbruch, Übernahme und reale Vorschauen im Testvertrag.

## 0.6.0 · Content Studio & Design Governance

- Lokaler Studio-Dienst, Entwurfsformat 1 und isolierte Astro-Vorschau für Projekte, Bildunterschriften und Home.
- Rollenvertrag 1.0.0, vier gespiegelte Skills, Drift-, Kontrast-, Browser-, Konflikt- und Wiederherstellungstests.
- Strengere Medienbindung im Freigabemodell. Aktive Home-Studie, interne Pfeile, kurzer typografischer Einschub und erweiterte Galerie.

## 0.5.0 · lokale Designstudien

- Drei native Home-Einstiege, neue Projektfolge, Bildpositionen und kompaktere Serien, Tester, Journal- und Softwareeinstiege.
- Geschlossene Freigabesimulation, vollständige Sperre realer Exporte und konsistente Tastaturfolge bis zur Themenwahl.
- Entkoppelte Browsermatrix, dekodierte Screenshots, visueller Vergleich und erweiterte Fixture-Anleitung.

## 0.4.0 · 26.12.2026 · privat

- **Daten- & Medienintegrität (`R01`, `R02`, `D19–D21`, `D29–D31`)**: `scripts/import.py` verifiziert jeden physischen Quellpfad gegen `rights_matrix`, `asset_matrix`, `font_registry` und `component_inventory` vor jeder Deduplizierung, prüft gekürzte 20-Hex-IDs auf Kollisionen, führt Rechte pro Nutzung (`restricted > unknown > cleared`), begrenzt Extremformate auf Mindestdimension `1`, erzeugt suchbare WebM-Container mit geprüfter Dauer/Codec, schreibt Derivate atomar über `.local/cache_manifest.json` und speichert externe Projekt-Screenshots unter `Repo+Commit+Pfad+Blob-ID` ohne stille Netzabrufe.
- **Schema & Modularisierung (`R01`, `R15`, `D29`, `D30`)**: Typisierte Case-Module in `content/layouts.json` (50 Module über zwölf Arbeiten, keine positionsabhängige Medienauswahl oder globale Video-Arrays), explizite Konfigurations-IDs in `content/site.json`, Objektformat in `content/studies.json`, reine Validierungsfunktion `src/lib/schema.ts` mit Hash-Bindungen, Rollen-, Achsen- und Host-/URI-Prüfungen sowie modulare Aufteilung in `src/layouts/BaseLayout.astro`, `Header.astro`, `Footer.astro` und Seitentyp-Views.
- **Build-, Prüf- & Exportgrenzen (`R06`, `R09`, `D22–D24`, `D32`)**: Exakter Pfad- und Hash-Guard (`scripts/asset-guard.mjs`) direkt in `astro.config.mjs`, `scripts/build.mjs` und `scripts/dev.mjs` integriert; `tests/verify_refs.py` ergänzt Cross-Page-Fragmente, `poster`, `object[data]`, `srcset` und CSS-`url(...)`; sämtliche Python-Qualitäts- und Schutzgates verzichten auf `assert` (fest gegen `python -O`). Preview-Server `scripts/serve.mjs` unterstützt `GET`/`HEAD`, `405`, Single-Byte-Range (`206`/`416`), query-erhaltende `308`-Redirects und strikte Sicherheitsheader. Separates transitives Freigabemodell in `scripts/public-policy.mjs`; reale `content/publication.json` bleibt leer (Exit 2).
- **Interaktion, Navigation & Motion (`R03–R05`, `D26–D28`)**: Einheitliche DOM- und visuelle Navigationsreihenfolge (`Suche` am Ende, `order: 10` entfernt), aktive Hauptkategorie auf Kindrouten, OS-Theme-Synchronisation (`matchMedia` `change` + validierter Storage-Fallback), instanzbezogene Galerie/Lightbox mit synchronisierter `activeAssetId` und Fokusrückgabe, ID-basierte Filter auf `/fotografie/`, verständliche Font-Achslabels mit vollständigem Reset, Lab-Steuerung (`Neu abspielen`, `Pause`, `Zurücksetzen`) und Such-Deep-Links unter Erhalt fremder Query-Parameter und Fragment (`popstate`).
- **Art Direction, Migration, Performance & Review-Paket (`R07`, `R08`, `R10–R14`, `R16–R18`, `D25`, `D33`, `D34`)**: Kuratierte Startseite ohne unbestätigte Berufsbezeichnungen, individuelle Farbwelten und Dramaturgien (Oase `cobalt`, State of the Unknown `monochrome`, Frontend Magazin `signal` mit `spreads`, SHAYE Design `identity`), Typografie-First-Foundry-Hero, transparente Entwurfs- und Rechtstrennung (`/recht/`), explizite `Media.astro`-Slots und routenspezifisches `@font-face`. Hostbasierte URL-Migration (`14` Hosts, `16` einzeln klassifizierte Alt-URLs, `263` Zeilen). Bytegleicher Quellcode-Export mit Read-Only-Privacy-Scanner (`scripts/review.py`), Erhalt von `?`/`#` in CSV-Notizen, synthetisches lauffähiges Fixture (`scripts/make_fixture.py`, `npm run build:fixture`).

## 0.3.0 · 26.12.2026 · privat

- 51 statische Seiten, zwölf Arbeiten, fünf Fotoserien mit 70 Bildern, neun neue historische Projektseiten sowie Suche und Detailansichten für vier Softwareprojekte und fünf Studien.
- Modulare Fallstudien und drei alternative Einstiege, Galerieansichten, Schriftzeichen und Achsenprüfung, Zeilenhöhensteuerung, Journalverzeichnisse und ein strukturiertes Profil ergänzt.
- Historische HTML-, URL- und Asset-Entscheidungen getrennt dokumentiert. Video ohne Ton und zwei versionierte Projektbilder sind in der privaten Vorschau verfügbar.
- Lokale Tests und bereinigtes Review-Paket erweitert. Keine öffentliche Freigabe.

## 0.2.0 · 26.12.2026 · privat

- Astro-Prototyp in einen unabhängigen SHA-256-Entwicklungsstand mit 32 statischen Seiten überführt.
- Platzhaltermotive durch lokale Derivate und Systemschriftproben durch zehn registrierte Fontvarianten ergänzt. Gemeinsame Navigation, Farbschemata, Karten, Bildbetrachtung und Komponentenbibliothek umgesetzt.
- Drei historische Projekte mit getrennten redaktionellen Einordnungen, fünf Serien, vier Schriftfamilien, sieben Journal-Einträgen und vier Softwareprojekten verbunden.
- Deterministische lokale Routen, privates Medienregister, URL-Matrix und blockierten Veröffentlichungsprozess eingerichtet.
- Schema-, HTTP-, Browser-, Accessibility- und Wiederholungsprüfungen ergänzt. Keine Änderungen am ursprünglichen Repository oder an geschützten Anwendungen.

## Unveröffentlicht · R10 auf 0.9.0

Kanonisches Gzip und getrennte Medienabnahme, Windows-Prüfungen, synthetische Astro-Projektion, ergänzte Nutzungsidentitäten und gruppierte private Belegentwürfe. Keine Migration von Studio, Rechten oder Lizenzen. Keine produktive Version.

## 0.9.0 · Delta R10 · HOLD
Windows-Stand abgeglichen und lokal gesichert. Aufnahme von Berufsarbeiten, Software und Serien, gemeinsame Herkunftsbelege, synthetische Teilprojektion und Laufquittung. Vorgängerintegrität im Fotoimport, Galerie-Pin, Rollback mit Assetfrist und Widerruf sowie Delta-Review ergänzt. Kein Versionssprung, keine reale Ausgabe.

Lokale Studio-Sperre für Neustart und CLI sowie privater Manifestvergleich ergänzt. Keine Nutzerrevision importiert.

## R10 Delta · 28.12.2026

Dokumentiert die ausgeschlossene Testkette, die Übernahme der 21 Entwicklungsdateien und den zunächst ausstehenden lokalen Inventarvergleich. Ergänzt die Anleitung zur privaten Aufnahme von Fotos, Designarbeiten, Software und Schriften.

Nach vollständiger Übertragung alle 657 Windows-Inventareinträge abgeglichen und das lokale Studio auf Basisrevision 0 freigegeben. Keine Testdaten übernommen. Veröffentlichung weiterhin HOLD.

## Living Portfolio · 28.12.2026

Ergänzt eine ausfüllbare Vorlage für Bewerbungsarbeiten, Fotografie, Software und Schriften. Die Redaktionsanleitung trennt nutzbare Studio-Funktionen, Aufnahme per Befehl und reine Vorbereitung. Keine Änderung an gespeicherten Inhalten, Bedienung, Version oder Veröffentlichung.

## KI-gestütztes Living Portfolio · 28.12.2026

Priorisiert den Weg von einer Arbeit zu Profil und Kontakt. Verankert den Agentenauftrag als regulären Redaktionsweg und beschreibt individuelle Projektgestaltung, Revisionsschutz und Abnahme. Studio-Erweiterungen sind bedarfsabhängig. Keine Änderung der laufenden Website, des Studios, der Inhalte oder der Freigaben.
