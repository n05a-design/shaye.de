# Arbeitsnachweis · 0.6.0

Nummern entsprechen dem Preflight und Abschluss in AGENTS.md. Die Einträge beziehen sich auf die lokale technische Arbeit. Eine externe Freigabe lässt sich daraus nicht ableiten.

## Vorprüfung je Schnitt

| Schnitt | 1–2 Bestand und Muster | 3–5 Anlass und Grenzen | 6–7 Basis und Schicht | 8–9 Folgen | 10 Abnahme |
|---|---|---|---|---|---|
| M0 | R03 Policy, drei Stylesheets, vorhandenes AGENTS | G44/G47/G48, kein Produktionsgraph | 1a24b7a sauber, Foundation | Vertragsgenerator, Skillspiegel, kein Assetimport | Negativfälle und Rollen |
| M1 | Katalog, Nav, Fokus, vorhandene Medien | G49, nur lokaler Zugriff | development, Hülle und Lesedienst | allowlist, Sitzungsprüfung vor Speicherpfad | Grenze und lesender Katalog |
| M2 | validateCatalog, Case, Hero zuerst | G49, Rollen und Rechte gesperrt | development, Domäne und Ablage | getrenntes v1-Overlay, Ausgangsstand erhalten | Konflikt, Abbruch, echter Build |
| M3 | Gallery, HomeView, Studienlinks | G46/G49/G50, A bleibt Vorschlag | development, Formulare und Astro | Caption-ID, Case-IDs, Studienfragment | Vorschau mit und ohne gespeicherten Stand |
| M4 | Browsermatrix, Review-Export | G45, kein Geräte- oder Hostingnachweis | development, Tests und Dokumentation | geprüfte Dateiauswahl, Fixture | isoliertes ZIP, Abnahmebericht |

## Abschluss je Schnitt

| Nr. | M0 | M1 | M2 | M3 | M4 |
|---|---|---|---|---|---|
| 1 | G44/47/48 | G49 Lesen | G49 Case | G46/49/50 | G45 |
| 2 | public-policy | boundary, server | store, domain | app, preview | review.py |
| 3 | kein Glide-Code | eigene Hülle | Zod und Overlay | Astro unverändert als Renderer | dist-Prüfung |
| 4 | D115 | Übersicht, Status | Eingabefelder | Bilder, Auswahl | Galerie, Screens |
| 5 | Kit, Probe | boundary-studio | studio.mjs | studio_browser | Fixture |
| 6 | falsche IDs | Host/Origin | ungültige Daten | Leertext | 3 Engines |
| 7 | Bundle und Archiv | keine Originalwrites | Link-Abbruch | Restore | Manifest |
| 8 | Vertrag 1.0.0 | Studio 0.6.0 | Overlay 1 | Website 0.6.0 | Lockfile |
| 9 | design/ | Hülle | Case-Editor | Galerie/Home | Systemseite |
| 10 | Designrichtlinien | Studio-Vertrag | FELDER | README | Abnahme |
| 11 | DE | Menü, Status | Versionshilfe | DE/EN offen | Review-Anleitung |
| 12 | Spiegel | QA-Skill | Studio-Skill | Feldmatrix | Drift-Test |
| 13 | Provenienz | keine neue Bibliothek | Node-Kern | Bestandsmedien | SHA256SUMS |
| 14 | HOLD | Rechte lesend | kein Rollenwrite | keine Importfunktion | keine privaten Originale |
| 15 | nur Projekt | Loopback | .local | getrennte Vorschau | ZIP privat |
| 16 | Graph offen | lesende Restbereiche | Basiswechsel offen | G50 offen | 0.7.0 |
| 17 | G47 | lokaler Pilot | Einzelsnapshot | keine Ownerwahl | Grenzen benannt |
| 18 | Changelog | Changelog | Changelog | Changelog | Changelog |
| 19 | 8 R04-Fälle | Reflow | Konflikt | sechs Builds | QA-Protokolle |
| 20 | AGENTS | README | Studio-Vertrag | Entscheidungsliste | PROJECT_STATE |
| 21 | fa2e42b, 4414d08 | 570498b | a2c5c25, ce11e1b | 276001f, ea1d54d | e6bd13e und lokale Übergabe |
| 22 | development | lokal | keine Cloud | keine Freigabe | Commit, ZIP und HOLD getrennt |

## Komponenten und Ausnahmen

- Die gemeinsame Gestaltungsgrundlage projiziert die Farbwerte aus system.css in den Studio-Vertrag. Exakte gemeinsame Rollen werden auf Abweichung geprüft. Farbflächen im Portfolio bleiben in identity.css und direction.css. Die Studio-Galerie unter Komponenten zeigt Formular, Status und deaktivierte Aktion. Die Übersicht setzt dieselben Rollen in Statusflächen und Listen ein. Die aktive Website-Bibliothek /system/ zeigt Fokusaktion und Variantenlinks.
- Die Studio-Hülle führt ab 68 rem eine kompakte Navigation, darunter einen Menüschalter. Die Arbeitsfläche verwendet eine gemeinsame Achse, optionale Formulare und bei knapper Breite fließende Spalten. Case und Serie nutzen dieselben Bild-IDs und Eingabekomponenten. Der Dialog schützt ungesicherte Arbeit. Testfälle und Anwendung liegen in tests/studio_browser.py und studio/app.mjs.
- Die bestehende asymmetrische Rift-Studie bleibt eine kreative Ausnahme mit 420 ms. Die Alternative ist die statische Darstellung bei Reduced Motion. Zuständig bleibt die SHAYE-Gestaltung. Die technische Sichtprüfung liegt in visual.json und studies.json, die endgültige Wahl bleibt offen. Der Studio-Farbwechsel erfolgt sofort. Die Schattenrückmeldung nutzt maximal 150 ms.
