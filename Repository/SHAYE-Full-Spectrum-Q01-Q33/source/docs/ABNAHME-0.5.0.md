# SHAYE 0.5.0 · Visual Excellence & Art Direction

**Privater Entwicklungsstand technisch geprüft. Gestaltung zur Entscheidung. Veröffentlichung HOLD.**

Basis ist der lokale SHA-256-Commit 110df8d auf development. Git-Bundle mit Wiederherstellung und fsck geprüft, private Daten zusätzlich im separaten QA-Archiv SHAYE-0.4.0-WP3hR6 gesichert. Der historische Bestand, geschützte Anwendungen und Lizenzen blieben unangetastet. Keine neue Bewertung alter ungültiger WordPress-Testdaten. Kein Push oder Deployment.

## Visuelle Entscheidung

Die Datei ENTSCHEIDUNG-0.5.0.html neben screens/ stellt die drei Einstiege, vier Projekte und fünf Detailansichten gegenüber. Format und Theme lassen sich wechseln. Der Menüvergleich bleibt bei 390 px. Screenshots öffnen in Originalgröße. Zur Interaktion die Titel mit laufender Vorschau auf Port 4328 öffnen.

- A zeigt Oase mit kurzem Profil und direktem Portfoliozugang. Das ist mein Vorschlag für Bewerbungen. Das erste Werk wird in der folgenden Auswahl übersprungen.
- B macht Rift zum Motiv. Die versetzte leichte Zeile „Schrift.“ setzt den Kontrast zum schweren Satz. Der Testzugang bleibt neben der Werkauswahl sichtbar.
- C erhält die historische Straßenaufnahme und die manuelle Bildfolge. Die abgedunkelte Bildfläche trägt die gelbe Marke und den zusätzlichen Work-Link.
- Auf Oase folgen State of the Unknown, SHAYE Design und Frontend Magazin. Das blaue Split-Layout lässt die Bildmarke ganz. Das Schwarzweißfoto von State füllt das Desktop-Cover. Bei SHAYE trennen eigene Flächen Wortmarke und Titel. Das Magazin schließt als gelbes Plakat. Die weiteren acht Arbeiten bleiben im Archiv unter /work/.
- Die Fotografie behält sechs Ansichtsmodi plus Dialog. Kompaktere Filter schaffen Raum für Bilder. Die Schriftprobe führt früh zum Tester. Die Journal-Einleitung nutzt einen eingerückten Serifensatz. Bei Software stehen Nutzen und Repository vor dem Screenshot. Die vorhandene Lab-Steuerung blieb erhalten.

Manuell verglichen wurden die R03-Bildtafeln, Desktop- und Mobilansichten der drei Studien, der vier Cases und ausgewählter Detailseiten sowie der HTML-Vergleich. Die erste A-Fassung wiederholte Oase, die SHAYE-Überschrift lag auf der Wortmarke. Beides wurde korrigiert. Diese Auswahl ist keine gestalterische Endabnahme. Die englischen Bereichstitel bleiben vorläufig. Rollen, Ergebnisse, fehlende Styleguide-Tafeln 8 bis 12, persönliche Daten und Rechte bleiben offen.

## Technische Evidenz

