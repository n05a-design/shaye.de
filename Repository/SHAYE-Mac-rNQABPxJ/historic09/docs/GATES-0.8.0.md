# R08 · Vorprüfung 10 und Abschluss 22

Gemeinsame Ausgangslage für Punkt 6 ist development ab 1934359, sauber. Keine fremden Arbeiten übernommen. Die Spalten bündeln die Fragen aus AGENTS je Schnitt.

| Schnitt | 1–2 Bestand | 3–5 Bedarf und Grenze | 7–9 Schicht, Dokumente, Daten | 10 Pflichtprobe |
|---|---|---|---|---|
| M0 | R06 und R07 | Bestandsschutz | getrennte Sicherung, Quellregister | Restore und Spiegel |
| M1 | evidence07 | I62, keine nachträgliche Aufwertung | QA, externer Vertrag, Quittung | Original und Mutationen mit -O |
| M2 | Graph07, Layout | I63, nur synthetisch | Astro und INFRA, eigenes publicDir | zwei Builds und drei Engines |
| M3 | URL-Matrix | I64/I67, kein Host | Testserver, erlaubte Pfade, Slots | HTTP, Abbruch, Restore |
| M4 | P1–6, B15, GT15 | I65/66/68, Identität erhalten | Footer und QA, keine Datenänderung | DPR, Fokus, native Grenzen |
| M5 | GIT-STRATEGIE | I68 ohne Cloud | lokale Fixture-Pipeline und Lockfile | SHA-256-Klon und CI |
| M6 | scripts/review.py | HOLD und Privacy | Export, Quittung und Befundmatrix | Archiv frisch entpacken |

## Abschluss über M0–M6

1. Anforderungen nach Tabelle, Status je ID in FINDINGS.
2. Schnittstellen und Nachweise pro Zeile in der Abnahme.
3. M2/M3 isolierte Quelle. M0/M1/M4–6 kein privater Export.
4. M4 bestehende Footerrolle. Sonst keine visuelle Änderung oder neue Galerierolle.
5. Tests der jeweiligen Zeile und review/units.txt.
6. M1 Mutationen, M2/M3 Verweigerungen, M4–6 Regression. M0 nur Lesetest.
7. M0 Git und Studio rückgelesen, M3 Slot und Restore, übrige ohne Draftmigration.
8. Website und Studio 0.8.0, Overlay v1 und Designvertrag unverändert.
9. M2 Komponentenliste in inputs08.sha256, sonst keine neue Komponente.
10. INFRA, ARCHITECTURE, GATES und README.
11. Deutsche Anleitung, keine neue Sprachversion.
12. Vier Skillpaare, keine Änderung redaktioneller Felder.
13. Lockfile, Archivmanifest und feste Ausgabepins. Keine Lizenzänderung.
14. M2 Testmedien. M4 private Messungen. Übrige ohne Ressourcenzugang im Produkt.
15. M3 Loopback, M6 private Ablage. Keine echten Hostzugriffe.
16. ROADMAP und FORTSETZUNG-0.9.0.
17. Offene Entscheidungen in OWNER.
18. CHANGELOG zum Produktstand.
19. Messgrenzen, tatsächliche Ausführungen und Blocker in ABNAHME.
20. PROJECT_STATE und REVIEW_README.
21. Lokale Sicherung und thematische Commit-Reihe ab 1934359.
22. Git-Stand, ZIP-Prüfsumme und Release-Exit separat prüfen. HOLD.

## Fortsetzung nach dem ersten Paket

Vorprüfung 1–2 und 7–9. Die bestehende Galerie besitzt eine umbrochene Modusleiste und eine zentrale Initialisierung. B15 und die vorhandene Zeile genügen. Keine neuen UI-Rollen oder persistierten Felder. Wegen der gemeinsamen Komponente drei HTML-Pins neu geprüft. 3–6. I65 auf development ab e6af7e8 mit vorhandenen Dokumentationsänderungen und CSV-Korrektur. Keine Rücksetzung. I62 und I63 um unabhängigen Aufruf des Gate und serverseitige Transferdaten ergänzt. 10. Vorher und nachher pro Browser und Breite, NoJS, HTTP, Layout und neue Archivprüfung. Die 22 Abschlusspositionen oben gelten einschließlich dieser Änderungen.

Am 27.12.2026 meldete der erneute Lesetest des Glide-Branches entwicklung den Stand 7bf1f17dc9899659a938808dd6b11faff502e502. GitHub-Compare gegen 72bd35ac ergab zehn zusätzliche Commits und 206 geänderte Dateien. Neun der 17 registrierten Pfade hatten je eine ersetzte Versions- oder Standzeile. Betroffen waren beide AGENTS, GLIDE_SYSTEM_VERSION, VERSION, die zentralen Designrichtlinien und Dokumentenpflege, der Produkt-Skill sowie Bento-Vertrag und Shell-Richtlinien. System 1.141.42, Produkt 1.4.4, Shell 0.24.1 und Bento 0.12.0. Kein neuer fachlicher Transfer aus diesen Änderungen. Die geprüften 17 Referenzobjekte, Transferentscheidungen und der aktive Pin bleiben erhalten. Keine Aussage über die Ausführung der Glide-Laufzeit.
