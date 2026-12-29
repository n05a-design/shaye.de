# SHAYE — private Entscheidungshilfe R4

Referenz: PA1 / 80189349235d. HOLD. R4 ersetzt die private Hilfe R3 für neue Installationen, nicht die Website oder den Originalreview. Schema 2, Commit und Speicherkennung bleiben identisch. R3-Exporte können im Standardmodus ergänzt oder nach ausdrücklicher Bestätigung als aktiver Bewertungsstand wiederhergestellt werden. Vor Wiederherstellung den aktuellen Stand separat als JSON sichern. Altbewertungen werden nie durch den Wiederherstellungsmodus gelöscht. Browser-/Dateiwechsel können einen JSON-Transfer erfordern. Eine leere Sicherung löscht im Ergänzungsmodus nichts; nur bestätigtes Wiederherstellen setzt den aktiven Bestand auf leer.

## Mac — vorhandenes PA1-Archiv verwenden

Entpacke R4 in einen privaten Ordner. Python >= 3.11, Node und die vorhandene Python-Playwright-Testumgebung sind Voraussetzung für den vollständigen Abnahmelauf. Keine neue Installation erforderlich, falls die Werkzeuge vorhanden sind.

```bash
shasum -a 256 -c SHA256SUMS.txt
python3 prepare_review.py \
  --archive "$HOME/SHAYE-Varianten/Remediation-43b401c7758d/SHAYE-Design-Review-80189349235d-PA1.zip" \
  --output "$HOME/SHAYE-Designabnahme-PA1-R4"
node test_model.cjs
python3 browser_acceptance.py --review "$HOME/SHAYE-Designabnahme-PA1-R4" --engine chromium webkit
```

Das Testskript schreibt sein Logikprotokoll in den R4-Paketordner; ursprüngliches Archiv nach dem Verifizieren separat erhalten. Bestehende Ordner nicht überschreiben. Der Installer verwendet ca. 200 MB zusätzliche Daten plus 100 MiB Sicherheitsreserve; er verweigert Git-Zielordner und falsche Archiv-/Hilfenhashes. Eine unterbrochene Veröffentlichung kann einen teilweise befüllten Ordner hinterlassen; dieser trägt die Markierung `.shaye-installation-unvollstaendig` und darf nicht zur Abnahme verwendet werden. Keine automatische Löschung. Neues, freies Ziel wählen. Das vollständige Ziel wird nochmals gehasht, bevor die Markierung entfernt wird. Keine atomare Ganzordner-Veröffentlichung behauptet.

Nach erfolgreicher lokaler Browserabnahme `SHAYE-Entscheidung-R4.html` im neu vorbereiteten Review öffnen. Vorher ist der ursprüngliche Vergleich auf Port 4331 weiterhin nutzbar. A/B/C separat dokumentieren, wenn der Live-Vergleich sie nicht getrennt speichert. Live-Links können einen anderen Stand zeigen; tatsächlichen Commit überprüfen. Alte Aufnahmen sind weiterhin gekennzeichnet. Die Hilfe läuft unabhängig von 4331.

## Nachweisgrenze

36 Node-VM-Logiktests und sieben isolierte Installationsprüfungen bestanden. Kein realer Browserlauf: Chromium/WebKit-Binaries fehlen hier (Browserversuch.json). Fokuskorrektur implementiert, echte Wirksamkeit erst im Browser prüfen. Safari ist nicht Playwright WebKit. Keine persönliche Designentscheidung und keine Veröffentlichung. Keine weitere allgemeine Revisionsrunde nötig, bevor der Mac-Lauf vorliegt.
