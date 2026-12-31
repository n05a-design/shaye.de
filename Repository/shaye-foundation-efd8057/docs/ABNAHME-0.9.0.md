# Teilabnahme 0.9.0 · 27.12.2026

**HOLD.** App a6b6c3d, Lauf F6F8A37B-5069-4AE9-89EE-F8D79A2F2674. Die Quittung receipt08.json nennt den exakten Runner zum Zeitpunkt der Bündelung. Die Dateinamen mit 07/08 bezeichnen fortgeführte Prüfwerkzeuge. Historische Vergleiche sind separat markiert. Frischprüfung des fertigen ZIP und dessen Hash werden nach Erstellung extern protokolliert.

| Schnitt | Status | Nachweis und Grenze |
|---|---|---|
| M0 | PASS lokal | Git-Bundle rückgelesen, Studio separat wiederhergestellt und verglichen. 70 Verzeichnisse im Ausgangssatz. 21 bereits fehlende historische R05-Pfade unverändert belassen. Alte Archive und 401 Manifestpositionen geprüft. Glide siehe GATES. |
| M1 | PASS RC0 | J69/J70. Auf 0.8.0 neun unerkannt akzeptierte Mutationen reproduziert. Kandidat weist alle ab. Aktueller Vertrag weist elf Fälle unter -O zurück. 13 Dateien, 86 Kanten, 15 Browserfälle, 66 Transfers, zwölf zusätzliche DPR-Proben. 263 URL-Positionen HOLD. Siehe probes09, negative09, distribution08 und routes08. |
| M2 | PARTIAL | J75. Filter und Entwurfsexport in Chromium, Firefox, WebKit geprüft. O01 entschieden, O02–O07 ausstehend oder blockiert. |
| M3 | BLOCKED real | J72. Selektionsprobe und 13 Ablehnungen bestanden. Kein realer Export oder Nachweis vollständiger realer Routen. |
| M4 | PARTIAL | J71 lokal bestanden. 26 bestehende Fehlerfälle sowie acht zusätzliche Prüfungen mit unterschiedlichen Releases, A–B–A, Wartung, Parallelzugriff und Nachbarvergleich. Siehe rollout09. J74 reale Infrastruktur unbekannt. |
| M5 | PARTIAL | J73 Laborwerte unten. J74 lokales SHA-256-Git und isolierte Tests. Safari-Automation BLOCKED laut Vorbefund. Windows, iOS, Android, VoiceOver und NVDA NOT_RUN. Keine Systemänderungen. Remote und gehostete CI nicht autorisiert. |
| M6 | PARTIAL | Lokale Regression und Paketverfahren unten. Reale Abnahme bleibt ausstehend. |

## Regression

Zwei private Builds mit 661 identischen Dateien, 51 Routen. Typprüfung ohne Befunde. 234 Browserkonfigurationen, darunter 48 axe-Prüfungen, 65 Funktionen, 1.008 visuelle Prüfpositionen, 51 Smoke-Routen. NoJS über 51 Routen mit fünf ausgewiesenen Ausnahmen. 54 Theme- und Fokusfälle, zweimal 36 Tastaturprüfungen, 30 Randfälle einschließlich Zoom. Studio 39, Merge 10, R05 14 und Recovery. Import, Schema, Datenschutz, Design, Graph, Video-Seek und Release-Sperre siehe units.txt und Einzelprotokolle. npm audit ohne gemeldete Schwachstellen. Gitleaks ohne Treffer im geprüften Build. Kein vollständiger WCAG-Nachweis.

Beim lokalen HTTP-Lauf trat ein Verbindungsabbruch vor Eingang einer Anfrage auf. Die erwarteten Transferbelege waren vollständig. Acht Archivmutationen abgewiesen. Die Befundmatrix enthält 68 fortgeschriebene Positionen und sieben abhängige Aufgaben. 56 PASS, 14 PARTIAL, vier DEFERRED und eine BLOCKED. Historisch übernommene Bewertungen sind keine neuen Einzelabnahmen.

## Messgrenzen

20 Profile im Budgetvergleich, 60 Vorwerte aus 0.8.0 und 60 neue Messungen. Desktop Rift CLS-Median 0,055 auf 0,009. Zwölf Kontrollläufe in rift09 zeigen Beiträge von Schriften und Clientinitialisierung. Ohne beide sank die gemessene Verschiebung auf null. Die frühere Spitze ist nicht eindeutig erklärt. Keine Änderung der Typografie auf Verdacht. Die mobile Architektur-Ladezeit im Vergleich stieg von 268 auf 436 ms. Keine pauschale Beschleunigung ableitbar.

Architektur Desktop 602.097 Byte und CLS 0,006. Neun Galerieprüfungen ohne Versatz. Original 834 × 417, Derivate 480 und 834 Pixel. Für höhere echte Auflösung ist eine bessere Quelle erforderlich. Work Desktop 374.008 Byte, mobil 251.958 Byte, Bildwahl 960 bzw. 1.800 Pixel bei 742 CSS-Pixeln und DPR 1/2. Digitale Skulptur mobil 286.695 Byte und CLS 0,001. Labordaten ersetzen keine Feldmessung.

R10 führt die neuen Ergebnisse und Grenzen in [FORTSETZUNG-1.0.0.md](FORTSETZUNG-1.0.0.md) weiter. Die historische Quittung gilt ausschließlich für ihren Lauf.
