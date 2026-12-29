# SHAYE 0.9.2 · Review

ABNAHME.md und die zwei CSV-Dateien führen durch die Prüfung. Stand.json bindet den Quellstand, die Testläufe und die Skripte. Das Dateiinventar des realen Exports enthält nur aggregierte Zahlen. Der vollständige private Dateisatz und sein Manifest sind getrennt. Das Review enthält keine privaten Rohregister, Medien oder produktiven Schriften.

## Synthetische Prüfung

In einer frischen Kopie von Fixture arbeiten. Die fünf Mediendateien wurden künstlich erzeugt. Die übrigen Projektkommandos in package.json sowie die privaten Runner in QA setzen den vollständigen lokalen Entwicklungsstand voraus.

```sh
npm ci --ignore-scripts --no-audit --no-fund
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
```

Der letzte Befehl muss mit Exit 2 sperren. Die letzte Zeile des synthetischen Builds nennt den Ausgabepfad. Für den Bildvergleich R auf einen leeren Prüfordner und SHAYE_FIXTURE_SITE auf den Ausgabepfad setzen. Dann python -B release_views.py einmal ausführen. Bilder enthält ausschließlich synthetische Darstellungen. Die lokalen Prüfungen gegen die reale Website sind als bereinigte Befunde dokumentiert. Die privaten Runner benötigen die lokale Foundation und ihre Daten. QA/Exitcodes.txt erfasst auch frühere Fehlversuche und erwartete Sperren.
