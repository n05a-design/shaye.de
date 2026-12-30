# SHAYE V0.7.0 · Lokale technische Abnahme

**HOLD.** Der Entwicklungsstand ist lokal ausführbar. Das synthetische Profil ist für die beiden festgelegten Seiten geprüft. Für die tatsächlichen 51 privaten Routen liegt keine öffentliche Distributionsfreigabe vor.

## Ergebnis je Arbeitsauftrag

- **M0** development, SHA-256, sauberer Start c821383. Git-Bundle separat wiederhergestellt und geprüft. Studio-Sicherung separat entpackt und verglichen. R06-Manifest, ältere Review-Prüfsumme und 58 Befund-IDs abgeglichen. In der historischen Ablage fehlen lokal 21 versionierte R05-Dateien. Die gesicherte R05-Kopie stimmt mit dem früheren Git-Export überein. Ursache offen, keine Wiederherstellung im Original. Glide entwicklung stand bei 72bd35ac8e7b81dc9c6d91a443b3b4cf7b314d86, System 1.141.39, Shell 0.24.1 und Bento 0.12.0. 17 Quellobjekte und vier Skill-Paare geprüft.
- **M1** [Graphvertrag](GRAPH-0.7.0.md), review/graph07.json und tests/approval07.json. 15 Dateien, 35 Kanten, zwei HTTP-Seiten und 18 abgewiesene Manipulationen. Begrenzter Renderer. R09, D32 und E36 bleiben für echte Produktionsausgaben teilweise offen.
- **M2 und M3** [Messreihen, Rückschritte und Accessibility-Matrix](QUALITY-0.7.0.md). 120 Messungen, 20 Medianprofile im Budget. 12 reproduzierte Fokus- und Layoutfehler in 30 Prüffällen vor der Korrektur, anschließend 30 bestanden. Native Abnahmen stehen aus.
- **M4** Vorschau mit gesperrter Indexierung und reserviertem Zielhost. 263 URL-Zeilen, davon 53 KEEP, 42 vorgeschlagene 301, 73 vorgeschlagene 410, 42 externe und 53 geschützte Ziele. Keine aktiven Umleitungen. Hosts, Rechte und Zuordnungen erfordern Entscheidungen.
- **M5** Merge-Probe von 9 auf 10 bestandene Fälle, sechs zusätzliche ungültige Auswahlfälle und vier simulierte Unterbrechungen beim Generationswechsel. Bestehende Revisionen blieben erhalten. Wiederanlauf über [Studio-Vertrag](STUDIO_ARCHITECTURE.md). Offene Angaben in [Entscheidungen](ENTSCHEIDUNGEN.md).
- **M6** Zweimal 661 bytegleiche Build-Dateien. Astro-Check ohne Fehler, Warnungen und Hinweise. 51 Routen ohne JavaScript, 234 Browserkonfigurationen, 65 Funktionsfälle, 1008 visuelle Prüfungen, 63 Studienprüfungen, 54 Fokusfälle und zweimal 36 R06-Fälle. 39 Studio-Prüfungen, 14 R05-Proben. Designvertrag, Kontrast, Governance, Schema, Medien, Referenzen, Prozesslebenszyklus und Freigabegrenzen geprüft. Release verweigert mit Exit 2. npm audit ohne gemeldete Schwachstellen. Gitleaks für Build und Paket, ergänzende Datenschutzprüfungen im Export.

## Reproduktion und Einordnung

Siehe README, [Vorprüfung und 22 Abschlusspositionen](GATES-0.7.0.md) und im Archiv die Anleitung mit SHA256SUMS.txt. review/versions.json dokumentiert macOS arm64, Node 26.15.1, npm 11.21.3 und Python 3.12.16. review/units.txt enthält Auszüge, review/thresholds07.json die Pflichtzahlen. Die privaten Browser- und Labordaten sind nur als bereinigte Ergebnisse enthalten. Das Fixture dient separaten technischen Prüfungen. Die früheren R05-Ausgangsproben und der Vergleichswert von 0.6.1 bleiben historische Evidenz.

61 Positionen im fortgeführten Register, davon 48 PASS, 9 PARTIAL und 4 DEFERRED. Die Zählung umfasst fortgeltende Befunde. Sie ist keine Zahl frisch ausgeführter Tests. [Nächster Auftrag](FORTSETZUNG-0.8.0.md).

## Lokale Commit-Reihe

Ab c821383 in Reihenfolge der Entwicklung. Die abschließende Dokumentation ist über git log --reverse --oneline c821383..HEAD nachvollziehbar.

| Commit | Änderung |
|---|---|
| cee66f9 | Synthetisches Ausgabeprofil |
| 185acaf | Merge und Generationen |
| 4e7e33c | Browserabgleich des Graphen |
| 8e46b30 | Version und HOLD |
| f5c8492 | SEO und Migration |
| a1346ad | Menü und Medienabruf |
| 527caaf | Fokus und Textvergrößerung |
| fa0a098 | Laborvergleich |
| 9e0904c | Evidenzprüfung und Review-Export |
| 27fdddc | Skill-Spiegel und Verträge |
