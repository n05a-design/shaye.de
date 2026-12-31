# SHAYE – Dokumenten- und Skill-Pflege

**V0.9.4.** Der neue Vertrag führt die Ausgabepfade, Indexierung und Freigabe. Die Abnahmedaten bleiben lokal. [Releasevertrag](RELEASE-0.9.4.md)

**V0.9.3.** Der neue Vertrag führt die Ausgabepfade. Persönliche Entscheidungen bleiben im privaten Register. [Releasevertrag](RELEASE-0.9.3.md)

**V0.9.2.** Den aktuellen Releasevertrag führt [RELEASE-0.9.2](RELEASE-0.9.2.md). Die [Anleitung](../SHAYE_BEDIENUNG_UND_WARTUNG.md) beschreibt den Betrieb. Die [Hostinggrenzen](../DEPLOYMENT.md) führen spätere Übertragung und Rücknahme.

**ODA-01.** Gestaltung und Bedienung führt [Creative Direction](CREATIVE_DIRECTION.md). Der private Abnahmebericht enthält die aktuelle Laufbindung und die persönlichen Entscheidungsvarianten.

PA2 führt GHA01–08 und PA01–17 in der privaten Laufakte weiter. [Studien](DESIGNSTUDIEN.md#pa2) führen die Bedienung. Die alte Referenz und PA1-R4 unverändert aufbewahren. Quittungen an Runner, Quelle, Generation und tatsächliche Laufzeit binden.

Für PA1 führt [DESIGNSTUDIEN.md](DESIGNSTUDIEN.md#pa1) die Nachweiskette. Die 17 ursprünglichen Befund-IDs bleiben im privaten Revisionsregister erhalten. Die Nummern der Arbeitspakete sind keine Umnummerierung der Befunde. Den Hash des finalen Dokumentationscommits erst im externen Manifest verankern. Interne Dateilinks und Bildziele vor Übergabe im ZIP auflösen.

Für 0.9.0 führen ENTSCHEIDUNGEN die Owner-Antworten, HOSTS die ungeklärten Fähigkeiten, RELEASE die Grenzen und FINDINGS die Statuswerte. ABNAHME trennt Altnachweise und neue Läufe.
Glide-Prinzip: ein Thema, eine führende Quelle. Übernehmen ohne bestehende Nachweise zu löschen. Abweichungen zwischen alten Berichten und aktuellen Statusdateien als zeitlichen Stand kennzeichnen; keine zweite Statuswahrheit.

| Thema | Führende Quelle (bestehende Namen konsolidieren) | Auswirkungen prüfen |
|---|---|---|
| Private Gestaltungsstudien | DESIGNSTUDIEN.md | DESIGN_RICHTLINIEN, ARCHITECTURE, ROADMAP, PROJECT_STATE, Variantenprüfungen und vier Skill-Paare |
| Performance & Build-Qualifikation | PERFORMANCE_VERTRAG.md | tests/perf_budgets.json, tests/test_perf_budget.py, tests/perf_qualify.py, ARCHITECTURE, PROJECT_STATE, shaye-qa |
| Content Completion & Intake-Schnittstellen | CONTENT_COMPLETION.md | content/*.json, .local/catalog.json, CONTENT_DESK.md, REDAKTION, FELDER, ROADMAP, PROJECT_STATE, shaye-studio |
| SHAYE Content Desk (V2.5.2) | CONTENT_DESK.md | CONTENT_COMPLETION.md, AGENTS.md, ARCHITECTURE.md, ROADMAP.md, PROJECT_STATE.md, SHAYE_BEDIENUNG_UND_WARTUNG.md, shaye-studio, shaye-governance |
| Redaktion mit Agent oder Studio | REDAKTION.md | ARBEIT als optionale Vorlage, FELDER, STUDIO_ARCHITECTURE, README und beide Skillpfade |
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
