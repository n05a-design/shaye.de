# SHAYE V0.9.0 · Privates Review-Paket

Lies zuerst `PROJECT_STATE.md`, `docs/ABNAHME-0.9.0.md`, `review/findings-v0.9.0.csv` und `docs/MIGRATION-0.4.0.md`.

RC0 ist ausschließlich synthetisch. RC1 ist blockiert. Die Owner-Vorlage im ZIP enthält kein privates Nutzungsregister. Siehe docs/RELEASE-0.9.0.md und docs/ENTSCHEIDUNGEN.md. Für einen frischen Prüflauf zuerst npm ci und dann python -B scripts/ci08.py vor anderen Befehlen ausführen.

Öffne ENTSCHEIDUNG-0.5.0.html lokal neben screens/. Die Bilder funktionieren offline. Die Titellinks benötigen die private Vorschau auf Port 4328.

Astro 7.5.3 verlangt mindestens Node 22.23.4 und npm 9.6.5. Geprüft mit Node 26.15.1, npm 11.21.3 und Python 3.12.16. FFmpeg und ffprobe 9.1 im PATH für Medienprüfungen, libvpx für die Fixture-Erzeugung. Playwright 1.66.1 mit Chromium 161.0.8219.4, Firefox 162.0.1 und WebKit 27.2. npm ci benötigt Netzwerk oder vollständigen Cache samt plattformspezifischen Paketen. Ein frisches venv im entpackten Verzeichnis aktivieren.

## Synthetisches Fixture bauen (ohne private SHAYE-Daten)

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
npm ci --ignore-scripts --no-audit --no-fund
npm run build:fixture
npm run design
npm run graph
python -BO tests/evidence07.py review
python -BO tests/negative09.py review
python -BO tests/receipt08.py review
python -BO tests/routes08.py review
python -BO tests/distribution08.py
npm run qa:studio
node tests/probe_policy_r04.mjs .
SHAYE_CATALOG_FILE=fixture/catalog.json SHAYE_CONTENT_DIR=fixture/content node tests/test_schema.mjs
node tests/test_boundary.mjs
node tests/probe_public_policy.mjs .
PATH="$PWD/node_modules/.bin:$PATH" python tests/probe_client.py .
node tests/test_asset_guard.mjs
node tests/test_release_policy.mjs
python tests/test_refs.py
python tests/test_preview.py
python tests/test_import.py
python tests/test_review_privacy.py
```

Der Astro-Test unter synthetic ist ausschließlich lokal. Die Dateihashes stehen in review/distribution08.json. Die SHA-256-Laufbindung prüft die exportierten Rohdaten vor neuen Tests. Der ältere Kontrollgraph nutzt ausschließlich tests/synthetic07.json mit der synthetischen Freigabe tests/approval07.json. Graph-Protokoll in review/graph07.json. Die reale Veröffentlichung ist gesperrt. Die Messergebnisse in review/lab-before.json und review/lab-after.json sind lokale HTTP-Labordaten. Fokusprüfungen der 51 Seiten benötigen die private Website.

Studio mit npm run studio:fixture auf Port 4346 starten. Die separate Vorschau auf Port 4347 entsteht erst nach Klick auf Vorschau. Die synthetische Schrift dient nur den Buildtests. Die Studio-Testdaten verwenden Systemschrift. Weder die echte Datenbasis noch private Revisionen werden mitgeliefert. 14 R05-Proben mit JSON-Auswertung, 8 R04-Proben, 13 Kit-Tests und die Studio-Tests ergänzen die Regression. Node 26 wird für direkte TypeScript-Imports empfohlen.

Die Befehle verwenden eine POSIX-Shell. Sechs Basissuiten mit 77 Fixture-Fällen (13 Import, 13 Preview, 16 Referenzen, 12 Privacy, 14 Guard, 9 Policy), zusätzlich 18 Schemafälle, 18 R03-Proben und Grenztests. Privat kommen zwei Guard-Fälle, ein Preview-Fall und ein Schemafall hinzu. Die 51 privaten Routen, Browsermatrix und echten Medien lassen sich im Fixture nicht rekonstruieren. Dafür liegen Protokolle bei. SHA256SUMS.txt deckt alle Dateien außer sich selbst ab.

Alle Quellcodedateien wurden bytegleich exportiert und read-only gegen Datenschutzregeln geprüft.
Keine privaten Originale, proprietären Fontquelldateien, Sicherheitsrohberichte oder Zugangsdaten enthalten.
