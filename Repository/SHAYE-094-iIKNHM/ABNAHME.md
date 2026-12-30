# SHAYE 0.9.4 · Technische Abnahme

**HOLD.** Die lokale technische Qualifikation ist abgeschlossen. Die persönliche Abnahme, reale Rechtefreigabe, Windows, Geräte und der konkrete Produktionshost sind offen.

Quellstand 7947403c87e11748881ffa0000c88731feda4ade2c535a8759ab53555a1b76b0

Deployment-Test 64c7da4e0fb6c5d1be32ef3007dd5806b2e4aa2cca3d8f310da0eb6b6806228f

Dokumentation f2e8f111b89f7fd213fab66cdae7f12729b43e050c57819d21c00e4369620fd0

## Gate 0

Die drei V0.9.3-Archive bestanden den Hashabgleich. 141 Review-Dateien wurden einzeln geprüft. Die 29 Kriterien führen 20 PASS und neun PARTIAL. Die 13 früheren Abschnitte führen acht PASS und fünf PARTIAL. Der Addendum-Befund zur unterbrochenen Manifest-Erstellung ließ sich reproduzieren. Vor der Korrektur blieb eine Teilquittung stehen. Der neue Ablauf bindet die Dateihashes, synchronisiert und übernimmt atomar. Eine fehlende oder unvollständige Quittung ist kein Freigabebeleg. Die vorherige Ausgabe blieb bei Prozessabbruch, fehlgeschlagener Übernahme, verändertem Inhalt und einem Rendererfehler erhalten. Zwei parallele Builds hatten identische Manifeste und getrennte Verzeichnisse.

Die synthetische Pin-Prüfung erfasste Dateimodus, Widerruf, Wechsel, Verlust und Wiederherstellung. Der real gesperrte Standardaufruf und der öffentliche Aufruf lieferten Exit 2. Die 24 synthetischen Negativfälle bestanden. Es wurde kein echter Eigentümerbeleg erzeugt.

## Kanonische Ausgabe

Der private Webroot umfasst 655 Dateien, 44 reguläre Seiten und eine Fehlerseite. Alle 655 Hashes stimmen mit dem finalen V0.9.3-Stand überein. 1549 Graphverweise. Der Referenznachweis von 83 identischen und fünf einzeln erklärten Aufnahmen bleibt deshalb gültig. Die frühere 396-Fälle-Matrix wurde übernommen. Die zusätzliche Regression mit installiertem Chrome 159.0.8154.113 umfasste 132 Fälle einschließlich 44 ohne JavaScript. Alle 109 Projektziele wurden mit und ohne JavaScript erneut aufgerufen.

Der synthetische öffentliche Export hat 28 Dateien, 400 Freigabepositionen und 312 Graphverweise. Gegenüber V0.9.3 änderte sich ausschließlich die Robots-Metadatenzeile in 19 HTML-Dateien. Die zwei Produktionsprofile wurden anhand synthetischer Inhalte in PENDING-Verzeichnissen geprüft. Es gab keinen autorisierten öffentlichen Lauf.

## Betrieb und Wiederherstellung

npm run check, npm run build, npm test und npm run qa:studio bestanden. Die SHA-256-Git-Bundles wurden in getrennten Klonen mit git fsck geprüft. Eine frische Foundation mit Unicode-Pfad und Leerzeichen, separat wiederhergestelltem Katalog und Medien sowie npm ci reproduzierte alle 655 privaten, 27 bisherigen synthetischen und 28 neuen synthetischen Dateien. Node 26.15.1, npm 11.21.3, Python 3.12.16. Der minimale Teststand bestand mit Node 22.23.4 und npm 10.9.9 in einem neuen npm-Cache. Der unterstützte npm-Mindestwert 9.6.5 wurde nicht separat ausgeführt.

Apache 2.4.67 auf Loopback bestand HTTP, 44 HTTPS-Aufrufe, MIME, Range, gzip und Fehlerseiten. Die Testkonfiguration benötigte für 301-Antworten Header always set. Das normale Mac-Dateisystem akzeptierte falsche Großschreibung. Ein case-sensitives APFS-Testvolume wies sie ab. Das lokale Modul unterstützte für die Probe TLS 1.2. Ein Produktionshost wurde nicht geprüft.

Die synthetische Übertragungsprobe blockierte Teiltransfer, veränderte und zusätzliche Dateien. Der Wechsel zurück, die Wiederherstellung und erneute Installation bestanden. Die drei simulierten Nachbaranwendungen blieben bytegleich.

## Grenzen

Der öffentliche HEAD stimmte mit dem vorgegebenen Commit überein. Sechs QA-Verzeichnisse enthalten 25.406 Dateien. Das historische Verzeichnis und die geprüften geschützten Pfade zeigten gegenüber 814671e keine Git-Differenz. Die öffentliche Bereinigung steht aus. Der Glide-Upstream wurde mit dem bestehenden Pin verglichen. Sein neuer Stand bleibt außerhalb der aktuellen Release-Qualifikation. Der Auftrag wurde ohne Push, Deployment oder Änderung der Sichtbarkeit bearbeitet.
