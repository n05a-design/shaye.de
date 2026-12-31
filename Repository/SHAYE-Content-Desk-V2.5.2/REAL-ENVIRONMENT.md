# V2.5.1 – Real Environment Hardening

Status PARTIAL / Veröffentlichung HOLD. Keine zusätzlichen Laufzeitabhängigkeiten, keine Synchronisierung, keine externe Änderung.

## Reproduzierte Befunde und Korrekturen

1. V2.5 konnte nach Metadaten-Gesamtbackup oder localStorage-Speicherung einen vollständig gesicherten Projektbestand anzeigen, obwohl verbundene Arbeitsmedien nicht enthalten sind. V2.5.1 hält das Warnsignal bei vorhandenen Sitzungs-/retinierten Medien konservativ aufrecht. Ein Recovery-Downloadstart ist weiterhin kein Beleg dauerhafter Sicherung; Warnungen können auch nach einem externen Backup bestehen bleiben.
2. Beim Wiederherstellen eines historischen Entwurfs konnte die erste aktuelle ID-Übereinstimmung eine zweite aktuelle SHA-256-Übereinstimmung mit strengeren KI-/Rechteeinschränkungen verdecken. V2.5.1 berücksichtigt alle passenden aktuellen Datensätze; denied hat Vorrang vor local, positive KI-Angaben werden nicht übernommen, restricted bleibt erhalten.
3. Recovery verwendet eine direkte Byte-Schleife statt Uint8Array.from mit Mapping-Callback. Base64-Kanonizität, Größen, SHA-256 und Datenvertrag bleiben identisch. Kein nachgewiesener End-to-End-Geschwindigkeitsgewinn: 12,01 MiB Testvolumen im aktuellen parallel ausgeführten Testlauf, Hash 1,271 s, Export 3,824 s, Import 12,464 s. Vergleich mit früherer Einzelmessung nicht kontrolliert.

## Host-Prüflauf auf tatsächlichen Zielsystemen

Python (mit venv empfohlen) und Browserwerkzeuge sind ausschließlich Testvoraussetzungen. Die HTML-Anwendung selbst läuft ohne diese. Im entpackten Gesamtpaket ein Terminal öffnen.

macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m playwright install chromium firefox webkit
python qualify_host.py --output "$HOME/SHAYE-Host-Qualification-251"
```

Windows PowerShell (ohne Änderung der Execution Policy):

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m playwright install chromium firefox webkit
.\.venv\Scripts\python.exe qualify_host.py --output "$HOME\SHAYE-Host-Qualification-251"
```

Falls gewünscht, kann CHROMIUM auf ein vorhandenes Chrome-/Chromium-Executable gesetzt werden. Standard: vorhandenes System-Chromium auf Linux, sonst Playwright-Chromium. SHAYE_FIREFOX/SHAYE_WEBKIT optional für tatsächlich unterstützte Playwright-kompatible Binaries; Playwright-WebKit ist nicht identisch mit der realen Safari-Anwendung. Browserinstallation nur bewusst auf eigenem Gerät. Keine Administrator-/Unternehmensrichtlinie umgehen.

Der Runner kopiert nur die benötigte HTML-Datei, Verifier und Prüfprogramme in einen temporären Ordner. Er verwendet ausschließlich synthetische Inhalte, temporäre Browserprofile und einen lokalen Loopback-Server. Er überschreibt keine ausgelieferten Nachweise oder Nutzerprofile. Der Ausgabeordner muss neu sein und außerhalb des Anwendungsverzeichnisses liegen. Bei Wiederholung neuen Namen wählen. Ergebnisse enthalten HTML-Hash, Probe-/Runner-Hashes, Betriebssystem, Engine-Berichte, Logs und SHA256SUMS.txt. Private Nachweise, nicht per FTP hochladen. Exit 0 = alle angeforderten synthetischen Prüfungen PASS; Exit 2 = PARTIAL/BLOCKED; Exit 1 = FAIL. Keine dieser Ausgaben autorisiert eine Veröffentlichung.

Prüfbereiche: native Chromium-Datei-/HTTP-Metadatenpersistenz (2), Browser-Dokumentmatrix (3), native IndexedDB-Speicherung inkl. zweitem Tab/Reload/Löschung (6), tatsächlicher Browser-Neustart mit temporärem persistentem Profil, wiederhergestellten Medienbytes und bestätigter Löschung nach erneutem Neustart (6). In dieser Linux-Umgebung 1 PASS, 16 BLOCKED: Chromium-Dokumentkontext bestanden, native Navigation administrativ blockiert, weitere Engine-Executables fehlen. Der Neustart-Erfolgszweig ist noch nicht auf einem zulässigen Host nachgewiesen.

Vollständige Regression optional mit Node.js, Git und ffmpeg/libvpx: `python run_qualification.py` (überschreibt lokale synthetische Nachweise im entpackten Entwicklerstand). Für unveränderte Lieferintegrität separate Kopie verwenden. Keine Abnahme echter Geräte, echter Nutzerprofile, realer Medien, geschütztem HTTPS, Safari, Screenreader oder Foundation ableiten. Realprüfungen siehe PRAXISABNAHME.md.

## V2.5.2 — Nachweisvertrag /2

Der Host-Runner bindet zusätzlich Browserauswahl, Intake-Verifier und Intake-Vertrag. `verify_host.py` überprüft den vollständigen Berichtordner unabhängig vom Runner-Aggregat. Der native Metadatentest prüft den konkreten gespeicherten Titel, exakte JSON-Bytes nach Reload, Löschung und erneutes Reload. Die aktuellen Ausführungsbefehle und externen Abnahmetore stehen in NATIVE-ACCEPTANCE.md. Alte V2.5.1-Berichte nicht umbenennen oder nachträglich konvertieren.
