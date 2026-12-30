# SHAYE · Abschlussbericht R10 · 27.12.2026

**V0.9.0 · development · HOLD.** Ausgangsstand 0121b8745807b18bdd3d73af7d3a8e67347d910c49ad455b8adc177f0b61fc11. Privater Windows-Checkout aus der Übergabe, kein Remote. Technische Commits 604e1e8, 4667e01 und a90395e. Den vollständigen Paket-Commit enthält REVIEW_README.md im separaten Review.

| Stufe | Ergebnis | Grenze |
|---|---|---|
| M0 · historischer RC0 | PASS im damaligen Umfang | Nur der Originalstand mit historischer Diagnose |
| M0 · Wiederholung Windows | BLOCKED | WebKit spielt das VP8-WebM nicht ab. Keine neue Gesamtquittung |
| M1 · Erweiterte Testprojektion | PASS im festen synthetischen Profil | Keine reale Freigabe und kein frei konfigurierbarer Export |
| M2 · Owner Center | Lokal geprüft, Entscheidungen offen | O01 bestätigt, O02–O07 siehe ENTSCHEIDUNGEN.md |
| M3 · RC1 | BLOCKED | Null Freigaben, keine gesonderte RC1-Autorisierung |
| M4 · Betrieb | PARTIAL | Loopback und Windows lokal, keine Provider- oder vollständige Geräteabnahme |
| M5 · Staging und Produktion | BLOCKED / HOLD | Kein Staging, kein Go, kein Produktivartefakt |

## M0 · Sicherung, Herkunft und Transport

Die 32 R10-Prüfsummen und 9.089 Dateien der PC-Übergabe wurden geprüft. Git fsck, sauberer Start und Wiederherstellung des separaten Bundles in einem zweiten SHA-256-Repository. 686 Studio- und Owner-bezogene Dateien aus einer separaten Sicherung zurückgelesen und gegen das Manifest geprüft. Beim späteren Vergleich unterschieden sich nur die beiden regenerierten Owner-Ausgaben. Keine Übernahme oder Migration privater Generationen.

Beide V0.9.0-ZIPs anhand der R10-Hashes verifiziert. 423 Manifestzeilen und 13 identische Distributionsdateien. Der exakt gebundene historische Replay mit Python 3.12.16 für Windows reproduzierte 81 von 81 Hashes mit OS-Byte 19, nativ 81 Abweichungen. Die historischen elf Ablehnungen und die originale Quittung bestanden im Replay. Kein Umschreiben und keine Freigabe aus der Rekonstruktion.

Neue Läufe verwenden gzip-v1, Header 1f8b08000000000002ff, mtime 0, OS 255, Raw Deflate Level 9, Standardstrategie, Fenster 15, Speicherstufe 8, CRC32 und ISIZE. Produzent und Prüfer verlangen das identische zlib-Laufzeitprofil. Im isolierten Vergleich stimmten Python 3.14.7, 3.15.1 und 3.16.0a3 mit zlib-ng für vier Testvektoren überein. Python 3.12.16 mit zlib 1.4 ergab für die Gesamtheit andere Bytes. Kein Anspruch auf identische Bytes zwischen Codecversionen. Frische Windows-Läufe mit Node 26.15.1, Python 3.12.16 und Playwright 1.66.1. Linux und macOS nicht erneut ausgeführt.

tests/distribution08.py erreichte 13 Dateien, 86 Kanten, 15 Browserfälle, 66 Haupttransfers und zwölf DPR-Fälle. tests/codec10.py bestätigte 81 komprimierte Antworten einschließlich Dekodierung. tests/negative09.py --transport-only lehnte elf Manipulationen ab. Die normale Prüfung und distribution08 scheitern absichtlich bei fehlender WebM-Wiedergabe. WebKit unter Windows konnte die Bytes per Fetch laden. Chromium und Firefox spielten das Video ab. Alte und neue Messwerte dürfen nicht zu einer Quittung zusammengefügt werden. tests/probe_evidence.py mit dem ursprünglichen 0.7-Review und tests/negative08.py mit der 0.9-Evidenz bestätigten 8 + 9 Negativfälle. Der erste Vergleich mit 0.9 statt 0.7 als Altbasis war ungeeignet, da 0.9 bereits selbst ablehnt.

## M1 · Auswahl und Graph

Die vier Titelablehnungen wurden zuerst mit der historischen Fixture reproduziert. Danach bestanden Home, Work, Fotografie und Suche bei vollständiger Testauswahl. SECTIONS, validierter Katalog und tatsächliche Schriftlogik sind gemeinsame Quellen. Die 13 Ablehnungen in tests/projection09.py bleiben erhalten.

