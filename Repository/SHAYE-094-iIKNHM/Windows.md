# Übergabe an Windows

**Windows UNVERIFIED.** Auf macOS wurde eine frische Arbeitskopie in einem Pfad mit Leerzeichen und Umlauten wiederhergestellt. Das Git-Objektformat ist SHA-256. Der aktive Branch heißt development. Die Foundation erfordert Node ab 22.23.4 und npm ab 9.6.5. Die geprüften Kombinationen stehen im Abnahmebericht. Python 3.12.16 wurde mit den gepinnten Anforderungen verwendet.

1. Schreibzugriff auf dem Mac beenden. Git-Bundle, Katalog, Medien und Studio-Revision separat sichern. Den Hash jeder Übergabedatei prüfen. Das Bundle und die privaten Daten außerhalb von OneDrive übertragen.
2. Einen lokalen NTFS-Ordner mit ausreichenden Rechten verwenden. Die Git-Version muss SHA-256-Bundles unterstützen. Git-Objektformat, Branch, HEAD und Status prüfen. Der kurz gehaltene Pfad reduziert Probleme mit Windows-Pfadlängen.
3. Die Abhängigkeiten über das Lockfile installieren. Kein Kopieren von node_modules, venv, Browser-Cache oder generierten Ausgaben. Die Git-Regel erzwingt LF für Text. Großschreibung, Unicode und Dateinamen am Ziel gegen die Quelle prüfen.

```powershell
git clone -b development C:\Transfer\qualified.bundle C:\Dev\shaye-foundation
Set-Location C:\Dev\shaye-foundation
git fsck --full
git rev-parse --show-object-format
git status -sb
node -v
npm -v
npm ci --ignore-scripts --no-audit --no-fund
py -3.12 -m venv .local\venv
.\.local\venv\Scripts\python.exe -m pip install -r requirements.txt
.\.local\venv\Scripts\python.exe -m playwright install chromium firefox webkit
```

Die private Basis benötigt .local/catalog.json und .local/public/media. Die synthetische Prüfung braucht zusätzlich fixture aus dem geprüften Review. Einen vollständigen Offline-Cache nur nach einem erfolgreichen Installationslauf für das Zielsystem voraussetzen. Bei unvollständigem Cache online mit demselben Lockfile installieren. Die Python-Abhängigkeiten sind separat zu installieren.

In der vollständigen Foundation npm run check, npm run build, npm test und npm run qa:studio ausführen. Die beiden lokalen Releaseprofile über npm run release -- --synthetic und npm run release -- --private-static vergleichen. Für die isolierte Review-Fixture gelten ausschließlich die Befehle in START_HIER.md. Die SHA-256-Dateiliste mit Get-FileHash prüfen. Die atomare Übernahme benötigt ein lokales Dateisystem mit Hardlinks. Die öffentliche Freigabe sperrt unter Windows, solange keine qualifizierte ACL-Prüfung vorliegt. Für die reale Autorisierung den geprüften Mac verwenden.
