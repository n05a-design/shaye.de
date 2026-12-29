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
