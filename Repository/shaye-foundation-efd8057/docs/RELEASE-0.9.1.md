# SHAYE 0.9.1 · Technischer Releasevertrag

**HOLD.** npm run release prüft die bestehende Publikationsrichtlinie. Ohne Freigaben endet der Aufruf mit Exit 2. Selbst eine positive Richtlinienprüfung kann keine reale Ausgabe auslösen. Es fehlt die separate Autorisierung für die echte Projektion und deren Zielhost.

## Lokale Testausgabe

Node 26, Python mit requirements.txt und die per Lockfile installierten Projektabhängigkeiten verwenden. Eine synthetische Fixture muss im Projekt vorliegen. npm run release -- --synthetic nutzt ausschließlich die geprüfte Fixture und den festen Testvertrag tests/projection-oda03.json. Der Test akzeptiert keine alternativen Kataloge, Freigaben, Zielpfade oder Origins. Die Inhalte bleiben unter .local in einem neuen isolierten Arbeitsverzeichnis. Der letzte Ausgabepfad zeigt auf b/dist. Das Manifest liegt daneben.

Der Ablauf prüft die Nutzungen und Eingabehashes vor dem Rendern. Astro erzeugt eigenständige HTML-Seiten und lokale Ressourcen. variants/build.py komponiert E in beiden isolierten Builds. Der endgültige Graph prüft IDs, Sprünge, Routenumfang, Metadaten, Medien und Verweise. Die Ausgabe muss dem festgelegten Vertrag bytegenau entsprechen. Die Testfreigaben gelten nur für diesen synthetischen Bestand.

| Prüfung | Befehl |
|---|---|
| Galerie | python -B variants/test_owner.py |
| Statische E-Ausgabe | npm run release -- --synthetic |
| Anker und Ausschlüsse | python -B tests/release_graph.py mit dem ausgegebenen Pfad |
| HTTP und Manipulationsfälle | python -B tests/synthetic10.py |
| Quittung | python -B tests/receipt10.py mit dem Nachweisordner des HTTP-Tests |
| Transportprofil | python -B tests/negative09.py |
| Sperre | npm run release |

Der Testvertrag R02 und das frühere Transportprofil bleiben eigenständig. Die R03-Projektion nutzt 18 Routen. Private Motive, Lab, System und interne Studien bleiben außerhalb dieser Ausgabe. Das Projektionsmodul liefert die Origin für Canonical, OG und Sitemap. Der Test verwendet portfolio.invalid sowie Disallow: /. Die private Vorschau behält preview.invalid und noindex.

## Freigabeschritte

Ein späterer autorisierter Export erfordert einen geprüften Snapshot mit Einzelrechten, eindeutigem Auftrag und gebundenen Ausgabehashes. Vor dem Transfer Host, Origin, robots, Sitemap, Weiterleitungen, Fehlerseiten, MIME, Range, Cache und Sicherheitsheader prüfen. Die Auslieferung umfasst ausschließlich die freigegebenen statischen Dateien. Astro, Node, Python und Playwright dienen dem lokalen Bau und der Prüfung. Die Website benötigt auf dem Server keine Anwendungslaufzeit. Der Testordner und die private Vorschau sind für die Veröffentlichung gesperrt.
