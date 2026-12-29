from pathlib import Path
texts={
'PROJECT_STATE.md':('SHAYE 0.9.1 · ODA R03 · HOLD','**ODA R03 · 29.12.2026.** E ist verbindlich. Der lokale Release-Einstieg erzeugt mit dem expliziten Testprofil eine statische E-Ausgabe. Der Standardaufruf bleibt gesperrt. [Technische Abnahmegrenzen](docs/RELEASE-0.9.1.md) · [Gestaltung](docs/CREATIVE_DIRECTION.md) · [Persönliche Entscheidungen](docs/ENTSCHEIDUNGEN.md)'),
'ARCHITECTURE.md':('Architektur und Pflege (SHAYE 0.9.1)','**ODA R03.** scripts/release.mjs ist der Einstieg für den gesperrten Normalbetrieb und die isolierte Testprojektion. scripts/release_e.py bindet die geprüfte Ausgabe an ein Manifest neben dem statischen Baum. variants/references.py prüft die finalen Dokumente auf doppelte IDs und lokale sowie seitenübergreifende Sprungmarken. Die öffentliche Ausführung bleibt gesperrt.'),
'ROADMAP.md':(None,'**ODA R03.** Die technische Entwicklung konzentriert sich auf die statische E-Ausgabe. Für den realen Betrieb folgen gesonderte Rechte-, Geräte-, Metadaten- und Hostingprüfungen. Die persönlichen Entscheidungen stehen unter [Entscheidungen](docs/ENTSCHEIDUNGEN.md).'),
'CHANGELOG.md':(None,'''## 0.9.1 · ODA R03 · 29.12.2026

- Regulärer Release-Einstieg mit isolierter E-Testprojektion und Manifest. Der öffentliche Export bleibt gesperrt.
- Finalen Dokumentbestand auf doppelte IDs und kodierte Sprungmarken prüfen.
- Lokale Ersatzschrift der Wortmarke metrisch anpassen und experimentelle Rift-Achsen kennzeichnen.
- Eigenständiger Testvertrag für R03. Frühere Quittungen gelten für ihre jeweiligen Quellen.'''),
'README.md':(None,'**V0.9.1 · E · HOLD.** Für den lokalen statischen Test mit der vorhandenen Fixture und installierten Abhängigkeiten npm run release -- --synthetic ausführen. Die Ausgabe liegt in einem neuen privaten Testordner. [Vertrag und Prüfungen](docs/RELEASE-0.9.1.md).'),
'docs/ENTSCHEIDUNGEN.md':(None,'''## ODA R03 · Persönliche Entscheidungen

Im privaten Vergleich unter /system/#vergleich bleiben die Satz- und Headerproben verfügbar. Offen sind die Kurzform N05A, die Header-Regel nach Seitentyp, die selektive Verwendung von Versalien und die vier Motive der Startseite. Für eine größere Profilansicht kann der Eigentümer eine höher aufgelöste Vorlage des identischen Motivs bereitstellen. Die technische Qualifikation begründet keine Rechtefreigabe.''')}
for path,(title,body) in texts.items():
 p=Path(path)
 first,rest=p.read_text().split('\n\n',1)
 if title:first='# '+title
 p.write_text(first+'\n\n'+body+'\n\n'+rest)
p=Path('docs/CREATIVE_DIRECTION.md')
s=p.read_text().replace('ODA R02','ODA R03').replace('Version 0.9.0','Version 0.9.1').replace('Für neue Schnitte und auffällige Kombinationen sind eigene Satzproben nötig.', '''Für neue Schnitte und auffällige Kombinationen sind eigene Satzproben nötig. Der Rift-Tester kennzeichnet die experimentellen Achsen. Die Standardwerte der drei Dateien und die geprüften E-Proben bleiben erhalten. Bei gleichzeitig maximalen Achsen können Buchstaben und Zeilen ineinanderlaufen. Die Ligaturen fi, fl, ffi und ffl sind in den Schriften definiert.

Die Wortmarke nutzt ausschließlich während des Ladevorgangs oder bei fehlender Schrift eine metrisch angepasste lokale Arial-Ersatzschrift, sofern verfügbar. Die Breite der Wortmarke bei 100 px beträgt 307.3 px in SE Rift und 331.6 px in Arial. Daraus folgt size-adjust 92.7 %. Der Wert gilt für die Wortmarke im Ruhezustand. Der tatsächlich verwendete Displayfont bleibt vorgeladen. Sichtbarer Text und der Übergang per swap bleiben erhalten.''')
p.write_text(s)
Path('docs/RELEASE-0.9.1.md').write_text('''# SHAYE 0.9.1 · Technischer Releasevertrag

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
''')
p=Path('README.md')
s=p.read_text().replace('# SHAYE 0.9.0 · Release Candidate · HOLD','# SHAYE 0.9.1 · Technical Finalization · HOLD')
p.write_text(s)
