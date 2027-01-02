---
name: shaye-studio
description: Bei Content-Modellen, Redaktion, Import/Export, lokalen Editoren, Datenintegrität, Speicherung, Vorschau und Rechteanzeige anwenden.
---

# shaye-studio

Lies `docs/STUDIO_ARCHITECTURE.md`, `ARCHITECTURE.md`, vorhandene Schema- und Datenverträge und die aktuelle Entscheidungsliste. Fachlogik getrennt von Foundation und Komposition. Bestehendes `validateCatalog()` und stabile IDs verwenden. Änderung über isolierten Draft, Revisionskonflikt, vollständige Validierung, expliziten Save und Recovery. Keine beliebigen Pfade oder direkten Schreibzugriffe auf Originale/Assets/Rights/Publication. Pflegematrix und Feldabdeckung mitziehen. Teste Roundtrip, Konflikt, ungültige Daten, Readonly, Recovery und tatsächliche Preview. HOLD unverändert.

Die Feldzuordnung steht in docs/FELDER.md. Entwurf v1 umfasst Modulschlüssel, Reihenfolge, Bildauswahl, Text, Serienbeschriftung, Home-Auswahl und optionale Journal-Kapitel pro Beitrag und Bild-ID. Alte Ketten unverändert lesen. Vor Basiswechsel pin und backup ausführen. Vergleich und Übernahme nur explizit in eine neue Generation. Prüfe Feldpfade, Bytebudget, eigene Quittung und Vorschauabbruch. Bei Vertragsänderungen Roundtrip und Migrationsweg prüfen.

Bei Datenänderungen Feldabdeckung, Entwurfsschema, Skill-Verweise, Recovery- und Roundtrip-Prüfung gemeinsam nachführen; unabhängige fachliche und Veröffentlichungsfreigabe beibehalten.

Vor jeder Übernahme alte Schlüssel, gültige Konfliktpfade und eindeutige Modulziele prüfen. Staging und Quittung nach docs/STUDIO_ARCHITECTURE.md testen.

Weder Studio-Dateien noch Drafts, Generationen oder private Vorschauverzeichnisse gehören in die Astro-Projektion. Nur isolierte Fixtures im CI-Test verwenden.

Nutzerrevisionen und Editorvorschauen bleiben außerhalb der RC-Projektion. Owner-Entwürfe sind keine Studio-Speicheraufträge.

Gruppierte Owner-Entwürfe gemäß docs/RELEASE-0.9.0.md nur im lokalen Owner Center verwenden. Keine Entscheidung in Studio oder Rechte importieren.

Delta R10 · Vor Fortsetzung docs/DELTA-R10.md und den Nachtrag in docs/ENTSCHEIDUNGEN.md beachten. HOLD bleibt aktiv.

Gerätewechsel und Sperre gemäß docs/GIT-STRATEGIE.md und docs/STUDIO_ARCHITECTURE.md. Basis 0 und Testketten belegen keine vollständige Wiederherstellung.

KI-gestütztes Living Portfolio · Agent und Studio sind gleichwertige Aufnahmewege. Beachte docs/REDAKTION.md bei direkten Quelländerungen, insbesondere Generation, Basisvergleich und erneutes Öffnen. Keine parallele Datenhaltung. Bestehende Funktionen erhalten und neue nur bei belegtem Nutzen ergänzen.

Die Designstudien nach docs/DESIGNSTUDIEN.md lesen denselben gebauten Stand. Über variants/verify.py Entwurf und Revision lesend vergleichen. Bewertungsnotizen niemals als Draft, Rechteentscheidung oder Freigabe importieren.

Die Trägerwahl in Media.astro gehört zur Präsentation. Ein Bildwechsel erfordert Sichtprüfung der Verwendung und des Dialogs. Keine Trägerangaben in Draft v1 injizieren. Studio-Preview und alle drei Builds separat prüfen. Siehe docs/DESIGNSTUDIEN.md.

PA2 gemäß docs/DESIGNSTUDIEN.md. Intake-Identität bei jedem Laden und vor dem Vorschauwechsel prüfen. Mutationen nur synthetisch testen.

RC1-Pflegegrenzen gemäß SHAYE_BEDIENUNG_UND_WARTUNG.md. Quellregistrierung, Draft und statische Ausgabe trennen. tests/maintenance.mjs und tests/intake_studio10.py betreffen unterschiedliche Ebenen.

Audit III · Für die Portfolio-Vorschau heißen Modus 1 und 0 Standard und Vollbild. Lightbox, Bedienung und Case-Module separat erhalten. Keine Änderung am Content Desk.

Content Completion (31.12.2026) · Neue Inhalte nutzen ausschließlich die bestehenden Website-Intake-, Inhalts- und Medienverträge gemäß `docs/CONTENT_COMPLETION.md`. Das separate `SHAYE Content Desk V2.5.2` (`docs/CONTENT_DESK.md`, `foundation_bridge.py` / `verify_intake.py` / `verify_host.py`, `168/168` synthetisch, `0/6` Praxisabnahme) bleibt unverändert. Veröffentlichung `HOLD`.
