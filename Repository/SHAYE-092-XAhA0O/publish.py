exec((__import__('pathlib').Path(__import__('os').environ['R'])/'finish92.py').read_text())
copy(w/'private2-manifest.json',w/'PRIVATE-Manifest.json')
copy(d/'SYNTHETIC_MANIFEST.json',w/'SYNTHETIC_MANIFEST.json')
guide=d/'SHAYE_BEDIENUNG_UND_WARTUNG.md'
guide.write_text(guide.read_text().replace('/Users/shaye/Developer/shaye-foundation','~/Developer/shaye-foundation'))
names=['ABNAHME.md','Entscheidungen.md','Freigaben.md','START_HIER.md']
(d/'Entscheidungen.md').write_text("""# Offene persönliche Entscheidungen

Im privaten System unter http://127.0.0.1:4330/system/#vergleich sind die Originalkomponenten und die realen Schriften zu sehen. Die aktuelle Auswahl bleibt vorläufig.

1. **Index** · N05A bestätigen oder die Langform N05A Type Foundry verwenden.
2. **Header** · Text bei Übersichten und Journal, Bildbühne bei passenden Details und Schrift als Foundry-Motiv bestätigen.
3. **Satz** · Gemischte Schreibweise beibehalten oder Versalien gezielt für kurze plakatartige Titel verwenden.
4. **Startseite** · Streetart, Architektur, Landschaft und Oase bestätigen oder Reihenfolge und Motive ändern.
5. **Profil** · Den vollständigen Ausschnitt mit 800 × 400 px akzeptieren oder eine größere Originaldatei desselben Motivs bereitstellen.
""")
(d/'Freigaben.md').write_text("""# Rechte und Freigabegrenzen

**HOLD · 0 öffentliche Freigaben.** Die gemeinsame Eigentümererklärung wurde anhand ihrer Prüfsumme geprüft und mit den lokalen historischen Registerbelegen abgeglichen. Der Abgleich bestätigt den Bezug zur Erklärung für nachgewiesene frühere Eigenarbeiten. Einzelne Veröffentlichungsentscheidungen bleiben getrennt.

Die aktuelle Ableitung erfasst 29 historische Seiten und 265 Medienquellen. Darunter sind 256 Bildquellen, sieben Videos und zwei Schriftdateien. Von den Nutzungspositionen tragen 857 einen Verweis auf die Erklärung. Darunter sind 745 historische Eigenbestandspositionen, 65 Verwendungen an anderem Ort und 47 Webfont-Nutzungen mit separater Prüfung. Die 9294 Felder des privaten Snapshots sind technische Eingangsbindungen mit eigenem Umfang.

| Bereich | Offener Schritt |
|---|---|
| 17 Bilder ohne historische Zuordnung | Quelle, Eigenanteil, dargestellte Personen und Fremdrechte prüfen. Zwei Software-Screenshots gesondert bewerten. |
| Acht Schriftdateien ohne historische Zuordnung | Herkunft, Varianten und konkrete Webnutzung belegen. Die beiden zugeordneten Dateien ebenfalls für den vorgesehenen Webfont-Einsatz prüfen. |
| Sieben Downloadarchive | Gesperrt und ausgeschlossen. Eigene Freigabe für eine spätere Downloadnutzung erforderlich. |
| Geänderte und zusätzliche Inhalte | Aktuelle redaktionelle Aussagen, neue Einsatzorte, Software und Links je Verwendung prüfen. |
| Arbeitgeberarbeiten | Keine entsprechend markierten Fälle im aktuellen Katalog. Bei späterer Aufnahme Vertraulichkeit, Beitrag und Nutzungsgrundlage belegen. |
| Profil, Kontakt und Rechtstexte | Identität, Erreichbarkeit, zulässige Darstellung und endgültige Rechtstexte bestätigen. |
| Drittanbieter | Bibliotheken und gegebenenfalls erforderliche Hinweise anhand der konkreten Ausgabe prüfen. |
| Infrastruktur | Eigentümermaßnahmen aus A0, Hostfreigabe, Zielpfad, HTTPS und Rücknahme separat nachweisen. |

Das private Register enthält 60 Ausnahmegruppen. Der vollständige Zuordnungsbericht und die Quelldaten bleiben lokal. Vor einer späteren Freigabe müssen die Entscheidung, der endgültige Snapshot, die Verwendungen und die tatsächlich ausgelieferten Bytes zusammenpassen. Das Recht zur lokalen Prüfung umfasst keine öffentliche Bereitstellung.
""")
(d/'ABNAHME.md').write_text(f"""# SHAYE 0.9.2 · Real Static Distribution

**Private statische Website qualifiziert · Veröffentlichung HOLD.** Die [Einzelabnahme](Einzelabnahme.csv) führt 20 PASS und neun PARTIAL. Die [Phasenmatrix](V0.9.2-Status.csv) führt die 22 Abschnitte des neuen Auftrags. Die persönliche Sichtung, Rechte und der konkrete Produktionshost bleiben offen.

[Wartung](SHAYE_BEDIENUNG_UND_WARTUNG.md) · [Hosting](DEPLOYMENT.md) · [Vertrag](RELEASE-0.9.2.md) · [Entscheidungen](Entscheidungen.md) · [Freigaben](Freigaben.md)

## Ausgang und Wiederherstellung

Der dauerhafte Checkout stand auf 0121b87. Der getrennte Mac-Stand 2ebc80e war dessen direkter Nachfolger. Beide Git-Bundles wurden geprüft. Die vollständige lokale Sicherung enthielt 132327 Dateieinträge und Verweise. Beim Vergleich wich allein der binäre Git-Index ab. Die daraus gelesenen versionierten Einträge waren identisch. Git fsck und der separate Mac-Klon bestätigten beide Ausgangsstände. Die lokale Übernahme erfolgte per Fast-forward. Der öffentliche main entsprach dem angegebenen SHA-256-Commit mit 15381 Dateien und 802 eindeutigen Blobs. Die historischen Detailzahlen stammen aus der unabhängigen Prüfung. Keine Änderung der öffentlichen Ablage.

- Getesteter Quellstand {tested}
- Dokumentation {head}
- E-Generation {sha(gen)}
- Privates Manifest {sha(w/'private2-manifest.json')}
- Synthetischer Vertrag {sm['pin']}

Die vollständigen Runner-Hashes, Versionen und Lauf-IDs stehen in Stand.json. Die Quellen der separaten Fixture sind im Review enthalten. Die privaten Rohregister, Originaldateien und realen Schriften bleiben außerhalb des Reviews.

## Reale Ausgabe und Freigabe

npm run release -- --private-static selektiert die reale private Basis aus dem validierten Katalog. Die Asset-Prüfung bindet alle 606 Derivate. Der gemeinsame E-Renderer verarbeitet zwei isolierte Builds. Der endgültige Dateisatz enthält 44 eigenständige Seiten, eine Fehlerseite, 589 WebP-Bilder, sieben Videos, zehn Webfonts, CSS, JS, Sitemap und robots.txt. 655 Dateien und 1549 Graphverweise. Die private Ausgabe behält die vier Hero-Motive, zwölf Case Studies, fünf Fotoserien, sieben Journalbeiträge, vier Schriftfamilien und vier Softwareprojekte. Sieben geschützte Downloadarchive bleiben ausgeschlossen.

Eine neue Installation mit npm ci --offline --ignore-scripts reproduzierte alle 655 Dateihashes. Der synthetische Export reproduzierte 27 Dateien. Beide Manifeste stimmen mit ihren Gegenläufen überein. Das Produktionskommando sperrt mit Exit 2. Der lokale Snapshot ist ausdrücklich PRIVATE_STATIC und HOLD. Die öffentliche Ausführung benötigt weiterhin einen autorisierten, rechtegeprüften Snapshot und einen separaten Freigabeschritt.

## Unabhängiger Betrieb

Die isolierte Kopie enthielt ausschließlich die 655 Webdateien. Apache 2.4.67 lief lokal mit eigenem Webroot, DirectoryIndex und Fehlerseite. Der erste Anlauf erbte eine übergeordnete Serverregel und lieferte HTTP 500. Die lokale Testkonfiguration deaktivierte daraufhin externe Overrides. Der Test prüfte alle Dateihashes und MIME-Typen, 44 direkte Verzeichnisaufrufe, neun 404-Antworten, sieben 206-Ausschnitte sowie einen kodierten Pfad. Die Serverkonfiguration blieb außerhalb der Website.

Chromium, Firefox und WebKit absolvierten je 132 statische Browserfälle. Pro Engine wurden alle 44 Seiten bei 390 px mit reduzierter Bewegung, bei 1440 px mit normaler Bewegung und mobil ohne JavaScript aufgerufen. Die Prüfungen deckten native Navigation, Slider, Theme, Suche, Filter, Galerien, Lightbox, Schrifttester und Videowiedergabe ab. Die externen Netzaufrufe waren blockiert. WebKit nutzte interne Blob-Bilder derselben Origin. Die Prüfung erlaubte ausschließlich diese lokalen Bildobjekte. Bei deaktiviertem JavaScript blieben Inhalte und Bildlinks erreichbar.

Die 109 historischen Projektziele waren direkt mit und ohne JavaScript erreichbar. Fehlende, kodierte und doppelte Ziele sowie unerwartete Medien, private Pfade, Rechte- und Hashabweichungen wurden abgewiesen. Die private E-Vorschau umfasste 51 Seiten. Die 44 Portfoliodokumente stimmten nach Abgleich der dokumentierten Unterschiede in Hauptinhalt, Navigation und Styles überein. Bei 88 Paaren waren 83 Aufnahmen pixelgleich. Vier Unterschiede betrafen bekannte Auslassungen und einer den Fußbereich. Der Export entfernt interne Navigation, Lab-Suchergebnisse, Downloadlisten und private Hinweise. Der Titel der Startseite und die HOLD-Kennzeichnung unterscheiden sich.

## Gestaltung und Studio

Die reale Schriftprüfung erfasste zehn Schriftdateien und 1270 Rollenproben. Der Foundry-Titel hatte geerbte Rift-Werte für andere Schriften. Die korrigierte Ausgabe verwendet nur vorhandene Achsen innerhalb der dokumentierten Grenzen. Die vier geänderten Familienseiten wurden neu gebaut. Der Test bestätigt die Werte, keine universelle Kollisionsfreiheit. Die Extremkombinationen im Tester bleiben experimentell. Die Wortmarke blieb bei gedrosseltem Chromium-Netz in beiden Themes bei 324 und 1195 px stabil. Die Ersatzschrift ist im Fehlerfall sichtbar. Die Filmaufnahme umfasst 402 Frames bei 25 fps.

In einem frühen Firefox-Lauf ohne JavaScript wurde während der Schriftladung eine Überbreite gemessen. Die Wiederholungen nach dem Aufbau bestanden. Die gezielte Probe mit fehlender Schrift ergab auf der Frontend-Seite 390 px. Die WebKit-Fototeaser unterscheiden sich bei 1920 px um 1/64 CSS-Pixel. Die gerundeten Kanten stimmen überein. Die persönliche Sichtung und eine größere Profilvorlage bleiben offen.

npm run qa:studio meldete 39 Prüfeinträge. Die Editor-, Konflikt-, Backup-, Wiederherstellungs- und Vorschautests nutzten getrennte Testketten. Eine Fotoaufnahme mit 300 Testbildern und die separat geprüfte Studio-Übernahme bestanden. Die redaktionelle Hauptbasis blieb unverändert. Studio und Entwürfe sind keine Laufzeitbestandteile der statischen Website.

## Prüfgrenzen

npm run check, npm run build und npm test bestanden. Die Basissuite meldete 234 Browserfälle und 65 Funktionsprüfungen. Vor der gezielten Foundry-Korrektur liefen zusätzlich je 312 E-Ansichten in drei Engines. Danach wurden 213 bytegebundene E-Fälle in Chromium, die 396 statischen Browserfälle und die betroffenen Funktionsprüfungen wiederholt. Die Prüfbereiche überschneiden sich. Drei negative Kontrollen für Überlauf, fehlende Beschriftung und Seitenfehler lieferten Exit 1.

Die synthetische Pipeline bestand 162 HTTP-Browserfälle, 453 Manipulationsprüfungen und acht Quittungsmutationen. Der getrennte Fixture-Lauf bestätigte 36 pixelgleiche Vergleichsaufnahmen. Ein erster Versuch hatte das zweite Hero-Bild vor vollständiger Dekodierung angefordert. Der erfolgreiche Lauf wartete auf ein nachweislich geladenes Bild. Die gesonderte Auslieferung enthält ausschließlich synthetische Screenshots.

Die vollständigen Einzelrechte, die endgültige Origin, Hostregeln, HTTPS, Cache, echte Safari- und Windows-Geräte sowie Screenreader bleiben gesonderte Punkte. Der Produktionsstand wurde weder bereitgestellt noch freigegeben.
""")
(d/'START_HIER.md').write_text("""# SHAYE 0.9.2 · Review

ABNAHME.md und die zwei CSV-Dateien führen durch die Prüfung. Stand.json bindet den Quellstand, die Testläufe und die Skripte. Das Dateiinventar des realen Exports enthält nur aggregierte Zahlen. Der vollständige private Dateisatz und sein Manifest sind getrennt. Das Review enthält keine privaten Rohregister, Medien oder produktiven Schriften.

## Synthetische Prüfung

In einer frischen Kopie von Fixture arbeiten. Die fünf Mediendateien wurden künstlich erzeugt. Die übrigen Projektkommandos in package.json sowie die privaten Runner in QA setzen den vollständigen lokalen Entwicklungsstand voraus.

```sh
npm ci --ignore-scripts --no-audit --no-fund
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
```

Der letzte Befehl muss mit Exit 2 sperren. Die letzte Zeile des synthetischen Builds nennt den Ausgabepfad. Für den Bildvergleich R auf einen leeren Prüfordner und SHAYE_FIXTURE_SITE auf den Ausgabepfad setzen. Dann python -B release_views.py einmal ausführen. Bilder enthält ausschließlich synthetische Darstellungen. Die lokalen Prüfungen gegen die reale Website sind als bereinigte Befunde dokumentiert. Die privaten Runner benötigen die lokale Foundation und ihre Daten. QA/Exitcodes.txt erfasst auch frühere Fehlversuche und erwartete Sperren.
""")
for name in names:copy(d/name,w/name)
copy(w/'httpd.conf',w/'Apache-LOKAL.conf')
copy(w/'httpd.conf',qa/'apache-template.conf')
(qa/'apache-template.conf').write_text((qa/'apache-template.conf').read_text().replace(str(w),'[Prüfordner]'))
for f in d.rglob('*'):
 if not f.is_file():continue
 assert not f.is_symlink() and not any(k in {'.git','.local','node_modules','dist','.DS_Store','__pycache__'} for k in f.relative_to(d).parts)
 if f.suffix in ('.woff2','.webp','.webm'):assert f.is_relative_to(d/'Fixture/fixture/public/media')
 elif f.suffix!='.png':
  assert not re.search(rb'/Users/|/home/|/Volumes/|github_pat_|ghp_|-----BEGIN [A-Z ]*PRIVATE KEY|@shaye\.de|CloudStorage',f.read_bytes()),str(f)
