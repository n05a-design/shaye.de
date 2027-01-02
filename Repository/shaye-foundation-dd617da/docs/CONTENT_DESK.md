# SHAYE Content Desk V2.5.2 · Native Product Acceptance

**Status:** `PASS` auf macOS (`Darwin 27.3.0 arm64`, `17/17` Host-Prüfungen) · Gesamte Praxisabnahme **`PARTIAL`** (`1/6` abgeschlossen; Windows, reales Projekt, persönliche UX & Hosting offen) · **Veröffentlichung:** `HOLD`

## 1. Rolle & Architekturabgrenzung

Das **SHAYE Content Desk V2.5.2** (*Capture. Curate. Compose. Deliver. Recover.*) ist ein eigenständiger, statischer Offline-Eingabehelfer zur strukturierten Vorbereitung neuer Inhalte, Metadaten und Medienpakete.

- **Keine Laufzeitkopplung:** Die statische Website (`shaye.de`) bleibt vollständig unabhängig vom Content Desk. Es entsteht keine neue CMS-, Backend- oder Runtime-Architektur.
- **Keine automatische Freigabe:** Das Content Desk schreibt **niemals** in `content/publication.json`, vergibt keine Rechte und löst kein Deployment aus.
- **Rollentrennung:** Vorbereitete `/2`-Exporte werden ausschließlich lokal über `foundation_bridge.py` → `scripts/intake.py` / `validateCatalog()` / `scripts/asset-guard.mjs` gegen die bestehende Website-Pipeline geprüft.
- **Bestandsschutz gegenüber V2.5.1:** Im Anwendungsquellcode wurden ausschließlich Versionskennungen (`src/definitions.js`, `src/shell.html`) fortgeschrieben. Kernverträge (`foundation_bridge.py`, `creative_reference.py`, `verify_intake.py`, `intake_contract.json`, `generate_contract.js`, `src/lifecycle.js`, `src/editorial.js`, `src/creative.js`) sind byteidentisch zu `V2.5.1`.

## 2. Verifizierter Paket- und Ablagestand

| Merkmal | Wert (verifiziert am 31.12.2026) |
|---|---|
| **Produktstand** | `SHAYE Content Desk V2.5.2` (Weiterentwicklung auf Basis `V2.5.1`) |
| **Gesamtpaket** | `SHAYE-Content-Desk-V2.5.2.zip` (`5,73 MB`, `159` Archivdateien, `158` Nutzdateien in `SHA256SUMS.txt`) |
| **Archiv-SHA-256** | `81cee8c96a3e8c1fc7524b47af3d6f667508d2092814fbd7b10e30ea58c9f496` |
| **Ablage (`shaye.de`)** | `Repository/SHAYE-Content-Desk-V2.5.2/` + `Repository/SHAYE-Content-Desk-V2.5.2.zip` (+ `.sha256`) |
| **Tagesablage** | `Mac-Stände-Dev/2026-12-31/SHAYE-Content-Desk-V2.5.2.zip` (+ `.sha256`) |
| **Statische Anwendung** | `SHAYE-Content-Desk-V2.5.2.html` (byteidentisch mit `FTP-Upload/index.html`) |

### Wesentliche Bestandteile des Pakets

- `SHAYE-Content-Desk-V2.5.2.html` & `FTP-Upload/index.html` (eigenständige Offline-Anwendung)
- `qualify_host.py` (erweiterte lokale Host-Qualifikation inkl. Persistenz- & Reload-Löschprüfung)
- `verify_host.py` (**neu in V2.5.2:** unabhängiger Empfängerverifier für 10-teilige Host-Nachweisordner ohne Browser-/Netzwerkbedarf; unterscheidet Integrität von Geräteauthentizität)
- `foundation_bridge.py`, `creative_reference.py`, `verify_intake.py`, `intake_contract.json`
- `src/`, `tests/`, `evidence/`, `reference/` (`V1.1` bis `V2.5.1`)
- `README.md`, `ROADMAP.md`, `ABNAHMEBERICHT.md`, `NATIVE-ACCEPTANCE.md`, `REAL-ENVIRONMENT.md`, `PRAXISABNAHME.md`, `FOUNDATION-INTEGRATION.md`, `FTP-ALFAHOSTING.md`, `SHA256SUMS.txt`

## 3. Qualitäts- und Abnahmestatus (`V2.5.2`)

