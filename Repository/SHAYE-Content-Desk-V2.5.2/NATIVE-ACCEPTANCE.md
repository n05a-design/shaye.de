# V2.5.2 — Native Product Acceptance (Vorbereitung / PARTIAL / HOLD)

## Zweck und Geltung
V2.5.2 schließt Nachweislücken der lokalen Host-Qualifikation. Der fachliche Anwendungsquellstand von V2.5.1 bleibt bis auf die Versionskennung unverändert. Keine automatische Produktabnahme, keine neue Speicherung/Synchronisierung, keine Veröffentlichung. Ein gültiger SHA-256-Nachweis schützt vor unbeabsichtigter Verwechslung und ermöglicht Konsistenzprüfung; er beweist weder Urheberschaft noch Ausführung auf einem bestimmten physischen Gerät. Die OS-Angabe ist eine Selbstauskunft des Runners.

## 1. Auf dem Zielgerät ausführen
Entpacktes Paket vollständig und privat ablegen; vor dem Wechsel tatsächliche V2.5.1-Recovery-Datei, Originalmedien und Vorgänger-HTML separat sichern. Testinstallation in einem eigenen Ordner, nicht in der Webroot. Python 3 (empfohlen 3.11–3.13) und Playwright; keine Unternehmensrichtlinien umgehen. Die Testpakete gemäß requirements-test.txt installieren. Keine echten Projektdaten in die synthetischen Testprofile geben.

macOS, im entpackten Verzeichnis:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m playwright install chromium firefox webkit
OUT="$HOME/SHAYE-Host-252-$(date +%Y%m%d-%H%M%S)"
python qualify_host.py --output "$OUT"
python verify_host.py "$OUT" --expected-os Darwin
```

Windows PowerShell, im entpackten Verzeichnis:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m playwright install chromium firefox webkit
$out = Join-Path $HOME ("SHAYE-Host-252-" + (Get-Date -Format yyyyMMdd-HHmmss))
.\.venv\Scripts\python.exe qualify_host.py --output $out
.\.venv\Scripts\python.exe verify_host.py $out --expected-os Windows
```

Exit 0 = PASS (alle 17 synthetischen Host-Fälle), 2 = PARTIAL (mindestens ein BLOCKED, kein FAIL), 1 = FAIL oder ungültiger Nachweis. Die zweite Ausführung arbeitet ohne Browser und Netzwerk, verändert keine Dateien. Den gesamten unveränderten Ausgabeordner privat an den Entwicklungsagenten übergeben; keine Logdatei oder Manifest nachträglich bearbeiten. Bei Fehler ohne vollständige Reports ist der Ordner ein Diagnoseartefakt, kein akzeptierter Qualifikationsbeleg. Alte Host-Berichte /1 aus V2.5.1 werden absichtlich nicht als /2-Nachweise akzeptiert. Frische Prüfung nötig.

## 2. Empfang und Verifikation
`python verify_host.py <entpackter-Berichtordner> --expected-os Darwin` bzw. `Windows`. Der Empfänger verwendet die unveränderten V2.5.2-Programm- und Prüfdateien; keine aus dem Nachweisordner stammenden Skripte ausführen. Die Allowlist erwartet genau zehn reguläre Dateien (je vier Rohberichte und Logs, HOST-QUALIFICATION.json, SHA256SUMS.txt). Manifest vollständig, keine doppelten Einträge, fremden Dateien, Symlinks oder übergroßen Einzeldateien (8 MiB je Datei). Abgleich von Programm-, Runner-, Probe-, Support- und Bericht-Hashes, vollständiger Matrix, Einzelstatus, Exit-Code und Aggregation. Konsistent gefälschte Berichte sind ohne vertrauenswürdige externe Attestierung nicht auszuschließen. Kein Nachweis erteilt Freigaben; Veröffentlichung HOLD.

## 3. Verbindliche reale Tore (nicht durch Runner ersetzbar)

| Tor | Erforderlicher Nachweis | Status dieses Pakets |
|---|---|---|
| macOS | Host-Report /2; persönlicher Safari-/VoiceOver-Test, echte Medien | UNVERIFIED |
| Windows | Host-Report /2; Chromium/Firefox, NVDA, echte Medien | UNVERIFIED |
| Native Browserpersistenz | Bytevergleich, Neustart, Mehrtab-Konflikt, Quota, Löschung | BLOCKED in Entwicklungsumgebung |
| Reale Nutzung | Tatsächlicher Zeitaufwand, Bedienung und größere zugelassene Medien | UNVERIFIED |
| Foundation und Studio | Lokaler HEAD, Branch, sauberer Arbeitsbaum, AGENTS/Skills, native Integrations- und Build-Nachweise | UNVERIFIED |
| Private Website | Reale gerenderte Route, Variante E, Rift, Responsive, Accessibility; persönliche Beurteilung | UNVERIFIED |
| Private HTTPS-Installation | Gesonderte Freigabe, Zugriffsschutz, Rückdownload/Hash, Rollback | UNVERIFIED |
| Veröffentlichung | Gesonderte Eigentümerfreigabe | HOLD |

Reales Projekt und Foundation-Workflow gemäß PRAXISABNAHME.md und FOUNDATION-INTEGRATION.md. Vor Integration aktuellen lokalen Foundation-Stand feststellen; öffentliche Remote-Revision ist kein Ersatz. In diesem Durchgang wurde `main` lesend am Remote-HEAD `6c1203f20eda92c63b3816e2160440c964c48652287bc98d80baff7a8d24cec1` ermittelt; tatsächliches lokales Repo nicht erreichbar. Kein Push, Upload, produktiver Import oder Deployment.

## 4. Nächste Iteration
Erst bei tatsächlichen Zielsystembefunden gezielte V2.5.x-Korrekturen. Keine Freigabe durch bloße synthetische Prüfzahl. V3.0 bleibt zurückgestellt, bis die verbindlichen realen Tore nachgewiesen und vom Eigentümer abgenommen sind.
