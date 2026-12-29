# SHAYE 0.9.1 · R03

ABNAHME.md, Einzelabnahme.csv, Entscheidungen.md und Vergleich.html führen durch das Review. Stand.json bindet den Quellstand und die Testläufe. SHA256SUMS.txt prüft die Paketdateien. QA enthält Protokolle, Messungen und die ergänzenden Testskripte. Die privaten Tests setzen den vollständigen lokalen Foundation-Checkout voraus.

## Ausführbare Fixture

In einer frischen Kopie von Fixture arbeiten. Die geprüfte Umgebung nutzt Node 26.15.1, npm 11.21.3 und Python 3.14.11. Das Lockfile und requirements.txt fixieren die Abhängigkeiten. Die fünf Mediendateien sind synthetisch. Die übrigen Projektkommandos in package.json benötigen den vollständigen Checkout.

    npm ci --no-audit --no-fund
    python3 -m venv .local/venv
    source .local/venv/bin/activate
    python -m pip install -r requirements.txt
    python -m playwright install chromium firefox webkit
    python -B variants/test_owner.py
    npm run release -- --synthetic
    python -B tests/release_graph.py <Ausgabepfad>
    python -B tests/owner_distribution.py
    python -B grants.py
    python -B tests/receipt10.py ../QA/Beleg
    python -B tests/synthetic10.py
    SHAYE_CONTENT_DIR=fixture/content npm run release

Der letzte Aufruf muss mit Exit 2 sperren. Der synthetische Export gibt den Pfad zum statischen Baum in der letzten Zeile aus. Den Pfad für den Graphentest verwenden. Für den Bildvergleich R auf einen neuen leeren Ordner und SHAYE_FIXTURE_SITE auf den Ausgabepfad setzen. Dann einmal python -B release_views.py ausführen. Für wiederholte Tests eine frische Kopie verwenden. Keine produktive Auslieferung.
