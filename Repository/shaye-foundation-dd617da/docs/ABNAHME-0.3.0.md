# Abnahme 0.3.0 · 26.12.2026

**Lokaler technischer Stand bestanden.** Persönliche Abnahme, Freigabe zur Weitergabe und produktives Deployment offen. Basis development bei e346c05. Keine Änderungen am historischen Webroot oder an eigenständigen Anwendungen. Kein Remote eingerichtet.

## Tatsächlich ausgeführte Prüfungen

| Prüfung | Beobachtung |
|---|---|
| npm ci --ignore-scripts --no-audit --no-fund, npm run import | Lockfile installiert, geprüfter Snapshot und lokale Cache-Dateien erneut eingelesen. FFmpeg und FontTools für die Medienprüfung. |
| npm run check | 0 Fehler, Warnungen und Hinweise. |
| npm run build zweimal | 51 statische HTML-Seiten. Alle 660 Dateien im zweiten Durchlauf mit identischer SHA-256-Prüfsumme. Gleiches Gerät, abgeschlossener Import. Keine geräteübergreifende Reproduzierbarkeitsbehauptung. |
| npm test inklusive npm run migration | Verweise, interne Links, Hauptüberschriften, IDs, Alt-Attribute, Canonicals, Sitemap, Bildgrößen und EXIF-Abwesenheit, Schriftprüfsummen, 7 reine Videostreams, 606 registrierte Medienausgaben, Freigabesperre und Anzahl der Inhaltstypen bestanden. |
| npm run nojs | Alle 51 HTTP-Routen unter Chromium bei 375 px ohne JavaScript mit sichtbarer Navigation und H1, ohne gemessenen horizontalen Überlauf. 5 private Testpfade antworteten mit 404. |
| npm run browser | 198/198. 22 Seitenauswahlen einschließlich der 10 vorherigen Fälle × 3 Breiten × Chromium, Firefox, WebKit. Keine beobachteten JS-Ausnahmen oder HTTP-Fehler, kein gemessener horizontaler Dokumentüberlauf. 72 lokale Screenshots. |
| axe-core | 44 automatisierte Prüfungen unter Chromium bei 320 und 1440 px, keine gemeldeten Verstöße im getesteten Zustand. |
| npm audit | Keine gemeldeten Schwachstellen. |
| gitleaks dir dist --redact=100 --no-banner | Exit 0, kein Befund. Keine Wiederholung der historischen Sicherheitsanalyse. |

Die Browsermatrix nutzt 320×640, 768×1024 und 1440×900. Helles Systemthema bei 768 px, dunkles bei den anderen Breiten. Reduzierte Bewegung ist bei beiden kleineren Breiten angefordert. Geprüft wurden Sprunglink mit Tab bzw. Option+Tab in WebKit, mobiles Menü, Escape, Themewechsel, Hero-Wechsel, Filter, sechs Galeriemodi, Einzelbilder, Dialog, Pfeiltasten und Fokusrückgabe. Der Fonttest prüft Rift und Ulmer Fraktur einschließlich Reglerzahl, Text, Größe, Zeilenhöhe, Achsentaste, Variantenwechsel und Reset. Die Suche wurde mit Rift, Einschränkung auf Software, Nulltreffer und Rücksetzen auf 39 Einträge geprüft. Das erste Video wurde in Chromium gestartet. Die Medienprüfung mit ffprobe deckt alle sieben Streams ab. Kein Nachweis vollständiger Wiedergabe in allen Engines.

## Visuelle Beurteilung

Ausgewählte Ansichten von Oase und Rift wurden mit den historischen Chromium-Screenshots bei 1440 px verglichen. Die alte Oase-Ansicht zeigte in der isolierten Baseline eine leere Einbettungsfläche. Die neue Doppelseite stellt ein echtes Motiv und einen nativen Link in den Vordergrund. Bei Rift ersetzt der editierbare Tester die separaten Musterflächen. Die vertikale Kapitelmarkierung bleibt auf breiten Projektansichten als Orientierung erhalten. Die Grundnavigation bleibt horizontal beziehungsweise mobil aufklappbar.

Stichproben in den Desktop-, Tablet- und Mobilansichten umfassten außerdem Magazin, Streetwear, Journal, Suche und Software. Nach der ersten Durchsicht wurden die grauen Balken um das Oase-Motiv entfernt und die Zeilenaufteilung der Tablet-Navigation korrigiert. Die finale Tabletaufnahme zeigt beide Korrekturen. Die drei Hero-Varianten unter /system/ sind Alternativen zur persönlichen Begutachtung. Es wurde keine endgültige Art Direction ausgewählt.

## Belege und Grenzen

Lokale Belege in .local unter final3.log, build3.sha, repeat3.log, browser.json, screens/, nojs.json, scan3.log, stats.json, content_migration.csv, asset_disposition.csv, media_registry.json und url_matrix.csv. Das Review enthält nur eine bereinigte Auswahl. Die Sicherung enthält den vorherigen Build und dessen Testbelege.

Keine vollständige manuelle WCAG-, Screenreader-, Zoom-, Safari-, Windows-, Hosting- oder Performance-Qualifikation. Noch offen sind die redaktionelle Freigabe, individuelle Beschreibungen mehrerer Abbildungen, Schrift- und Bildrechte, PDF-Ausgabe und persönliche Rollen. Die private Vorschau enthält nicht freigegebene Inhalte. Die öffentliche Menge bleibt leer. Die ZIP-Erstellung ist keine Freigabe zur Veröffentlichung.
