# SHAYE V0.9.4 · Synthetische Prüfung

Das Paket enthält eine isolierte Fixture und die für diese Prüfung benötigten Quellen. Die vollständige Entwicklungsplattform, das Studio, private Inhalte und der reale Webroot sind getrennt. Die Datei package.json wurde auf die vorhandenen Befehle begrenzt. Alle Testfreigaben sind synthetisch und bleiben auf HOLD.

## macOS

In einer frischen Kopie arbeiten. Node mindestens 22.23.4, npm mindestens 9.6.5, Python 3.12.16 geprüft. Bei fehlendem Cache die Online-Installation verwenden.

```sh
cd Fixture
npm ci --ignore-scripts --no-audit --no-fund
python3 -m venv .local/venv
source .local/venv/bin/activate
python -m pip install -r requirements.txt
npm test
npm run release -- --synthetic
npm run test:atomic
npm run test:index
npm run test:gallery
```

npm test erzeugt die synthetische öffentliche Ausgabe. Der Pfad steht in der letzten Ausgabezeile. Diesen Pfad als einziges Argument an python -B tests/deploy_fixture.py übergeben. Für den älteren synthetischen Export den Pfad aus npm run release -- --synthetic an python -B tests/release_graph.py übergeben. Das öffentliche Kommando npm run release -- --public muss ohne Eigentümerbeleg sperren.

Unter Windows die venv über py -3.12 anlegen und .local\venv\Scripts\python.exe für die Installation verwenden. Die Testbefehle wählen die lokale Python-Umgebung selbst. Windows bleibt unbestätigt.

[Abnahme](ABNAHME.md) · [Status](V0.9.4-Status.csv) · [Freigabe](Freigabe.md) · [Hosting](Hosting.md)
