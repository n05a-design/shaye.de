# SHAYE 0.6.1 · Lokale technische Abnahme

**HOLD** für jede Veröffentlichung. Stand auf development ab 2daac9f. Die private Kette hatte vor Beginn keine Nutzerrevisionen. Git-Bundle separat wiederhergestellt und geprüft. Studio-Verzeichnisse separat archiviert, entpackt und verglichen. Keine Remote-Aktion.

## Befunde und Prüfweg

FINDINGS-0.6.1.csv führt 45 lokal bestandene, neun teilweise offene und vier zurückgestellte Positionen. Alle 50 alten IDs und Ausgangsstatus wurden gegen R05 abgeglichen. Der für G49 wieder geöffnete lokale Umfang ist durch die acht neuen Nachweise abgedeckt. Alte Evidenz ohne neue Ausführung bleibt als solche eingegrenzt. R09, D32 und E36 bleiben Teilbefunde. Kein vollständiger öffentlicher Ausgabegraph.

Original-ZIP und Manifest geprüft, Studio-Quellen mit Arbeitsstand verglichen, Patch zuerst mit git apply --check und auf separater Kopie qualifiziert. In review/r05-zip.json, r05-candidate.json und r05-final.json stehen die drei Messungen. 5, 12 und 14 von 14 Erwartungen erfüllt. Prüfer wertet IDs und expected_met aus. UI-Proben mit simulierter API, Store mit Fault-Injection, Lifecycle mit Testprozessen. S06 und S14 erforderten eigene Arbeit. Vor Journal-Freischaltung bestanden die P1-Proben sowie die gesonderten Prozess-, Konflikt- und Übernahmetests.

| Bereich | Ergebnis und Evidenz im Review |
|---|---|
| S51–52 | Eigene Revision bei Überholung, Restdatei und Schreibfehler, echte Prozesskonkurrenz, Antwortverlust nach HTTP-Commit und Konfliktwahl zweier Tabs. tests/integrity.mjs, recovery.py und R05. |
| S53 | Echte Kind-PIDs mit Testskripten, SIGTERM-resistenter Prozess, Timeout, Portkollision, schneller Wechsel und Bereinigung. Sechs reale Vorschauen aus Testdaten und privater Kopie plus eine Journal-Fixture. |
| S54–55 | Theme-Folge und explizite Wahl, ungültige IDs und Bilder, Leere und Überlänge. Der ergänzte Fokus-Test deckte eine zu spät aufgehobene Formularsperre auf. Nach Korrektur Fokus, Beschreibung und axe bestanden. |
| S56 | Tests mit geänderter Basis, manueller Zuordnung, veralteter Bestätigung, neuer Generation und Wiederherstellung. CLI zusätzlich mit synthetischer Kette für backup, compare, adopt und export ausgeführt. |
| S57–58 | UTF-8-Budget, EROFS und ENOSPC simuliert, beschädigter Verlauf blockiert. Vier Editorwege. Sieben Beiträge mit 61 eindeutigen Kapitelzuordnungen. Nur vorhandene Titel im Verzeichnis der Tafeln werden geändert. |
| Plattform | Zwei Builds mit 660 bytegleichen Dateien, 51 Routen ohne JavaScript, 5 private Ausschlüsse. Astro 0 Fehler, Warnungen und Hinweise. 234 Browserfälle, 65 Funktionsfälle, 1008 visuelle Messungen, 63 Studienfälle, 54 Fokus- und Themefälle. browser.json, feature_checks.json, visual.json, studies.json, focus.json und units.txt. |
| Studio | 39 bestehende Datensätze inklusive 36 Layout- und Themefällen in Chromium, Firefox und WebKit. 15 Studio-Screenshots. Stichproben von Case, Mobilansicht, Konflikt, Journal, Busy und Fehler visuell gesichtet. Textfeldhöhe nach überlanger Eingabe begrenzt und erneut geprüft. |
| Vertrag | 13 Designprüfungen, 16 Kontrastpaare, vier Skillspiegel. GATES-0.6.1.md dokumentiert GT01–14, Vorprüfung und Abschluss. |
| Schutz | Release erwartungsgemäß blockiert mit Exit 2. Gitleaks für dist ohne Treffer, npm audit zum Prüfzeitpunkt mit null gemeldeten Schwachstellen. |

Das ZIP enthält synthetische Eingabedaten und eine Prüfanleitung. Die unabhängige Nachprüfung erfolgt nach Entpacken mit SHA256SUMS, Quellvergleich, npm ci, Fixture-Build, sechs Basissuiten mit 77 Fällen, Schema-, Studio-, Design- und Policytests. Die Prüfsumme des fertigen Archivs liegt daneben.

Keine vollständige CMS-, WCAG-, Geräte-, Windows-, Safari-, Screenreader-, Hosting- oder Stromausfallqualifikation. 200 % beziehen sich auf die simulierte Root-Schriftgröße. Die persönliche Gestaltungsentscheidung, tatsächliche Rollen, fehlende Tafeln, Rechte und Produktivrouting bleiben offen. Keine Freigabe durch lokale Testresultate.
