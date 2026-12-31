# SHAYE · Statische Auslieferung

**HOLD.** Verbindliches Zielhosting (seit 30.12.2026): **Alfahosting**, Hauptdomain **`https://shaye.de/`**, manuelle Übertragung über **FileZilla** (bevorzugt SFTP). Konkrete Vorlage, Live-TLS-1.3-Check, Upload- und Rollback-Anleitung: [docs/HOSTING-ALFAHOSTING.md](docs/HOSTING-ALFAHOSTING.md) · [alfahosting.htaccess.template](docs/hosting/alfahosting.htaccess.template). Die aktuelle Upload-Liste für Produktion ist leer. Die private Dateiliste bezeichnet den Umfang der lokalen Abnahme. Eine spätere Upload-Liste wird ausschließlich aus dem genehmigten Exportmanifest erstellt.

## Freigabe vor jeder Übertragung

Der [Releasevertrag](docs/RELEASE-0.9.4.md) verlangt einen separaten Eigentümerbeleg und einen unabhängig hinterlegten Hash. Das autorisierte Ausgabemanifest muss PUBLIC und AUTHORIZED ausweisen. Alle Dateien vor dem Upload erneut hashen und den Zielpfad separat bestätigen. Interne Prüfläufe, private statische Dateien, Git-Bundles und das Review gehören außerhalb des Webroots. Die aktuellen privaten und synthetischen robots.txt sperren die Indexierung. Eine spätere Änderung erfordert eine neue Freigabe der Ausgabebytes.

## Nachgewiesene Struktur

Die private Ausgabe hat 44 Verzeichniseinstiege einschließlich der Startseite, 404.html, robots.txt, sitemap.xml, ein CSS- und ein JavaScript-Bundle, 589 WebP-Dateien, sieben WebM-Dateien und zehn WOFF2-Dateien. Der Inhalt liegt direkt unter der Zielwurzel. Links beginnen mit einem Schrägstrich. Die Website benötigt einen eigenen Webroot mit korrekten Verzeichnisindizes. Ein Unterordner benötigt eine gesondert geprüfte Pfadkonfiguration.

Ein lokaler Apache 2.4.67 hat die isolierte Kopie mit DirectoryIndex index.html, ErrorDocument 404 /404.html und passenden MIME-Typen ausgeliefert. Die Testkonfiguration liegt außerhalb des Webroots. Das lokale Hosting verwendet no-store und noindex. Browseraufrufe und Bytebereiche wurden lokal geprüft. Die produktive Konfiguration bleibt offen.

## Soll für einen späteren Host

- HTTPS und eine bestätigte Origin. Canonical, OG, Sitemap und robots auf den freigegebenen Host abstimmen. Die private Origin preview.invalid und das Testziel portfolio.invalid bleiben gesperrt.
- Exakte Großschreibung und URL-Kodierung der Pfade. Beide Formen /work/ und /work/index.html geprüft. Eine einheitliche Weiterleitung für /work sollte die Query erhalten. Die konkrete Regel am Ziel prüfen.
- HTML als text/html, CSS als text/css, JavaScript mit gültigem JavaScript-MIME-Typ, WebP als image/webp, WebM als video/webm und WOFF2 als font/woff2. XML und Text mit passenden Zeichensätzen. 206 und Content-Range für Video prüfen.
- HTML und unversionierte Dateien kurz zwischenspeichern oder revalidieren. Lange Cachezeiten nur für eindeutig versionierte Assets. Die Medien-ID allein beweist keine unveränderte Derivatkodierung. Nach einem Wechsel alte Referenzen und Cache-Invalidierung prüfen.
- Komprimierung für Text ausmessen. Video, WebP und WOFF2 bereits komprimiert ausliefern. Sicherheitsheader, CSP für Inline-Styles und den Theme-Start, Fehlerseite mit Status 404 und keine offenen Verzeichnislisten prüfen.
- Historische URLs nur nach dem geprüften Routenregister umleiten. 263 Positionen bleiben im historischen Testvertrag. Keine pauschale Weiterleitung zur Startseite. Geschützte Anwendungen, andere Subdomains und bestehende fremde Wurzeln bleiben außerhalb der Zielmenge.

## Geplanter Upload nach gesonderter Freigabe

1. Rechte, Host, Zielverzeichnis und autorisierte Dateiliste prüfen. Freigabestatus und vollständige Hashes des genehmigten Snapshots unabhängig bestätigen.
2. Aktuellen Stand der eigenen Portfolio-Wurzel und deren Hostregeln sichern. Wiederherstellung in einem getrennten Verzeichnis testen. Aktualisierte Weiterleitungen und Zertifikatszuordnung festhalten.
3. Mit SFTP oder verschlüsseltem FTP in eine neue isolierte Zielwurzel übertragen. Binärmodus und genaue Schreibweise verwenden. Dateien der Positivliste einzeln abgleichen. Keine Synchronisation mit Löschoption.
4. Übertragene Dateimenge und SHA-256 gegen das freigegebene Manifest prüfen. Vor Aktivierung direkt aufrufbare Seiten, Fehlerseite, Media-Range, CSS und Schriften, Navigation und Cache kontrollieren.
5. Erst nach ausdrücklichem GO den geprüften Webroot wechseln. Die letzte freigegebene Fassung zur Rücknahme behalten. Bei Fehlern den bisherigen Webroot wieder aktivieren, Cache erneuern und die alte Hashliste erneut prüfen.

## Ausschlüsse

Ausgeschlossen sind der gesamte Entwicklerordner, Git, node_modules, .local, Studio, Lab, System, Variantenvergleich, Audit, Quellen, private Register, Testprotokolle, abweichende Medien, Rohbilder, Schriftquellen, Downloadarchive und sämtliche nicht explizit genehmigten Dateien. Die geschützten Anwendungen bleiben eigenständig. Das Manifest und die Sicherungen gehören außerhalb der Webwurzel. Es gibt keine automatische Veröffentlichung.


## Lokale Rücknahmeprobe

Der Test tests/deploy_fixture.py verwendet ausschließlich den synthetischen öffentlichen Teststand. Ein unvollständiger Transfer, eine beschädigte HTML-Datei und eine zusätzliche Datei wurden zurückgewiesen. Die vorherige Ausgabe blieb aktiv. Die Probe installierte, wechselte zurück, stellte aus der Sicherung wieder her und installierte erneut. Drei getrennte Testanwendungen blieben bytegleich. Der atomare Zeigerwechsel ist eine lokale Simulation.

Die Zielwurzel vor einem realen Auftrag separat bestätigen. Den aktiven Webroot sichern und rücklesen. Einen neuen geschützten Slot anlegen und ausschließlich die erlaubten Dateien übertragen. Vor dem Wechsel alle Hashes prüfen. Einen bestätigten atomaren Hostwechsel verwenden oder eine geprüfte Wartungssperre mit HTTP 503 einsetzen. Ist beides nicht möglich, stoppen. Bei einem Fehler den vorherigen Slot wählen, Hashes und HTTP-Antworten prüfen und erst dann wieder öffnen. Kein Mirror und kein Überschreiben fremder Verzeichnisse.