| Bereich | Ergebnis | Details & Grenzen |
|---|---|---|
| **Synthetische Regression** | **`168/168 PASS`** | `160/160` Bestandsregression + `8/8` neue V2.5.2-Nachweisprüfgruppen (`verify_host.py`); CSP-konformer WebM-Videotest korrigiert (`11/11` Creative-Tests `PASS`); Recovery-Rundlauf `V2.5.2 ↔ V2.5.1` `PASS`. |
| **Native Host-Qualifikation** | **`PASS` (macOS)** | `qualify_host.py` + `verify_host.py --expected-os Darwin` am 31.12.2026 auf realem macOS (`Darwin 27.3.0 arm64`, Playwright `1.66.1`): **`17/17 PASS`** (`0 BLOCKED`, `0 FAIL`) über Chromium, Firefox und WebKit (`file://` & `http://`, IndexedDB-Persistenz, Reload-Löschprüfung, Browser-Neustart); `SHA256SUMS.txt` & `HOST-QUALIFICATION.json` (`shaye-host-qualification/2`) im privaten Nachweisordner `~/SHAYE-Host-252-20261231-164859/` verifiziert (`HOLD`). Früherer Sandbox-Lauf war `PARTIAL` (`1 PASS`, `16 BLOCKED`). |
| **Lokale Foundation Bridge** | **`PASS` (Preflight)** | `foundation_bridge.py inventory` gegen lokalen `development`-HEAD (`shaye-foundation`), `.local/catalog.json` und `~/SHAYE-Perf-RC1/site-private/` mit Exit `0` verifiziert (`shaye-route-inventory` v1, `44` Routen, sauberer Worktree-Guard); vollständiger `/2`-Import-Plan steht für das erste reale Kreativprojekt an. |
| **Praxisabnahme** | **`1/6` abgeschlossen** | **Abgeschlossen:** macOS-Host-Qualifikation (`17/17 PASS`) + Bridge-Inventory-Preflight. **Offen (`5/6`):** Windows-Host-Qualifikation, reales Kreativprojekt (`/2`-Paket), produktive Foundation-Übernahme, persönliche Design-/UX-Abnahme sowie private Hosting-Qualifikation. |
| **Roadmap-Einordnung** | `V2.5.2` eingefroren | `V3.0` (*Connected Editorial Workspace*) bleibt bewusst zurückgestellt bis reale Nutzungsanforderungen vorliegen. |

## 4. Lokale Foundation-Bridge-Kette

1. **Routeninventar erzeugen** (aus entpacktem Content-Desk-Ordner):
   ```sh
   python3 foundation_bridge.py inventory \
     --foundation "/Users/shaye/Developer/shaye-foundation" \
     --catalog "/Users/shaye/Developer/shaye-foundation/.local/catalog.json" \
     --site "/PFAD/ZUR/PRIVATEN/STATISCHEN/VORSCHAU" \
     > "/PFAD/ZUM/PRIVATEN/WORKSPACE/SHAYE-Routeninventar.json"
   ```
2. **Im Content Desk bearbeiten & als `/2`-Paket exportieren:** Inventar importieren, Inhalte strukturieren, Exportpaket + separaten `MANIFEST_HASH` sichern.
3. **Prüfplan erzeugen (`plan`) & ggf. Foto-Intake (`prepare-photo`):**
   ```sh
   python3 foundation_bridge.py plan \
     --foundation "/Users/shaye/Developer/shaye-foundation" \
     --catalog "/Users/shaye/Developer/shaye-foundation/.local/catalog.json" \
     --site "/PFAD/ZUR/PRIVATEN/STATISCHEN/VORSCHAU" \
     --package "/PFAD/ZUM/agent-intake.zip" \
     --manifest-sha256 MANIFEST_HASH_AUS_DEM_CONTENT_DESK \
     --out "/PFAD/ZUM/PRIVATEN/plan-01"
   ```
   Optional für neue Fotoserien: `foundation_bridge.py prepare-photo` mit separater privater Rechtebasis-JSON.
4. **In `shaye-foundation` validieren:** `node tests/test_schema.mjs`, `node tests/test_asset_guard.mjs`, `npm run check`, `npm run build`, `npm test`, `npm run qa:quick` (siehe [Content Completion](CONTENT_COMPLETION.md)).

## 5. Ausstehende Host-Qualifikation auf Zielsystemen

**macOS:**
```sh
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m playwright install chromium firefox webkit
OUT="$HOME/SHAYE-Host-252-$(date +%Y%m%d-%H%M%S)"
python qualify_host.py --output "$OUT"
python verify_host.py "$OUT" --expected-os Darwin
```

**Windows (PowerShell):**
```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m playwright install chromium firefox webkit
$out = Join-Path $HOME ("SHAYE-Host-252-" + (Get-Date -Format yyyyMMdd-HHmmss))
.\.venv\Scripts\python.exe qualify_host.py --output $out
.\.venv\Scripts\python.exe verify_host.py $out --expected-os Windows
```
