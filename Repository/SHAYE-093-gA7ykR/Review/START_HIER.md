# Review · SHAYE V0.9.3

Nur synthetische Medien. Die private reale Website und die internen Unterlagen bleiben separat. Die Freigabe für eine Veröffentlichung steht aus. In einer frischen Kopie von Fixture arbeiten.

```sh
cd Fixture
npm ci --ignore-scripts --no-audit --no-fund
python3 -m venv .local/venv
source .local/venv/bin/activate
python -m pip install -r requirements.txt
python -B tests/test_public_release.py
npm run release -- --synthetic
python -B tests/release_graph.py <Pfad aus der letzten Ausgabezeile>
python -B variants/test_owner.py
npm run release -- --public
```

Der letzte Aufruf muss mit Exit 2 sperren. Die Testfreigabe gilt nur für die synthetische Ausgabe und die Test-Origin portfolio.invalid. Die private Website benötigt die getrennte lokale Basis. Das Review enthält keine Eigentümerfreigabe.

[Abnahme](ABNAHME.md) · [Vertrag](RELEASE-0.9.3.md) · [Vergleich](Exportparitaet.md) · [Status](V0.9.3-Status.csv)
