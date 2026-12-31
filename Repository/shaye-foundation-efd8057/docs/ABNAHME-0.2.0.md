# Abnahmebericht 0.2.0 · 26.12.2026

**Technische lokale Abnahme bestanden.** Keine persönliche, rechtliche oder produktive Abnahme.

| Prüfung | Beobachtung |
|---|---|
| npm ci --ignore-scripts --no-audit --no-fund | 273 Pakete installiert |
| npm run import | 188 eindeutige Bildquellen, 396 WebP-Derivate, zehn WOFF2-Dateien. 65 Aufnahmen in fünf Serien und 30 unterschiedliche Bildtafeln innerhalb der drei Projekte |
| npm run check | 0 Fehler, Warnungen und Hinweise nach Korrektur der Typen |
| npm run build zweimal | 32 Seiten, 440 Dateien beim zweiten Durchlauf mit identischem SHA-256. Vergleich auf demselben Mac mit demselben abgeschlossenen Import |
| npm test | HTML-Ziele, Medien, Alt-Attribute, Abmessungen, EXIF-Abwesenheit der Derivate, Font-Hashes, IDs, Canonicals und Sitemap bestanden. 253 Zeilen der lokalen URL-Matrix. Release-Negativtest mit Exit 2 |
| npm run nojs | 32 HTTP-Seiten in Chromium ohne JS bei 375 px geprüft. Fünf private Pfade lieferten 404 |
| npm run browser | 90 von 90 Durchläufen in Chromium, Firefox, WebKit auf 320×640, 768×1024 und 1440×900. Zehn Seiten je Kombination. 36 Screenshots. Keine beobachteten JS-Fehler oder horizontalen Überläufe |
| axe-core | 20 automatisierte Prüfungen in Chromium bei 320 und 1440 px ohne gemeldete Verstöße |
| npm audit | Keine gemeldeten Schwachstellen im getesteten Lockfile |
| gitleaks dir dist --redact=100 --no-banner | Exit 0, kein Treffer. Kein Beleg für Veröffentlichungsrechte |

Der erste Browserlauf hatte drei WebKit-Fehler. Ein isolierter Vergleich zeigte, dass Tab auf dem Body blieb und Option+Tab den ersten Link erreichte. Die Testmatrix verwendet für WebKit Option+Tab. Die Seite erzwingt keine abweichende Tab-Reihenfolge. Der korrigierte Lauf prüft Sprunglink, kompaktes Menü, Escape, Motivwechsel, Farbumschaltung, Serienfilter, Dialog, Pfeile, Fokus-Rückgabe, Regler, Variante und Reset. Reduzierte Bewegung ist bei den zwei kleineren Breiten angefordert. Das helle Farbschema ist bei 768 px voreingestellt. Keine Aussage über alle Kombinationen.

Private Belege stehen in .local unter qa.log, browser.json, browser-first.json, nojs.json, screens/, build.sha, repeat.log, dist-scan.log, media_registry.json und url_matrix.csv. npm run browser aktualisiert die Bilder. Fehlende Prüfungen betreffen Windows, reale Safari-Geräte, Screenreader, echten Zoom, vollständige manuelle Kontrast- und Inhaltsabnahme, Feldleistung und produktive Domains. Der Quellstand allein enthält keine privaten Rohdaten. Ein Neuimport braucht den autorisierten Snapshot.
