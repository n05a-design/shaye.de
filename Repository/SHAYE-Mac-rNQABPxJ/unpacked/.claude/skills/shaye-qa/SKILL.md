---
name: shaye-qa
description: Bei Tests, Fehlerbehebung, Review-Paketen, Browser-/Accessibility-/Performance-Prüfung und Release-Gates anwenden.
---

# shaye-qa

Lies aktuelle Findings, QA, `docs/DESIGN_RICHTLINIEN.md`, `docs/STUDIO_ARCHITECTURE.md` bei Datenänderungen und den vorhandenen Testvertrag. Reproduziere Defekt vor Fix, erhalte Baseline und ergänze gezielte Negativtests. Trenne tatsächlich ausgeführte Prüfungen von Protokollen; synthetische Fixture, private Originale, echte Geräte und öffentliche Produktion sind unterschiedliche Ebenen. Prüfe Hashes, Testabdeckung, Schutzpfade und Publish-HOLD. Keine künstlichen Testzahlen und kein blanket PASS. Bereinigtes ausführbares Review-Paket mit Skill-/Vertragsdateien, Quellcode, Tests und Manifest; keine privaten Rohdaten.

Pflichtfälle müssen tatsächlich laufen: Skip, fehlender Runner oder Nullabdeckung sind NOT_RUN/BLOCKED, nicht PASS. Dokumentiere erwartete und ausgeführte Fälle getrennt; Fokus-Sichtbarkeit am Scrollende als gezielten Browserfall prüfen.

Graphabsicherung mit npm run graph und Fallzahlen mit tests/evidence07.py prüfen. Die Labormessung und ihre Aussagegrenzen stehen in docs/QUALITY-0.7.0.md.

Zum bisherigen Graphen tests/distribution08.py und tests/routes08.py ausführen. Pflichtfallvertrag, Rohdaten und Laufbindung mit tests/evidence07.py und tests/receipt08.py auch unter -O prüfen.

Prüfe tests/negative09.py, tests/rollout09.py und die HTTP-Bytebindung im receipt08-Gate. Ein neu berechneter Digest ersetzt keinen realen Lauf.

R10 mit tests/codec10.py und tests/synthetic10.py prüfen. Transportdiagnose bei blockierter Wiedergabe nie als RC0-Abnahme werten.

Delta R10 · Vor Fortsetzung docs/DELTA-R10.md und den Nachtrag in docs/ENTSCHEIDUNGEN.md beachten. HOLD bleibt aktiv.
