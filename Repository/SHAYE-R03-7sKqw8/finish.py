exec((__import__('pathlib').Path(__import__('os').environ['R'])/'report.py').read_text())
runtime=dict(node=subprocess.check_output(['node','-v'],text=True).strip(),npm=subprocess.check_output(['npm','-v'],text=True).strip(),python=sys.version.split()[0],platform=sys.platform,engines={k:(w/(k+'.log')).read_text().splitlines()[0] for k in ('chromium','firefox','webkit')},lock_sha256=sha(Path('package-lock.json')),requirements_sha256=sha(Path('requirements.txt')))
for path in ('requirements.txt','package-lock.json','package.json','scripts/release_e.py','scripts/release.mjs','scripts/synthetic10.py','tests/synthetic10.py','variants/references.py','variants/build.py','variants/E.css','tests/projection-oda03.json'):
 assert sha(Path(path))==sha(d/'Fixture'/path)==sha(w/'trial'/path)
bound=dict(base=base,tested_source=tested,head=head,branch=git('branch','--show-current'),generation_sha256=sha(gen),renderer_sha256=sha(Path('variants/build.py')),pin_sha256=sha(pin),previous_pin_sha256=sha(Path('tests/projection-oda02.json')),manifest_sha256=sha(d/'SYNTHETIC_MANIFEST.json'),synthetic_run=load(run/'receipt10.json')['run'],matrix_run=matrix['run_id'],baseline_bundle_sha256=sha(w/'base.bundle'),runtime=runtime,qa_runner_hashes={p.relative_to(d).as_posix():sha(p) for p in sorted(d.rglob('*')) if p.suffix in ('.py','.mjs')},commits=git('log','--format=%H %s',base+'..HEAD').splitlines())
(d/'Stand.json').write_text(json.dumps(bound,indent=2,ensure_ascii=False))
(d/'Entscheidungen.md').write_text("""# Persönliche Entscheidungen · SHAYE E

1. **Index** · N05A als Kurzform bestätigen oder die Langform wählen. Zielseite und zugänglicher Name führen N05A Type Foundry.
2. **Header** · Text für Übersicht und Journal, Bildbühne für geeignete Details und Typografie für die Foundry bestätigen oder eine einheitliche Regel wählen.
3. **Versalien** · Gemischten Satz beibehalten oder kurze plakatartige Titel gezielt in Versalien setzen.
4. **Startseite** · Streetart, Architektur, Landschaft und Oase als Folge bestätigen oder die Auswahl ändern.
5. **Profil** · Vollständige Darstellung der 800 × 400 px großen Vorlage akzeptieren oder ein höher aufgelöstes Original desselben Motivs bereitstellen.

[Privater Satz- und Headervergleich](http://127.0.0.1:4330/system/#vergleich) · [Bildvergleiche](Vergleich.html)
""")
(d/'ABNAHME.md').write_text(f"""# SHAYE 0.9.1 · Technische Abnahme R03

**20 PASS und 9 PARTIAL. Produktion HOLD.** Die [Einzelabnahme](Einzelabnahme.csv) führt die 29 Originalkriterien mit Prüfbereich, Code, Befehl, Exit, Ergebnis und offenem Punkt. [Bildvergleiche](Vergleich.html) · [Entscheidungen](Entscheidungen.md) · [Gestaltung](CREATIVE_DIRECTION.md) · [Releasevertrag](RELEASE-0.9.1.md)

## Herkunft und Sicherung

Der aktive Checkout auf development begann bei {base}. Das Bundle wurde in eine separate Arbeitskopie geklont und mit Git fsck geprüft. Alle sechs R03-Dateihashes und die 307 Einträge des R02-Manifests wurden geprüft. Der Patch lässt sich auf die gesicherte Basis anwenden. Die bisherige Generation bleibt separat erhalten.

- Quellstand {tested}
- Dokumentation {head}
- Generation {sha(gen)}
- Testvertrag {sha(pin)}
- Synthetischer Lauf {bound['synthetic_run']}
- Chromium-E-Lauf {matrix['run_id']}

Stand.json enthält die Laufzeitversionen und Skripthashes. Der letzte Commit betrifft nur die Dokumentation. Der Arbeitsbaum war sauber. Keine Veröffentlichung, keine Rechte- oder Lizenzänderung.

## Statische Ausgabe

Der reguläre Einstieg npm run release -- --synthetic führt die fest gebundene Testprojektion über scripts/release_e.py und scripts/synthetic10.py. Der Test prüft 52 Eingänge und 366 Einzelverwendungen vor dem Bau. Zwei unabhängige Astro-Builds durchlaufen dieselbe E-Komposition wie die Vorschau. Die Ausgabe muss 27 Dateien und 296 Verweise exakt treffen. Das Manifest liegt neben dem statischen Baum.

Die 18 HTML-Dokumente sind einzeln aufrufbar. Die Prüfung umfasst 162 HTTP-Browserfälle mit und ohne JavaScript, 453 Manipulationsfälle und acht abgewiesene Quittungsänderungen. Ein zusätzlicher Direktabruf prüfte jede index.html, sechs 404-Antworten und einen 206-Videoausschnitt. Der separate Vergleich unter einem gewöhnlichen lokalen HTTP-Server bestätigte Titel, DOM, Styles und 36 pixelgleiche Chromium-Aufnahmen. Er verwendet dieselben synthetischen Inhalte in beiden Durchläufen. QA/views3.log enthält die PNG-Hashes. Der erste Bildvergleich lief vor Abschluss des Renderns auseinander. Der erfolgreiche Lauf wartete auf Schriftbereitschaft, Bilddekodierung und zwei Animationsframes.

Die separate Installation per npm ci --offline erzeugte identische Dateihashes. Der erste Aufruf ohne Inhaltsordner in dieser Kopie endete mit Exit 1. Mit SHAYE_CONTENT_DIR=fixture/content ergibt sich die erwartete Sperre mit Exit 2. Der eigentliche Projektaufruf npm run release sperrt ebenfalls mit Exit 2. Der Adapter akzeptiert ausschließlich das Testprofil. Die Anbindung eines autorisierten realen Snapshots und die gesonderte Freigabe bleiben für den späteren Betrieb erforderlich. Die Fixture nutzt portfolio.invalid und Disallow: /. Die private Vorschau nutzt preview.invalid und noindex. Origin, Canonical, OG, Sitemap, robots, Redirects, Fehlerseiten, MIME, Range, Cache und Sicherheitsheader am tatsächlichen Host stehen aus.

## Referenzen

Das mitgelieferte Skript reproduzierte in R02 die Annahme eines fehlenden lokalen Ziels und einer doppelten ID. Der gemeinsame Prüfer in variants/references.py kontrolliert jetzt alle endgültigen HTML-Dokumente. Die Regression akzeptiert den gültigen kodierten Sprung und verweigert fehlende lokale, seitenübergreifende, kodierte und absolute Ziele sowie doppelte IDs, interne Verweise und zusätzliche Schriftdateien. Ein erster Test erwartete für den internen Link eine andere Fehlerbezeichnung. Der alte Export scheiterte nach Änderung des Fallbacks korrekt am neuen Pin.

Die fünf Galeriefälle liefen erneut. Alle 109 privaten Projektziele waren in zwölf Projekten mit und ohne JavaScript erreichbar. 60 wiederholte Tafeln bleiben über Aliase erreichbar. 49 Zusatztafeln bleiben in den Galerien. Die private E-Vorschau lieferte 51 HTML-Seiten, 610 Ressourcen und sieben geprüfte Video-Range-Antworten.

## Schrift und Ladeverhalten

Die drei Rift-Dateien stimmen mit dem Fontregister überein. 108 Browserproben mit sieben Texten decken Standardwerte, Extremkombinationen und repräsentative E-Rollen ab. Die Schriftdateien definieren fi, fl, ffi und ffl über GSUB. Die Browserbreiten ändern sich beim Abschalten der Ligaturen. Bei maximalen Kombinationen überlagern sich dagegen sichtbare Buchstaben und Zeilen. Der Tester kennzeichnet diese Möglichkeiten als experimentell. Tastatur und Touch setzen die Ausgangswerte zurück. Die Proben sind keine pauschale Garantie für beliebige Textfolgen.

Die Wortmarke nutzt einen lokalen Arial-Fallback mit size-adjust 92.7 %. Der erste Versuch wurde durch die CSS-Kurzschreibweise überschrieben. Die korrigierte Fassung bindet den Fallback über --rift-word ein. Bei 100 ms Latenz und 500000 Byte/s blieb die gemessene Breite in beiden Themes bei 324 px mobil und 1195 px am Desktop. Zuvor wechselte sie von 349 auf 324 px beziehungsweise von 1289 auf 1195 px. Chromium-CLS sank in den langsamen Läufen von 0.00223 auf 0 und von 0.0166 auf 0.00044. Das sind Einzelmessungen in der lokalen Umgebung.

16 Vorher- und 16 Nachherläufe enthalten Kaltstart, erneuten Aufruf, langsame und ausgefallene Fonts. Der private Film enthält 397 Frames bei 25 fps. 108 zusätzliche Einzelmessungen haben bis zu 1.081 s Abstand. Der erste Aufnahmelauf scheiterte vor dem ersten darstellbaren Frame. Der Wiederholungslauf wartet auf das erste Element. Lesbarer Text und stabile Flächen bleiben das Ziel. Die Ersatzschrift ist im Fehlerfall weiterhin sichtbar.

## Regression und Grenzen

npm run check, npm run build und npm test bestanden. Die Basissuite ergab 234 Browserfälle und 65 Funktionsprüfungen. Die E-Prüfung umfasst 213 bytegebundene Chromium-Fälle und zusätzlich je 312 Ansichten in Chromium, Firefox und WebKit. Diese Abdeckung überlappt. Der NoJS-Lauf prüfte 51 Routen. Zwölf Interaktionskontexte deckten Menü, Slider, Dialog, Galerie und Tester ab. Drei gezielt ausgelöste Fehler lieferten jeweils Exit 1. Der WebKit-Nachweis zeigt bei 1920 px eine Differenz von 1/64 CSS-Pixel bei den Fototeasern. Die gerundeten Kanten stimmen überein.

Die persönlichen Entscheidungen betreffen A03, A05, A07 und A10. F03 bleibt durch die Profilquelle begrenzt. A06, F01 und N06 behalten die beschriebenen Schrift- und Ladegrenzen. A08 bleibt wegen der fehlenden realen Freigaben offen. Die Tests ersetzen keine Prüfung auf echten Geräten, mit Screenreadern oder am Produktionshost.
""")
(d/'START_HIER.md').write_text("""# SHAYE 0.9.1 · R03

ABNAHME.md, Einzelabnahme.csv, Entscheidungen.md und Vergleich.html führen durch das Review. Stand.json bindet den Quellstand und die Testläufe. SHA256SUMS.txt prüft die Paketdateien. QA enthält Protokolle, Messungen und die ergänzenden Testskripte. Die privaten Tests setzen den vollständigen lokalen Foundation-Checkout voraus.

## Ausführbare Fixture

In einer frischen Kopie von Fixture arbeiten. Die geprüfte Umgebung nutzt Node 26.15.1, npm 11.21.3 und Python 3.14.11. Das Lockfile und requirements.txt fixieren die Abhängigkeiten. Die fünf Mediendateien sind synthetisch. Die übrigen Projektkommandos in package.json benötigen den vollständigen Checkout.

    npm ci --no-audit --no-fund
    python3 -m venv .local/venv
    source .local/venv/bin/activate
    python -m pip install -r requirements.txt
    python -m playwright install chromium firefox webkit
    python -B variants/test_owner.py
    npm run release -- --synthetic
    python -B tests/release_graph.py <Ausgabepfad>
    python -B tests/owner_distribution.py
    python -B grants.py
    python -B tests/receipt10.py ../QA/Beleg
    python -B tests/synthetic10.py
    SHAYE_CONTENT_DIR=fixture/content npm run release

Der letzte Aufruf muss mit Exit 2 sperren. Der synthetische Export gibt den Pfad zum statischen Baum in der letzten Zeile aus. Den Pfad für den Graphentest verwenden. Für den Bildvergleich R auf einen neuen leeren Ordner und SHAYE_FIXTURE_SITE auf den Ausgabepfad setzen. Dann einmal python -B release_views.py ausführen. Für wiederholte Tests eine frische Kopie verwenden. Keine produktive Auslieferung.
""")
for name in ['ABNAHME.md','Einzelabnahme.csv','Entscheidungen.md','Stand.json','CREATIVE_DIRECTION.md','RELEASE-0.9.1.md']:
 copy(d/name,w/name)
