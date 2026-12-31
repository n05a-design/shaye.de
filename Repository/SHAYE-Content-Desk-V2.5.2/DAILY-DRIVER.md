# V2.5 – Daily Driver Qualification

**PARTIAL / HOLD.** V2.5 ist ein Konsolidierungsstand, kein öffentlicher Release. Die bestehenden Formate, Schnittstellen und Foundation-Werkzeuge bleiben erhalten. Keine neuen Serverabhängigkeiten, keine Synchronisierung, keine automatische Veröffentlichung.

## Änderungen am Produkt

- Import von Workspace, Entwurf und Routeninventar: ein Snapshot-Guard verhindert die Übernahme eines verspäteten Dateiimports, wenn der Projektbestand, aktive Entwurf oder verbundene Arbeitsdateien zwischen Auswahl und Lesen geändert wurden. Im Konflikt Datei erneut auswählen.
- Recovery: Guard vergleicht Dateiobjektidentität und Verifikationszustand; Dateien mit gleichen Metadaten, aber anderen Bytes sind nicht dieselbe Arbeitskopie.
- IndexedDB: blockierte Öffnung liefert kontrollierten Fehler, ein danach eintreffendes Handle wird geschlossen, ein verspäteter Upgrade-Vorgang abgebrochen. Transaktion prüft den beobachteten Speicherwert und den Arbeitsstand vor Schreiboperationen; bei Konflikt kein Überschreiben. Status nach Commit; bei inzwischen verändertem Arbeitsstand Hinweis auf älteren gesicherten Snapshot. Fehler oder Quota dürfen nicht als erfolgreiche Speicherung erscheinen. Die positive native Prüfung muss auf Zielsystemen erfolgen.
- Editorial: Textbaustein-Überschreibung und Delta-Übernahme sichern vorher den aktuellen Stand. Bei 20 Versionsständen wird nicht automatisch eine Version gelöscht. Nach externer Sicherung bewusst Platz schaffen.
- Projektübersicht: Anzahl verbundener Arbeitsdateien, ausdrückliche Unterscheidung zwischen JSON-Metadaten und Recovery, HOLD. Statusansage nur bei geändertem Text. Korrigierte Programmkennzeichnung.

## Qualifikation und lokale Wiederholung

`python run_qualification.py` baut reproduzierbar und führt alle Prüfprogramme aus. `node generate_contract.js --check` schützt den Intake-Vertrag. `python tests/daily_driver.py` prüft verspätete Importe, Dateiidentität, simulierte IndexedDB-Ereignisse und Konflikte, Schutzversionen, Grenzen, reale synthetische PNG-Archivierung und UI. `python tests/daily_rollback.py` führt tatsächlichen V2.5→V2.4→V2.5-Recovery-Rundlauf aus. `python tests/native_recovery.py` prüft die tatsächliche Engine/Origin-Matrix mit einer lokalen temporären Datei und Loopback-HTTP: zwei Tabs, Speicherung, Medienbytes, Reload, Konflikt und Löschung. Ausgaben unter `evidence/` sind an den HTML-SHA-256 gebunden. Browser und Node/Python/ffmpeg sind nur Prüf-/Buildwerkzeuge.

Für ein Zielsystem Playwright und unterstützte Browser installieren; `CHROMIUM` auf Chromium/Chrome-Executable setzen, wenn nicht `/usr/bin/chromium`. `SHAYE_FIREFOX` und `SHAYE_WEBKIT` optional gemäß Plattformmatrix. Reale Geräte, native Browserprofile, geschütztes HTTPS und Foundation separat nach `PRAXISABNAHME.md` qualifizieren.

## Betriebsregeln

- Metadaten-JSON ist kein Medienbackup. Recovery-Datei enthält private unverschlüsselte Arbeitsdaten, kein Agentenpaket. Externe Sicherung in separatem privaten Ordner speichern und testweise öffnen. Originale unverändert aufbewahren. Downloadstart ist kein Nachweis dauerhafter Dateisicherung.
- Browserablage ist optional und origin-/profilgebunden. Keine garantierte Quota oder Langzeitpersistenz. Legacy-localStorage hat keinen atomaren Compare-and-Set zwischen Tabs; nur einen aktiven Bearbeitungstab verwenden. Bei Konflikt extern sichern, aktuell gespeicherten Bestand öffnen, kontrolliert weiterarbeiten.
- Bestehende Grenzen unverändert: 100 Projekte, 20 Versionen, 1000 Medienreferenzen je Entwurf, 300 Module; 64 MiB deduplizierte Medien, 110 MiB Recovery-Datei, 2000 Medienblobs, 20 MiB Metadaten. Keine Garantie für reale Großprojekte. Messung dokumentierter synthetischer Dateien ist kein Produktions-SLA.
- Foundation / Studio bleiben verbindliche Inhaltsquelle. Kein direktes Schreiben in Foundation, keine neuen Rechte oder Freigaben. Native Integration und persönliche Abnahme sind offen; Veröffentlichung HOLD.
- Keine privaten Archive, Originalmedien, Referenzen, Testprotokolle, Quellcode oder lokale Bridge-Werkzeuge auf den FTP-Server laden. Ausschließlich `FTP-Upload/index.html` nach gesonderter Autorisierung in geschütztes Verzeichnis.

## V2.5.1 Ergänzung

Die Sicherungsanzeige bleibt nach einem Metadatenexport/-speichern bei verbundenen oder zurückgehaltenen Medien konservativ auf ungesichert. Medien separat per Recovery sichern. Versionswiederherstellung aggregiert aktuelle Sperren anhand ID oder SHA-256. Der native Host-Prüflauf einschließlich Browser-Neustart steht in `REAL-ENVIRONMENT.md`.