assert not any(f.name in ('owner-declaration.json','raw.json','uses09.json','PRIVATE-Manifest.json','PRIVATE-Dateiliste.csv') for f in d.rglob('*'))
def archive(filename,files):
 dest=w/filename
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for name,f in files.items():z.write(f,name)
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None and len(z.namelist())==len(files)
  assert set(z.namelist())==set(files)
  assert all(hashlib.sha256(z.read(name)).hexdigest()==sha(f) for name,f in files.items())
 print(filename,len(files),dest.stat().st_size,sha(dest))
 return sha(dest)+'  '+filename+'\n'
files={i.relative_to(d).as_posix():i for i in sorted(d.rglob('*')) if i.is_file() and i.name!='SHA256SUMS.txt'}
(d/'SHA256SUMS.txt').write_text(''.join(f'{sha(f)}  {name}\n' for name,f in files.items()))
files['SHA256SUMS.txt']=d/'SHA256SUMS.txt'
s=archive('SHAYE-V0.9.2-PRIVATE-STATIC.zip',{k:root/k for k in m['outputs']})
s+=archive('SHAYE-V0.9.2-SYNTHETIC.zip',{k:sy/k for k in sm['outputs']})
s+=archive('SHAYE-V0.9.2-Review.zip',files)
(w/'SHA256SUMS.txt').write_text(s)