copy(d/'SYNTHETIC_MANIFEST.json',w/'SYNTHETIC_MANIFEST.json')
for f in (d,w):
 html=BeautifulSoup((f/'Vergleich.html').read_text(),'html.parser')
 assert all((f/x['src']).is_file() for x in html.select('img'))
for file in d.rglob('*'):
 if file.is_file() and file.suffix not in ('.jpg','.png','.woff2','.webp','.webm'):
  assert not re.search(rb'/Users/|/home/|/Volumes/|github_pat_|ghp_|-----BEGIN [A-Z ]*PRIVATE KEY',file.read_bytes()),file
 if file.suffix in ('.woff2','.webp','.webm'):assert file.is_relative_to(d/'Fixture/fixture/public/media')
 assert not file.is_symlink() and not any(x in ('.local','.git','node_modules','dist','__pycache__','.DS_Store') for x in file.relative_to(d).parts)
def archive(name,files):
 dest=w/name
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for key,f in files.items():z.write(f,key)
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None and len(z.namelist())==len(files)
  assert all(digest(z.read(n))==sha(f) for n,f in files.items())
 print(name,len(files),dest.stat().st_size,sha(dest))
 return sha(dest)+'  '+name+'\n'
files={f.relative_to(d).as_posix():f for f in sorted(d.rglob('*')) if f.is_file() and f.name!='SHA256SUMS.txt'}
(d/'SHA256SUMS.txt').write_text(''.join(f'{sha(f)}  {k}\n' for k,f in files.items()))
files['SHA256SUMS.txt']=d/'SHA256SUMS.txt'
s=archive('SHAYE-0.9.1-R03-Review.zip',files)
s+=archive('SHAYE-0.9.1-E-SYNTHETIC_ONLY.zip',{name:site/name for name in manifest['outputs']})
(w/'SHA256SUMS.txt').write_text(s)
