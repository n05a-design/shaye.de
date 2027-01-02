# Freigabe und Rücknahme · 0.9.0

**ODA R02 · HOLD.** Der Vertrag tests/projection-oda02.json bindet genau 18 synthetische Routen, Einzelverwendungen, Eingaben, Ausgabe und Verweise. Die feste Testfreigabe gilt ausschließlich für die Fixture. scripts/synthetic10.py komponiert E nach dem Astro-Build und prüft die statischen Dateien. scripts/snapshot.py verlangt ebenfalls synthetische Berechtigung und zwei identische Builds.

Die frühere R10-Quittung mit 20 Routen bleibt historisch. Lab und System entfallen im aktuellen Testprofil. Für den älteren Transporttest wurden geänderte Quellen und sieben Ausgabedateien nach deterministischem Neubau neu gebunden. tests/negative09.py erzeugt ohne Argument eine eigene frische Testumgebung.

Lokale Prüfung mit python -B tests/owner_distribution.py, python -B tests/negative09.py und python -B tests/synthetic10.py. Der letzte Befehl erzeugt einen neuen Nachweisordner für python -B tests/receipt10.py mit dem ausgegebenen Pfad. npm run release muss bei fehlenden Freigaben sperren. Ein späterer FTP- oder SFTP-Transfer darf ausschließlich die explizit freigegebene statische Ausgabe umfassen.

| Stufe | Umfang | Stand |
|---|---|---|
| RC0 | Fünf isolierte Astro-Routen mit synthetischen Testrechten | lokal geprüft, nur für Tests |
| RC1 | Gesamtes Portfolio als Ziel, Einzelentscheidungen je Nutzung | BLOCKED, null Freigaben |
| Staging | Separate Berechtigung, authentifizierte isolierte Zielwurzel und Rückweg | BLOCKED |
| Produktion | Gesonderte Owner-Entscheidung nach realer Abnahme | HOLD |

## Entscheidungen und Datenfluss

O01–O07 in ENTSCHEIDUNGEN.md sind führend. Lokal nach privatem Build mit python -BO scripts/owner09.py das Register erzeugen und .local/Owner-Decision-Center.html öffnen. Nach Route, ID oder Hash suchen. Der historische Stand mit 3.432 Einträgen enthielt 1.475 Feld- und Nutzungspositionen, 1.643 separat beobachtete Medienreferenzen und Quellzuordnungen. Mehrere Nutzungen desselben Mediums bleiben unterscheidbar. Entwürfe nur privat exportieren. Das historische Review enthält die leere Vorlage und scope09.json. R10 enthält nur die leere Vorlage. Ein Entwurf, eine URL oder eine Entscheidung über den Umfang erteilt keine Rechte.

scripts/projection09.py reduziert vor dem Rendern anhand des erlaubten Plans und der einzelnen Nachweise. Bei neuen Bytes, Zuordnungen oder Bedingungen erneut belegen. Die isolierte Probe validiert Auswahl und Ablehnung. Kein freigegebener realer Katalog vorhanden. Die separate synthetische Renderintegration ist in FORTSETZUNG-1.0.0.md beschrieben. Die reale Belegbindung und der reale Ausgabegraph stehen aus. Privates dist, Studio und interne Darstellungen sind nie Eingabe einer Distribution.

## Technische Grenzen

Der RC0-Vertrag gilt nur für die festgelegten Astro-Eingaben. tests/release09.py kontrolliert Dateigraph, Browserpflichten, binäre Bytes, Bereiche und erwartete Texttransformationen einschließlich Origin und Gzip. WebKit-Blob-URLs ersetzen keinen HTTP-Beleg. Die geprüfte Zuordnung der 263 URL-Zeilen ist eingefroren. Jede Änderung braucht eine neue Prüfung von Zielidentität, Rechten, Host und Schutzgrenze. Kein aktives Redirect oder Gone. Die Prüfsummen belegen Konsistenz. Sie sind keine signierte Herkunftsbestätigung.

Erst die externe ZIP-Prüfsumme prüfen, dann mit einem vertrauenswürdigen scripts/archive09.py in ein neues Verzeichnis extrahieren. Dort nach npm ci --ignore-scripts --no-audit --no-fund mit python -B scripts/ci08.py die lokale Pipeline ausführen. Für beide Pakete zusammen vor dem Lauf python -BO tests/release09.py . PFAD_ZUM_SYNTHETIC_ONLY_ZIP verwenden. Neue Läufe getrennt aufbewahren. Quittungen nie zum Kaschieren abweichender Ergebnisse erneuern.

## Lokaler Rollback-Vertrag

Siehe INFRA-0.8.0.md und HOSTS-0.9.0.csv. 14 Hostnamen aus der URL-Matrix, Eigenschaften UNKNOWN bis zum jeweiligen Nachweis. Keine Freigabe für Serverzugriffe. Nur verwaltete Dateien in neuen Slot übertragen, gegen separates Sollmanifest rücklesen. Bei Abweichung alten Slot erhalten. Erst nach vollständiger Prüfung atomar umschalten oder unter geprüfter 503-Sperre wechseln. Bei Fehler auf geprüften alten Slot zurückstellen, HTTP-Antworten, Pfade, Prüfsummen und Nachbarn erneut vergleichen. Kein Spiegelabgleich mit Löschwirkung.

tests/rollout09.py vergleicht A mit vier Dateien und B mit 13. HTML und wide.webp wechseln, alte Skripte entfallen, ein Astro-Chunk kommt hinzu. 100 parallele Lesevorgänge prüfen vollständige Einzelantworten. Das garantiert keine durchgehend gleiche Version über mehrere Requests eines Clients. Slotwechsel, Rücknahme, Fehlersimulation und Restore gelten nur lokal. Vor Staging auch Cache-Verhalten alter Clients, Erreichbarkeit alter Chunks, Backup und Wiederherstellung beim Provider belegen.

## Private Bearbeitung R10
Nach dem Build mit Python im Projekt-Venv scripts/owner09.py aufrufen. Die generierte .local/Owner-Decision-Center.html neben .local/public belassen. Bildvorschauen funktionieren lokal. Für A/B/C den Loopback-Server mit SHAYE_PREVIEW_PORT=4328 und node scripts/serve.mjs starten. Ohne laufenden Server bleiben die Sprunglinks offline. Erst Angaben und Rollen ausfüllen, dann Gruppen nach Route oder ID suchen. Beleg einmal pro Gruppe eintragen und einzeln zuordnen. Abweichungen als Ausnahme notieren. Der Zähler bewertet die Feldbelegung. Der Inhalt erfordert weiterhin fachliche Prüfung.

„Gesamtentwurf mit Belegen speichern“ erzeugt owner-evidence-1 mit registerDigest, choices, drafts, DRAFT/HOLD und null Freigaben. Download prüfen und privat sichern. Laden nur in einer leeren Sitzung mit demselben Register. Bei Drift alten Entwurf behalten und Änderungen anhand der Einzel-IDs und beider Hashes manuell abgleichen. Der kurze Angabenexport ist kein Gesamtentwurf. Kein automatischer Import in Studio, Rechtedaten oder Veröffentlichung. Die alte Vorlage bleibt in der Sicherung.

Für einen separaten Registerexport scripts/group_owner_register.py .local/uses09.json .local/Beleggruppen-R10.json mit einem freien Zielnamen ausführen. Das JSON enthält sämtliche Einzelpositionen. Die HTML-Vorlage bindet zusätzlich die lokalen Bildpfade und die Fallstudien ein.
