# SHAYE – Dokumenten- und Skill-Pflege

Für 0.9.0 führen ENTSCHEIDUNGEN die Owner-Antworten, HOSTS die ungeklärten Fähigkeiten, RELEASE die Grenzen und FINDINGS die Statuswerte. ABNAHME trennt Altnachweise und neue Läufe.
Glide-Prinzip: ein Thema, eine führende Quelle. Übernehmen ohne bestehende Nachweise zu löschen. Abweichungen zwischen alten Berichten und aktuellen Statusdateien als zeitlichen Stand kennzeichnen; keine zweite Statuswahrheit.

| Thema | Führende Quelle (bestehende Namen konsolidieren) | Auswirkungen prüfen |
|---|---|---|
| Agentenregeln | AGENTS.md, verlinkt auf diese Dokumente | beide Skillpfade, README |
| Architektur | ARCHITECTURE.md | Schemata, ADR, Studio-Vertrag, Tests |
| Gestaltung | docs/DESIGN_RICHTLINIEN.md | kanonische Rollenquelle, CSS-Generator, /system/, Studio-Galerie, Skill |
| Content/Daten | bestehender Schema-/Content-Vertrag | Feldabdeckung, Editoren, Import, Migration, Tests, Skill |
| Planung | ROADMAP.md | tatsächlicher Restumfang und Meilenstein |
| Entscheidungen | docs/ENTSCHEIDUNGEN.md | Routen/Rechte/Art Direction; bestätigte vs vorgeschlagene Angaben |
| Status/Übergabe | PROJECT_STATE.md | Branch, Commit, nächster Auftrag, Prüfgrenzen; auf QA und Findings verweisen |
| QA | aktuelle Abnahme + eindeutige Findings-Matrix | tatsächliche Toolchain, Testprotokoll, PASS/PARTIAL/DEFERRED |
| Lizenz | LICENSING.md / THIRD_PARTY_NOTICES.md | Nutzungsrechte pro Asset/Use, keine automatische globale Lizenzänderung |
| Änderungen | CHANGELOG.md | Versionsstände von Website, Studio, Schema, Rollenvertrag getrennt nach Bedarf |

Versionierte Nachweise und Originalmaterial nicht eigenmächtig löschen. Rohberichte/Medien/Screenshots privat; Review-ZIP nur über expliziten bereinigten Export. Keine Pflicht zur OneDrive-Synchronisation, öffentlichen Pushs oder automatischen Releases. Bei widersprüchlichen Dokumenten maßgeblichen Stand und Entscheidung nennen. Skill-Dateien sind dünne Einstiege und sollen wortgleich in `.agents/skills` und `.claude/skills` vorliegen; keine unabhängigen Kopien der Designregeln.

## Pflege der Glide-Referenz
`docs/glide_sources.json` führt Commit, System-/Komponentenstand und Blob-IDs; `docs/GLIDE_TRANSFER.csv` führt die Web-Adaption. Beim Pin-Wechsel betroffene Designrichtlinien, Skill-Spiegel, Testverträge und Release-/QA-Grenzen im selben fachlichen Schnitt aktualisieren. Nicht die historischen Review-Dateien umschreiben. Der maschinenlesbare Quellencheck `tests/verify_glide_governance.py` prüft die Registerstruktur, die vier Spiegel und optional die tatsächlichen Git-Blob-IDs in einer lokalen Glide-Kopie. Ein Struktur-PASS ist kein Upstream-Laufzeitnachweis.

Für 0.7.0 führt GRAPH-0.7.0.md die synthetischen Grenzen und URL-Kandidaten, QUALITY-0.7.0.md die Messmethode und manuellen Prüfschritte. Befunde in FINDINGS-0.7.0.csv mit unveränderten Alt-IDs weiterführen.

0.8.0 ergänzt INFRA-0.8.0.md, OWNER-0.8.0.md, GATES-0.8.0.md und FINDINGS-0.8.0.csv. Die Testplanung in tests/evidence_contract_070.json bleibt getrennt von tatsächlichen Läufen. Änderungen an Prüfidentitäten oder Freigabehashes fachlich prüfen und versionieren.
