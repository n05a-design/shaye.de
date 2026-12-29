# SHAYE · Delta R10 · HOLD
Lokaler SHA-256-Commit a583b81870c499341481dda362af739640e28954ca25d8184bbccb64906568fe. Einstieg in docs/DELTA-R10.md.
Nur synthetische Fixtures. In einem leeren Verzeichnis entpacken, SHA256SUMS.txt prüfen.
Python 3.14 mit requirements.txt, Playwright Chromium, WebKit und Firefox,
Node 26 und npm ci --ignore-scripts vorbereiten. .local als leeres Verzeichnis anlegen.
python -BO scripts/evidence10.py . --selftest prüft die gespeicherte Matrix.
python -BO tests/receipt10.py review prüft Laufbindung, Eingaben und Manipulationen.
python -BO tests/synthetic10.py startet eine neue Matrix. python -BO tests/living.py
prüft Teilmengen. python -BO tests/intake10.py prüft die synthetische Fotoaufnahme.
python -BO tests/intake_studio10.py prüft die Bildauswahl bis zur Vorschau nach Neustart.
Die historische receipt08.json und review/findings-v0.9.0.csv gehören zum
V0.9.0-Basisreview. Hier steht die historische Matrix in docs/FINDINGS-0.9.0.csv.
Private Tests, Originale, lokale Register, ältere Screenshots und frühere
Review-Archive sind externe Voraussetzungen für historische oder private Läufe.
Die gespeicherte Quittung ist keine Signatur und keine Freigabe.