tests/synthetic10.py führt zwei isolierte Astro-Builds gegen tests/projection10.json aus. 390 synthetische Positionen, 20 Routen, 29 Dateien und 345 eindeutige Verweise je Quellroute aufsummiert. Die Soll-Hashes wurden aus einem separaten Referenzbuild festgeschrieben. Der Prüflauf erneuert sie nie. Eigene Routenliste, Quell- und Bytevergleich, Navigation, Header, Footer, Metadaten, Suche, Karten, Bild- und Fontverwendungen, Vite-Chunks, robots und Sitemap. Standalone-Test für alle zwölf Übersichten und acht Details einschließlich Profil, Software, Lab, Journal, Fotografie, Case und zwei Familien. Testrechtstexte, Home A und gesperrte Downloadliste. Keine Ausgabe echter Archivpakete. Keine Systemroute oder interne Studienleiste.

180 Browserfälle mit Chromium, Firefox und WebKit, je 20 Routen bei 360/DPR 2, 1440/DPR 1 und 768/DPR 1 ohne JavaScript. Alle Dateien separat per HTTP bytegeprüft. Pflichtanfragen für Dokumente, Stylesheets, aktive Skripte und angeforderte Bilder und Fonts abgeschlossen. 476 negative Eingabe-, Nachweis-, Nutzungs- und Ausgabemutationen. WebKit-interne Bild-Blobs nur auf der Testseite mit Video erfasst. Kein Nachweis der Videowiedergabe aus dieser Matrix. Das feste Testprofil prüft den vollständigen Fixture-Bestand. Es deckt weder jede reale Inhaltsvariante noch eine beliebige Teilprojektion ab. Die Prüfliste ist keine unabhängige rechtliche Autorität. project() selektiert, die synthetische Bindung erfolgt zusätzlich vor dem Build. Ein produktiver Import oder eine echte Autoritätsprüfung ist nicht eingerichtet.

## M2 und M3 · Konkrete Entscheidungen

Private Anleitung in RELEASE-0.9.0.md. 11 Gruppierungstests bestanden. Historische Fixture 106 Einträge in 26 Gruppen. Historisches privates Register 3.432 Einträge in 349 Gruppen. Alle 3.432 Zeilen im neuen Register feldgenau verglichen. 4.479 Einträge in 502 Gruppen, davon 2.522 Kandidaten, 1.643 Beobachtungen und 314 Herkunftszuordnungen. Kandidatenstatus OPEN 1.580, unknown 933, restricted 7 und HOLD 2. Null Freigaben. Die Ergänzungen sind einzeln prüfbare Kandidaten. Interne Studien und archivierte Routen bleiben ausgeschlossen. Gruppen geben keinen Nutzungsumfang vor.

O02 Home persönlich wählen. O03 drei bis fünf Hauptarbeiten gewichten, Rift ggf. gesondert als Foundry-Beitrag. O04 zwölf Rollen, Journaltafeln 8–12, Transkriptionen, Profil, Kontakt und Rechtstexte klären. O05 Host und Zielwurzeln belegen. O06 Belege je tatsächlicher Verwendung einschließlich Abgebildeter, Dritter, Software, Fonts und separater Downloads klären. O07 Berechtigungen getrennt entscheiden. Erst fachlich bestätigte Nachweise mit Inhalt, Bezug, Gültigkeit und Widerruf prüfen, dann gesondert über einen realen vollständigen RC1 entscheiden. Vor diesem Schritt eine eigene reale Autoritätsquelle anbinden, sämtliche Eingaben, Derivate und Ausgaben gegen den bestätigten Umfang prüfen und die reale Browser-, Barrierefreiheits-, Leistungs- und SEO-Abnahme durchführen.

## M4 und M5 · Betrieb und Rücknahme

npm run check ohne Diagnose, npm run build 51 private Seiten, npm test einschließlich 13 Design- und neun Governance-Proben sowie sieben stummer Videos bestanden. npm run graph mit 18 Mutationen bestanden. tests/nojs.py 51 Seiten und fünf Ausschlüsse, tests/focus07.py 30 Fälle inklusive 200 % Zoom. Windows benötigt für den getesteten 640-Pixel-Innenraum bei doppeltem Zoom 1296 Pixel Außenbreite. tests/browser.py bestätigte den Chromium-Rundgang über 51 Seiten sowie Chromium- und Firefox-Seeking. Abbruch beim WebKit-Aufruf von digitale-skulptur. Kein vollständiger privater Browserlauf. Owner-Basistest in drei Engines bestanden. Chrome 159 unter Windows prüfte Rollen, Vorschau, Seitenwechsel, Ausnahme, echten Download, Wiedereinlesen, schmale Breite und vier blockierte Importe. Separate Sichtprüfung bei 390 Pixeln. Keine native Safari-, iOS-, Android-, VoiceOver- oder NVDA-Abnahme. Keine neue Rift-Kausalaussage, keine größere bestätigte Architekturquelle, keine Hochskalierung.

