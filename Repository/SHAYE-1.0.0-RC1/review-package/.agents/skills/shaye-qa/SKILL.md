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

Gerätewechsel und Sperre gemäß docs/GIT-STRATEGIE.md und docs/STUDIO_ARCHITECTURE.md. Basis 0 und Testketten belegen keine vollständige Wiederherstellung.

KI-gestütztes Living Portfolio · Prüfe für die Aufnahme nach docs/REDAKTION.md den Weg vom Werk zu Profil und Kontakt, Bildfolge und erreichbare Rückwege. Bei Basisänderungen Studio-Kompatibilität, Revisionen, Vorschau und Ausschluss gesperrter Inhalte in der Ausgabe nachweisen. Schreibtests isolieren.

Für Navigation, Projektwege und Bildansichten zusätzlich tests/website_wx.py gegen die private Vorschau auf 4328 ausführen. Vergleichsbedingungen in docs/WEBSITE-WX.md.

Für D und E die Matrix aus docs/DESIGNSTUDIEN.md ausführen. Vollständige Routen, Medienbytes, sichtbare Bildflächen, Zoom, Fokus, beide Farbschemata und den lokalen Präferenzexport prüfen. Historische Quittungen nur gegen ihre eigene Laufumgebung werten.

Für PA1 zusätzlich variants/plates.py und variants/conformity.py ausführen. Variantenübergreifend echte Bildflächen, Negativkontrollen, Lab-Zustände, Zielseite, Fragment, Fokus, Zurück und Farbschalter prüfen. Bei Übernahme alter Bilder die Gültigkeit je Route belegen. Prüfstände getrennt archivieren. Siehe docs/DESIGNSTUDIEN.md.

PA2 gemäß docs/DESIGNSTUDIEN.md. variants/qualify.py an sauberem Commit ausführen. Neue vollständige Aufnahmen mit der ausgelieferten Generation abgleichen. WebKit getrennt von Safari werten.
