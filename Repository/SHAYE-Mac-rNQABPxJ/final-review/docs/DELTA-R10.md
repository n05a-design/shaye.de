# Delta R10 · macOS · 27.12.2026 · HOLD

Die private Foundation auf development führt. Stand und Pfad in PROJECT_STATE.md.
Die 75 Zeilen in FINDINGS-0.9.0.csv bleiben historisch unverändert.
Der öffentliche GitHub-Baum n05a-design/shaye.de unter foundation/ bei
ab607ebc63823cb4832db3308387f93907e489eecb3b9810f4d03355ebddec00
entspricht den 231 Git-Blobs von e7a004c. Keine Verbindung der Historien.

## Übergabe und Wiederanlauf

- SHA-256, Git 2.98.0, 75 Commits bis c44eeaf3. fsck --full --strict, Bundle und isolierter Bare-Restore mit gleichem HEAD. Kein privates Remote. Windows pausiert laut Eigentümer. Der OneDrive-Kopie fehlte der Index. Aus HEAD neu gelesen, ohne Checkout. Vorherige Staging-Grenzen unbekannt. 15 geänderte und sechs neue Quellen lokal übernommen. src/render.ts nur CRLF, sonst LF. Keine ursprünglichen Symlinks. Ausführungsbits aus der Übertragung sind kein Vertrauensnachweis.
- Zwei fehlende Entwürfe unter docs/r06/remote aus identischen HEAD- und GitHub-Blobs. Vier fehlende Testmedien aus dem manifestgeprüften R10-Archiv. 357 fehlende private Derivate ausschließlich nach Kataloghash aus der übertragenen privaten Ausgabe ergänzt. Alle 606 Dateien geprüft. Kein Übertrag in die öffentliche Projektion. Die in .local/windows-dist und .local/windows-astro bewahrten Altprodukte sind keine Build-Eingaben.
- Getrennte lokale Sicherung außerhalb der Cloud. 2.167 Dateien im priorisierten Bestand rückgelesen, dazu Sicherung der privaten living-Ausgaben und Astro-Metadaten. 179 Dateien aus Studio, Herkunft und Registern separat extrahiert und byteverglichen. Die aktive private Kette zeigt nur Basis 0. Keine benannten privaten Generationen gefunden. Nummerierte Testketten nicht übernehmen. Ohne aktuelles Windows-Privatmanifest ist die Vollständigkeit dort nicht belegbar. Nach anfänglichen Zeitüberschreitungen wurden die verbliebenen 18.720 Dateien des zusätzlichen Sicherungslaufs einschließlich sieben Wiederholungen rückgelesen. Beim anschließenden lokalen Inventarlauf 23.347 reguläre Dateien lesbar, null Platzhalter, keine Groß-/Kleinschreibungskollisionen oder erkannten Konfliktkopien. Vier Links durch die Mac-Einrichtung und zwei isolierte Negativtests. Keine Aussage über serverseitige Synchronisation.
- Node 26.15.1, npm 11.21.3, Astro 7.5.3, Python 3.14.11, Playwright 1.66.1, FFmpeg 9.1. Windows-Module separat in .local/windows-node_modules, Windows-venv nicht ausgeführt. Lokale Links node_modules und .local/mac-venv auf werkzeugspezifische Verzeichnisse außerhalb von OneDrive. Diese Links nicht zwischen Geräten übertragen.
- Nur in einer freien Arbeitsumgebung mit vorhandenen Lockfiles und ohne Modulpfad oder Mac-Link die Einrichtung mit `PYTHON=python3.14 sh scripts/mac-runtime.sh "$HOME/SHAYE-runtime"` starten. Einmalig neues lokales Ziel verwenden. Neuaufbau in leerem Testziel einschließlich pip check, Astro und Playwright sowie Abbruch bei belegtem Ziel geprüft. Bei der Übernahme wurden vorhandene passende Playwright-Engines genutzt.
- `npm run build`, dann `SHAYE_PREVIEW_PORT=4328 npm run preview`. Website / und /system/ auf Loopback. `npm run studio -- --readonly` auf 4336, Vorschau erst auf Anforderung auf 4337. Zum bewussten Bearbeiten ohne --readonly starten. Vorher laufende Instanz beenden. Das Owner Center liegt nach `node scripts/python.mjs scripts/owner09.py` in .local/living/. Keine öffentliche Auslieferung.

## Aufgabenabgleich