- 660 Dateien aus zwei bytegleichen privaten Builds, 51 HTML-Seiten, 273 Medien, 589 Bildderivate, zehn WOFF2 und sieben stumme Videos. astro check prüfte 26 Dateien ohne Fehler, Warnungen oder Hinweise. npm test prüfte Referenzen, Hashes, Fragmente und Sperren. Kein erneuter Archivimport. Die URL-Matrix enthält 263 Zeilen für 14 Hosts. Produktionsziele bleiben offen.
- Sechs Basissuiten privat mit 13 Import-, 14 Preview-, 16 Referenz-, 12 Privacy-, 16 Guard- und 9 Policy-Fällen, insgesamt 80. Dazu 19 Schemafälle. Im isolierten ZIP nach npm ci und build:fixture 21 synthetische Seiten, 77 Basistests und 18 Schemafälle. Drei private Zusatzfälle benötigen die echten Mediendaten. Die Schema-Suite lässt im Fixture einen privaten Test aus.
- R03 vor Korrektur mit sieben Policy- und zwei Navigationsabweichungen. Danach 9 + 9 Proben bestanden, zusätzlich test_boundary.mjs. Für TS 6 benötigt die Client-Probe --ignoreConfig und den Playwright-Browser. Der Modifier-Test protokolliert preventDefault vor der Unterdrückung der tatsächlichen Bildnavigation durch den Test. So konkurriert der Klick nicht mit dem nächsten Test.
- Der belegte Port 4327 lieferte auf dem alten Server keine funktionierende Video-Teilabfrage. Auf 4328 liefert der aktuelle Server GET Range 206. Alle 51 Routen bestanden Smoke und No-JS, zusätzlich fünf private Ausschlüsse. 234 bisherige Browserfälle und 65 Funktionsprüfungen bestanden. WebKit erreichte das Seek-Ziel ohne beobachtete 206 im einzelnen Browsertest. Der separate HTTP-Test prüft die Teilantwort.
- visual.json enthält 14 Ansichten × sechs Breiten (320, 390, 768, 1024, 1440, 1920) × zwei Themes × zwei Motion-Einstellungen × drei Engines. 1008 bestanden. Enthalten sind 72 Fokusfolgen inklusive Theme. WebKit auf macOS nutzt Option+Tab für alle Elemente. Der zusätzliche 768er Test zeigte nach der ersten Korrektur noch eine zu hoch stehende Themenwahl. Sie richtet sich nun an der letzten Zeile aus.
- studies.json umfasst 21 echte Seek-Vorgänge, 18 native Wechsel mit und ohne JavaScript sowie je zwölf axe- und 200%-Root-Schriftprüfungen der Home-Studien. Kein horizontaler Überlauf in diesen Fällen. Zusätzlich simuliert der Bestandstest 1440 bei 200 % über 720 CSS-Pixel und DPR 2. Keine native Browserzoom-, Screenreader-, Safari-, Windows-, Hosting- oder vollständige WCAG-Abnahme.
- 136 PNGs im Paket, davon 92 neue Zustands- und Variantenbilder. Full-Page-Captures scrollen durch die Seite, warten auf Bilddekodierung und Schriftladen und stellen die Scrollposition wieder her. DOM- und Ressourcentests ersetzen keine persönliche Bildkritik.
- npm audit meldete null bekannte Schwachstellen. Gitleaks meldete keine Treffer im Build und im Paket-Staging. Null freigegebene Dateien, Routen und Assets. npm run release endet mit 2. Eine positive Simulation ist nur für ein isoliertes Fallmodell möglich. Für Header, Footer, Suche, Karten, Familienpaarungen, CSS, JS und reale gerenderte Ausgaben existiert kein vollständiger öffentlicher Graph. Das bleibt eine Sperre.

## Performance

Vergleich der gespeicherten 0.4.0-Baseline mit demselben Chromium-Labortest bei 1440 × 900, Dark, pro Route neuem Kontext und kaltem Cache. Zeitwerte sind Einzelmessungen unter wechselnder Rechnerlast. Transfer und Zahl der Bilder können sich durch Lazy Loading verändern. Arbeitsbudgets für diese Vorschau sind 400 kB für Home und normale Projektseiten, 1 MB für bild-, video- und schriftreiche Routen, CLS unter 0,1. Das hält Text- und Coverseiten klein und lässt Platz für die erste Galerieansicht. Die Werte sind lokale Zielgrößen ohne Feldnachweis.

| Route | Bytes 0.4 | Bytes 0.5 | Differenz | LCP ms 0.5 | CLS 0.5 |
|---|---:|---:|---:|---:|---:|
| / | 328328 | 250183 | -78145 | 76 | 0.0055 |
| /work/ | 280165 | 340736 | +60571 | 44 | 0.0457 |
| /oase/ | 261484 | 268052 | +6568 | 52 | 0.0071 |
| /frontend-magazin/ | 276739 | 283307 | +6568 | 60 | 0.0071 |
| /state-of-the-x/ | 386453 | 393019 | +6566 | 52 | 0.0265 |
| /shaye-design/ | 197990 | 204558 | +6568 | 64 | 0.0055 |
| /architektur/ | 949318 | 955875 | +6557 | 72 | 0.0683 |
| /rift/ | 801635 | 602223 | -199412 | 64 | 0.0565 |
| /suche/ | 143167 | 149718 | +6551 | 40 | 0.0766 |
| /blog/farbenlehre/ | 304822 | 311372 | +6550 | 80 | 0 |
| /projects/glide-to-do/ | 204574 | 211259 | +6685 | 68 | 0.0005 |
| /digitale-skulptur/ | 544760 | 390880 | -153880 | 96 | 0.0079 |

Alle zwölf Messungen liegen im jeweiligen Budget. Die größte Zunahme betrifft /work/ mit 60.571 zusätzlichen Bytes, davon 54.012 zusätzliche Medienbytes. Die veränderte Komposition zeigt mehr Projektmedien im frühen Ladebereich. Home spart im Messfenster 78.145 Bytes. Aus den unterschiedlichen Lademengen bei Rift und Digitale Skulptur lässt sich keine dauerhafte Beschleunigung ableiten.

Alle 43 Befunde und verbleibenden Grenzen stehen in FINDINGS-0.5.0.csv, im ZIP unter review/findings-v0.5.0.csv. Aktuelle Testzahlen gehen älteren Abnahmeangaben vor. Toolversionen stehen in review/versions.json.
