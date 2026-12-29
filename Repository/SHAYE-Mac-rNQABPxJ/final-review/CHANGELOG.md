# Änderungsprotokoll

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