tests/routes08.py prüfte 263 URL-Zeilen, null Aktivierungen. tests/rollout09.py mit acht Fehlerfällen, 100 parallelen Einzelantworten, Wartung 503, Rückkehr zu A und unverändertem Nachbarn bestanden. Windows sperrt den Zugriff auf die Zeigerdatei innerhalb des Testprozesses. Keine Aussage über atomare Sitzungen oder mehrere Serverprozesse. Ein alter Client erhält unter B für previous.js und previous-chunk.js 404. Vor Hostingabnahme versionierte Assets für die wirksame Cachefrist vorhalten und alte Seiten gegen den neuen Stand sowie den Rückweg testen.

1. Vor Änderungen privates Git-Bundle und Studio-Generationen getrennt sichern. In neues Ziel zurücklesen, HEAD, fsck und Dateihashes vergleichen. Originale, Belege und Entwürfe außerhalb von Webroots und Review halten.
2. Redaktion über Studio-Entwurf, Vergleich und explizite Übernahme. Geänderte Quelle, Ableitung oder Beleg entwertet betroffene Zuordnungen. Bei Widerruf abhängige Verwendungen sperren, auch Teaser, Suche und Caches prüfen. Nur auf einen weiterhin zulässigen Stand zurückgehen.
3. Private Codeverwaltung und CI erst nach getrennter Zustimmung und SHA-256-Kompatibilitätsprüfung. Provider, TLS, DocumentRoots, Authentifizierung, Range, MIME, Header, Caches, Nachbarpfade und die URL-Liste am autorisierten Ziel bestätigen. Keine Zugangsdaten im Projekt.
4. Erst nach Stagingfreigabe isoliert testen. Vor Produktion exakten Artefakthash, Umfang, Host, Zielroot, Weiterleitungen und wiederherstellbaren Rückweg schriftlich bestätigen. Bei Störung autorisierte Wartung oder Rücknahme, anschließend HTTP-, Rechte- und Nachbarprüfung. Vorfall und betroffene Hashes protokollieren. Felddaten erst nach Freigabe des Messkonzepts.

## Governance und Nachvollziehbarkeit

Preflight 1–3 vorhandene Komponenten und Muster, M0–M5 und 75 Zeilen in FINDINGS-0.9.0.csv. 4–6 O01, Schutzgrenzen, Freeze, sauberer SHA-256-Start. 7–9 Domain, Renderer und private Werkzeugvorlage getrennt, führende Verträge und Sicherung vor Änderungen. 10 technische Nachweise und persönliche Abnahme getrennt.

Abschluss 1–3 siehe M0–M3 und ARCHITECTURE. 4 bestehende native Owner-Vorlage, keine neue Galeriekomponente. 5–7 Prüfläufe, Negativfälle und Restore oben. 8–9 Versionen und Komponentenregister unverändert, nur lokales Entwurfsformat. 10–12 README, FELDER, vier Skillpaare, deutsche Anleitung, keine neue Sprachfreigabe. 13–15 Review mit SHA-256, unveränderte Lizenzen und Schutzgrenzen. 16–20 ROADMAP, ENTSCHEIDUNGEN, CHANGELOG, ABNAHME und PROJECT_STATE. 21–22 lokale Commits und scripts/review10.py für die bereinigte Prüfausgabe. Kein Remote, keine Produktionskennzeichnung.

Die 75 Statuswerte aus V0.9.0 bleiben historisch erhalten (56 PASS, 14 PARTIAL, 4 DEFERRED, 1 BLOCKED). Die drei R10-Spalten trennen externe Sicht, Grenze und eigene Nachweise. Keine pauschale Neubewertung. Glide entwicklung 7bf1f17, 17 Pin-Blobs übereinstimmend, neun reine Stand- oder Versionsdeltas. GT17 bleibt aktiv.

---

## Historische Fortsetzung vor R10

### Vorbereitung 1.0.0 · HOLD

1. Finalen Stand anhand Git, externer Prüfsummen und Quittung bestätigen. Feature Freeze und Bestandsschutz beibehalten.
2. O02–O06 klären. Nachweise je Verwendung mit Inhaltshash, Verantwortung und Gültigkeit prüfen. Kein pauschales Opt-in aus O01.
3. J72 erst mit bestätigten Eingaben an die realen Astro-Views anbinden. Für jede erlaubte Route auch Teaser, globale Suche, Navigation, Metadaten, Downloads, Fonts und Laufzeitrequests prüfen. Zwei identische Builds und Negativproben für alle Ausschlüsse verlangen.
4. J73 mit besserer Architekturquelle und wiederholten Rift-Traces prüfen. Native Geräte und assistive Technik tatsächlich testen. Offene Altpositionen der Matrix einzeln nachqualifizieren.
5. O07 getrennt je Umgebung klären. Private SHA-256-Kompatibilität belegen. Hostregister, Authentifizierung, TLS, Header, Range, Cache, negative Pfade und Rücknahme vor Staging qualifizieren. Keine automatische Veröffentlichung. Feldmessung erst nach gesondert freigegebenem Start.