| ID und Altbezug | Befund und verbleibende Grenze |
|---|---|
| D10-01 · R09/J69 | Original-R10 mit 199 Manifestzeilen, acht Ablehnungen und PARTIAL wegen zehn fehlender Fontabschlüsse. Delta-Export prüft nun Quittung, Runner, Lauf-ID, 476 Negativ-IDs, 29 HTTP-Hashes und Matrix. Weitere acht Quittungsmutationen abgelehnt. Keine externe Signatur. |
| D10-02 · J69/I68 | 180 Fälle mit Chromium, Firefox, WebKit einschließlich Firefox ohne JS. Keine offenen angeforderten Ressourcen. Optional nicht angeforderte Fonts bleiben außerhalb des Pflichtumfangs. Wiedergabe und Seek getrennt geprüft. Windows-WebKit und natives Safari offen. |
| D10-03 · R09/D32/E36/I63/J72 | Zweifach gerenderte Teilmenge mit 15 und Erweiterung mit 20 Routen einschließlich synthetischem Textdownload. 19 Ablehnungen. Abhängigkeiten begrenzen erlaubte Teilmengen. Kein echter Autoritätsimport, keine Freigabe beliebiger Downloads oder realer RC1. |
| D10-04 · I64/J71/J74 | Lokales A→B→A, 100 parallele Antworten, acht Störungen. Alte Skripte und Bild nach Wechsel erreichbar. Revalidierung, HTML ohne Speicherung, simulierte 3600 Sekunden, Ablauf und Vorrang des Widerrufs. Keine Hostkonfiguration. Produktiv unveränderliche Asset-URLs je Version und dokumentierte Frist verlangen. |
| D10-05 · I68/J74 | Git-Strategie und Restore siehe oben. 81 gzip-v1-Antworten mit zlib 1.2.12 dekodiert und verglichen. Historische receipt08 im V0.9.0-Archiv unter Python 3.12.16 bestanden, unter 3.14.11 abweichende Transportbytes. Die übertragene alte Quittung passt nicht zum neuen Arbeitsbaum. Keine neue Gesamtquittung aus Altdaten. |
| D10-06 · J69 | Baseline-Dokumente im Delta, weitere Abhängigkeiten in REVIEW_README.md. |
| P10-01 · R18/J75 | 4.479 private Zeilen, 502 Gruppen, 2.522 Kandidaten. 265 historische Medien und 29 Seiten zugeordnet. 885 Belegverweise, davon 747 im historischen Einsatz, 60 Webfont- und 78 andere Verwendungen. 63 Ausnahmegruppen. Null Freigaben. |
| P10-02 · R12/D33/E43/G50 | A/B/C, stabile IDs und optionale Gewichtung erhalten. Snapshot pro späterer Freigabe. |
| P10-03 · R13/J75 | Bewerbungsbereich und getrennte Sichtbarkeit synthetisch geprüft. Keine echten Ebner-Daten oder Belege vorliegend. |
| P10-04 · J75 | Reife, passende Screenshots, Version und Marketing typisiert. Keine fingierten Produkteinträge. |
| P10-05 · R16/J73 | 300 synthetische Fotos, Wiederholung, Dublette, Auswahl, zweiter Stapel, EXIF, Größen, Defekt und geänderte Vorgängerbasis. tests/intake_studio10.py prüft Auswahl, Ausschluss, JSON-Download, Speichern, Neustart und Vorschau samt Alttext. Anleitung in STUDIO_ARCHITECTURE.md. Reale Serien, Farbprofilaufbereitung und persönliche Auswahl offen. |

## QA, Preflight und Abschluss

Preflight 1–3 bestehende Renderer, Importer und Editor geprüft, IDs oben. 4–6 Eigentümernachtrag, HOLD und Windows-Pause. 7–9 vorhandene Rollen und APIs, getrennte Kandidaten und Sicherung, Overlay v1 unverändert. 10 technische Nachweise getrennt von persönlicher und öffentlicher Freigabe.

Abschluss 1–3 Aufgaben und Schnittstellen oben und in ARCHITECTURE. 4 P1–P6, vorhandene Cards und Galerie, keine neue Designrolle. Sichtprobe Work bei 390 px im hellen Theme. 5–7 npm run check, build, npm test, graph, probes, test:studio, R05, Recovery, Import und Wiederherstellung. Zwei identische Builds mit 661 Dateien und 51 Seiten. Browser 234/234, Funktionen 65/65, visuelle Automatik 1008/1008, Galerie neun Messungen ohne Versatz. Website-Fokus 54, Fokusgrenzen 30, R06 je 36 auf Fixture und privater Testkopie. Studio-Browser 39 Datensätze, Owner-Gruppen unter Chrome einschließlich vier Importablehnungen. Synthetische Distribution 13 Dateien und 86 Kanten. 263 URL-Zeilen, null Aktivierungen. Safari-WebDriver verweigerte die Sitzung wegen deaktivierter Automation. Keine Änderung an Safari, keine native Geräte- oder Screenreader-Abnahme.

8–12 Website 0.9.0 und Overlay v1, keine neue Galeriekomponente, Feldabdeckung, deutsche Anleitung und vier gespiegelte Skills aktualisiert. Keine neue Sprachfreigabe. 13–15 Archiv-Positivliste, unveränderte Lizenzen und private Rechtebelege außerhalb des Reviews. 16–20 Roadmap, Entscheidungen, Changelog und Übergabe aktualisiert. 21–22 lokale Commits, Sicherung und Paket getrennt. Git-Commit im Paket. Release blockiert mit Exit 2.

## Fortsetzung

1. Windows-Privatmanifest und serverseitigen Synchronisationsstand abgleichen, bevor ein anderer Rechner schreibt. Keine Nutzerrevision aus Testverzeichnissen rekonstruieren.
2. Aufnahme mit echten, bereitgestellten Daten über isolierte Generation, Vergleich und explizites Speichern. Ausnahmen im Owner Center klären. Schrift- und Downloadumfang getrennt bestätigen.
3. Reale Autorität und genehmigten Snapshot erst nach gesonderter Entscheidung anbinden. Rechte, Widerruf, HTML und HTTP erneut mit den genehmigten Bytes prüfen. Windows-WebKit, Safari und Assistenztechnik separat abnehmen.
4. Private GitHub-Anlage, RC1, Staging und Produktion bleiben getrennte Entscheidungen. Host-, TLS-, Cache-, Nachbarpfad- und Rücknahmetests vor einem GO. Keine Freigabe durch den lokalen Build.
