# Freigabe und Rücknahme · 0.9.0

| Stufe | Umfang | Stand |
|---|---|---|
| RC0 | Fünf isolierte Astro-Routen mit synthetischen Testrechten | lokal geprüft, nur für Tests |
| RC1 | Gesamtes Portfolio als Ziel, Einzelentscheidungen je Nutzung | BLOCKED, null Freigaben |
| Staging | Separate Berechtigung, authentifizierte isolierte Zielwurzel und Rückweg | BLOCKED |
| Produktion | Gesonderte Owner-Entscheidung nach realer Abnahme | HOLD |

## Entscheidungen und Datenfluss

O01–O07 in ENTSCHEIDUNGEN.md sind führend. Lokal nach privatem Build mit python -BO scripts/owner09.py das Register erzeugen und .local/Owner-Decision-Center.html öffnen. Nach Route, ID oder Hash suchen. Die 3.432 Einträge enthalten 1.475 Feld- und Nutzungspositionen, 1.643 separat beobachtete Medienreferenzen und Quellzuordnungen. Mehrere Nutzungen desselben Mediums bleiben unterscheidbar. Entwürfe nur privat exportieren. Das Review enthält die leere Vorlage und scope09.json. Ein Entwurf, eine URL oder eine Entscheidung über den Umfang erteilt keine Rechte.

scripts/projection09.py reduziert vor dem Rendern anhand des erlaubten Plans und der einzelnen Nachweise. Bei neuen Bytes, Zuordnungen oder Bedingungen erneut belegen. Die isolierte Probe validiert Auswahl und Ablehnung. Kein freigegebener realer Katalog vorhanden. Renderintegration und vollständige transitive Prüfung aller realen Seitentypen stehen aus. Privates dist, Studio und interne Darstellungen sind nie Eingabe einer Distribution.

## Technische Grenzen

Der RC0-Vertrag gilt nur für die festgelegten Astro-Eingaben. tests/release09.py kontrolliert Dateigraph, Browserpflichten, binäre Bytes, Bereiche und erwartete Texttransformationen einschließlich Origin und Gzip. WebKit-Blob-URLs ersetzen keinen HTTP-Beleg. Die geprüfte Zuordnung der 263 URL-Zeilen ist eingefroren. Jede Änderung braucht eine neue Prüfung von Zielidentität, Rechten, Host und Schutzgrenze. Kein aktives Redirect oder Gone. Die Prüfsummen belegen Konsistenz. Sie sind keine signierte Herkunftsbestätigung.

Erst die externe ZIP-Prüfsumme prüfen, dann mit einem vertrauenswürdigen scripts/archive09.py in ein neues Verzeichnis extrahieren. Dort nach npm ci --ignore-scripts --no-audit --no-fund mit python -B scripts/ci08.py die lokale Pipeline ausführen. Für beide Pakete zusammen vor dem Lauf python -BO tests/release09.py . PFAD_ZUM_SYNTHETIC_ONLY_ZIP verwenden. Neue Läufe getrennt aufbewahren. Quittungen nie zum Kaschieren abweichender Ergebnisse erneuern.

## Lokaler Rollback-Vertrag

Siehe INFRA-0.8.0.md und HOSTS-0.9.0.csv. 14 Hostnamen aus der URL-Matrix, Eigenschaften UNKNOWN bis zum jeweiligen Nachweis. Keine Freigabe für Serverzugriffe. Nur verwaltete Dateien in neuen Slot übertragen, gegen separates Sollmanifest rücklesen. Bei Abweichung alten Slot erhalten. Erst nach vollständiger Prüfung atomar umschalten oder unter geprüfter 503-Sperre wechseln. Bei Fehler auf geprüften alten Slot zurückstellen, HTTP-Antworten, Pfade, Prüfsummen und Nachbarn erneut vergleichen. Kein Spiegelabgleich mit Löschwirkung.

tests/rollout09.py vergleicht A mit vier Dateien und B mit 13. HTML und wide.webp wechseln, alte Skripte entfallen, ein Astro-Chunk kommt hinzu. 100 parallele Lesevorgänge prüfen vollständige Einzelantworten. Das garantiert keine durchgehend gleiche Version über mehrere Requests eines Clients. Slotwechsel, Rücknahme, Fehlersimulation und Restore gelten nur lokal. Vor Staging auch Cache-Verhalten alter Clients, Erreichbarkeit alter Chunks, Backup und Wiederherstellung beim Provider belegen.
