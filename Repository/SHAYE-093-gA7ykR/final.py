from pathlib import Path
import os,json,csv,hashlib,zipfile,shutil,subprocess,re
w=Path(os.environ['R'])
d=w/'Review'
old=Path('/Users/shaye/SHAYE-092-XAhA0O')
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
def csvwrite(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,delimiter=';').writerows(rows)
def copy(source,target):
 target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(source,target)
def zipfiles(tree,name,files):
 out=w/('SHAYE-V0.9.3-'+name+'.zip')
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for key in sorted(files):
   p=tree/key
   assert p.is_file() and not p.is_symlink() and sha(p)==files[key]
   z.write(p,key)
 with zipfile.ZipFile(out) as z:
  assert not z.testzip() and sorted(z.namelist())==sorted(files)
  for k,v in files.items():assert hashlib.sha256(z.read(k)).hexdigest()==v
 print(out.name,len(files),sha(out))
 return out
assert not git('status','--porcelain')
m=read(w/'private2-manifest.json')
s=Path((w/'testpublic3.log').read_text().splitlines()[-1])
test=read(s.parent/'manifest.json')
assert test['release']=='HOLD' and test['profile']=='SYNTHETIC_PUBLIC_TEST'
assert len(m['outputs'])==655 and len(test['outputs'])==28
assert m['outputs']==read(old/'private2-manifest.json')['outputs']
assert len(read(w/'parity.json'))==88 and all(x['after']==None for x in read(w/'parity-search.json'))
assert sum(bool(r['box']) for r in read(w/'parity.json'))==5
assert all(len(read(w/('webqa-'+n+'.json')))==132 for n in ('chromium','firefox','webkit'))
for name in 'anchors timing webkit roles test resyn http real private portable testpublic3 chromium parity synthetic10 firefox rights check syn checks build compare rebuild'.split():
 assert (w/(name+'.exit')).read_text().strip()=='0',name
assert (w/'hold.exit').read_text().strip()=='2'
assert 'BLOCKED' in (w/'public.log').read_text()
assert 'PASS 109 JS False' in (w/'anchors.log').read_text()
assert 'PASS 24' in (w/'testpublic3.log').read_text()
copy(w/'private2-manifest.json',w/'PRIVATE-Manifest.json')
copy(s.parent/'manifest.json',w/'SYNTHETIC-PUBLIC-Manifest.json')
copy(s.parent/'manifest.json',d/'SYNTHETIC-PUBLIC-Manifest.json')
copy(Path((w/'syn.log').read_text().splitlines()[-1]).parent/'manifest.json',d/'SYNTHETIC-Manifest.json')
for name in ['SHAYE_BEDIENUNG_UND_WARTUNG.md','DEPLOYMENT.md','docs/RELEASE-0.9.3.md','ROADMAP.md','docs/CREATIVE_DIRECTION.md']:
 p=Path(name)
 copy(p,w/p.name)
 if p.name not in ['ROADMAP.md','CREATIVE_DIRECTION.md']:
  txt=p.read_text().replace('/Users/shaye/Developer/shaye-foundation','~/Developer/shaye-foundation').replace('../SHAYE_BEDIENUNG_UND_WARTUNG.md','SHAYE_BEDIENUNG_UND_WARTUNG.md').replace('../DEPLOYMENT.md','DEPLOYMENT.md').replace('docs/RELEASE-0.9.3.md','RELEASE-0.9.3.md')
  (d/p.name).write_text(txt)
copy(old/'Ausschlussliste.txt',w/'Ausschlussliste.txt')
(w/'Upload-Dateiliste.txt').write_text('HOLD · 0 freigegebene Dateien. Nur aus einem bestätigten PUBLIC-Manifest ableiten.\n')
for name in ['Exportparitaet.md','Upload-Dateiliste.txt','Ausschlussliste.txt']:
 copy(w/name,d/name)
with (old/'Einzelabnahme.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f,delimiter=';'))
assert len(rows)==30
rows[0]+= ['V0.9.3 · aktuelle Evidenz','V0.9.3 · Status']
for row in rows[1:]:
 key=row[0]
 current='655 Dateihashes identisch mit static2. Frühere Einzelprüfung als Referenz. '
 current+= {'N01':'Public-Adapter synthetisch geprüft. Reale Freigabe fehlt.','N02':'109 Ziele in Chromium mit und ohne JS, IDs und Graph geprüft.','F01':'16 Lademessungen.','A03':'Index vorläufig.','A05':'Header vorläufig.','A06':'1270 Rollenproben und zehn Fontdateien geprüft.','A07':'Typografische Einzelprüfung bleibt vorläufig.'}.get(key,'44 Seiten in drei Engines und 88 Bildvergleiche.')
 row.extend([current,row[-1]])
csvwrite(w/'Einzelabnahme.csv',rows)
copy(w/'Einzelabnahme.csv',d/'Einzelabnahme.csv')
print('29',[(r[0],r[-1]) for r in rows[1:] if r[-1]!='PASS'])
phase=[
 ('Ausgangsstand','PASS','9dd1156 und öffentlicher HEAD geprüft. Git-Bundle wiederhergestellt.'),
 ('Vorarbeiten','PASS','655 identische Dateien gegenüber static2. Zwischenstand static separat.'),
 ('Projektablage','PARTIAL','Fünf QA-Ordner erfasst. Review-Allowlist erstellt. Eigentümermaßnahmen offen.'),
 ('Gestaltung','PASS','E unverändert. 88 Ansichten geprüft.'),
 ('Designabnahme','PARTIAL','Fünf persönliche Entscheidungen offen.'),
 ('Redaktion','PARTIAL','44 Routen erfasst. Texte, Rollen, Ergebnisse und Quellen offen.'),
 ('Öffentlicher Adapter','PARTIAL','18 Testseiten, 24 Negativfälle. Reale Freigabe fehlt.'),
 ('Rechte','PARTIAL','60 Gruppen, 203 Einzelverwendungen. Keine automatische Freigabe.'),
 ('Exportparität','PASS','83 identische Bilder und fünf einzeln bestätigte Unterschiede.'),
 ('Wartung','PASS','Build, Installation und statische Auslieferung lokal geprüft.'),
 ('Regression','PASS','396 private Browserfälle, 109 Ziele mit und ohne JS, 162 synthetische Fälle und 453 Negativprüfungen.'),
 ('Lieferung','PASS','Drei Archive mit Inhaltshashes und eigener Allowlist.'),
 ('Abschlussgrenzen','PASS','HOLD. Kein Push oder Deployment.')]
csvwrite(w/'V0.9.3-Status.csv',[['ID','Bereich','Status','Nachweis']]+[[i,*r] for i,r in enumerate(phase,1)])
copy(w/'V0.9.3-Status.csv',d/'V0.9.3-Status.csv')
code=git('rev-parse','0f6e8d6')
docs=git('rev-parse','HEAD')
report=f'''# SHAYE 0.9.3 · Technische Abnahme

**HOLD · 0 öffentliche Freigaben.** E bleibt unverändert. Die persönliche Sichtung, Rechteklärung, Behandlung der bereits veröffentlichten QA-Artefakte und der Auftrag für den konkreten Host stehen aus.

Geprüfter Quellstand {code}

Dokumentation {docs}

## Private Website

Die 655 Webdateien stimmen bytegenau mit dem finalen Vergleichsstand static2 überein. Das neue Manifest bindet die aktuelle Eingangsgrundlage. 44 HTML-Routen, 404, 589 Bilder, sieben Videos, zehn Webfonts, CSS, JS, Sitemap und robots.txt. 1549 Graphverweise. Der Testserver Apache 2.4.67 nutzte ausschließlich den statischen Webroot. Alle Dateien wurden per HTTP und Hash überprüft. Die direkten Aufrufe, neun 404-Fälle und sieben Range-Requests bestanden. Der Export wurde separat wiederholt. Beide Manifeste stimmten überein.

Chromium, Firefox und WebKit absolvierten je 132 Seitenaufrufe. Je 44 mit reduzierter Bewegung mobil, 44 am Desktop und 44 mobil ohne JavaScript. Navigation, Filter, Suche, Galerien, Lightbox, Schrifttester, Videowiedergabe, Seek, Theme und Bewegung wurden im Funktionslauf geprüft. Axe wurde auf ausgewählten Seiten eingesetzt. 109 Projektziele wurden in Chromium mit und ohne JavaScript aufgerufen und mit den Bildreferenzen abgeglichen. Der Graph wies manipulierte IDs, fehlende und kodierte Fragmente, interne Routen und fremde Dateien zurück. Zehn Fontdateien und 1270 Rollenproben sowie 16 Ladefälle mit kaltem, warmem, verzögertem und fehlendem Font wurden geprüft.

Die [Exportparität](Exportparitaet.md) dokumentiert die fünf Abweichungen einzeln. Die [Einzelabnahme](Einzelabnahme.csv) übernimmt 20 PASS und neun PARTIAL aus der vorherigen Abnahme. Die aktuelle Evidenz ergänzt sie um den identischen Ausgabestand und gezielte Regressionen. Die früheren Einzelprüfungen wurden dabei nicht vollständig wiederholt.

## Autorisierung

Der öffentliche Adapter verwendet dieselbe E-Komposition. Der isolierte Test bindet 400 Positionen und 28 Dateien. 24 Negativfälle wurden gesperrt. Der erste Lauf scheiterte am unterschiedlichen JSON-Schlüsselsortierverhalten des Profils. Die kanonische Profilreihenfolge korrigierte die Abweichung. Eine unabhängige Installation aus dem Review mit npm ci --offline --ignore-scripts bestand den neuen Test, den bisherigen synthetischen Export, die Graphprüfungen und den Galerietest.

Die ältere synthetische Ausgabe mit 27 Dateien bestand 162 Browser- und 453 Manipulationsfälle. npm run check, npm run build und npm test bestanden. Der reguläre und der öffentliche Aufruf endeten mit Exit 2. Ein echter autorisierter Export und ein produktiver Host wurden nicht geprüft. Ein lokaler Pin setzt die Kontrolle über das Benutzerkonto und den geprüften Code voraus.

## Redaktion und Rechte

44 Seiten wurden zugeordnet. Neun Archivtexte und drei unbestätigte Konzepte betreffen die zwölf Cases. Vier Softwareprojekte benötigen redaktionelle Belege. Die Eigentümererklärung wurde mit dem bestehenden Register und dem aktuellen Katalog abgeglichen. 265 historische Medienzuordnungen und 857 referenzierte Verwendungen. 60 Ausnahmegruppen, 203 Einzelverwendungen, darunter 17 Bilder ohne historische Zuordnung, acht ungeklärte Schriftdateien und sieben gesperrte Archive. Zwei Software-Screenshots liegen innerhalb der 17 Bilder. Private Detailregister bleiben separat.

## Grenzen

Die öffentliche Ablage enthält fünf versehentlich veröffentlichte QA-Verzeichnisse. Eine lokale Allowlist begrenzt die neue Review-Auswahl. Eine Bereinigung des öffentlichen Bestands erfordert eigene Eigentümermaßnahmen. Der Glide-Upstream wurde lesend mit dem vorhandenen Pin verglichen. Der abweichende Stand bleibt für diesen Release zurückgestellt. Es gab keinen Push, kein Deployment und keine Änderung an den geschützten Anwendungen. Echte Geräte, Hostregeln und persönliche Sichtung bleiben offen.
'''
(w/'ABNAHME.md').write_text(report)
(d/'ABNAHME.md').write_text(report)
(d/'START_HIER.md').write_text('''# Review · SHAYE V0.9.3

Nur synthetische Medien. Die private reale Website und die internen Unterlagen bleiben separat. Die Freigabe für eine Veröffentlichung steht aus. In einer frischen Kopie von Fixture arbeiten.

```sh
cd Fixture
npm ci --ignore-scripts --no-audit --no-fund
python3 -m venv .local/venv
source .local/venv/bin/activate
python -m pip install -r requirements.txt
python -B tests/test_public_release.py
npm run release -- --synthetic
python -B tests/release_graph.py <Pfad aus der letzten Ausgabezeile>
python -B variants/test_owner.py
npm run release -- --public
```

Der letzte Aufruf muss mit Exit 2 sperren. Die Testfreigabe gilt nur für die synthetische Ausgabe und die Test-Origin portfolio.invalid. Die private Website benötigt die getrennte lokale Basis. Das Review enthält keine Eigentümerfreigabe.

[Abnahme](ABNAHME.md) · [Vertrag](RELEASE-0.9.3.md) · [Vergleich](Exportparitaet.md) · [Status](V0.9.3-Status.csv)
''')
for name in ['testpublic3','portable','synthetic10','checks','anchors','http','compare','roles','parity','real','chromium','firefox','webkit','test','check','build','timing','hold']:
 log=(w/(name+'.log')).read_text().splitlines()
 summary=[x for x in log if x.startswith(('PASS','BLOCKED','normalized'))]
 if name in ['test','check','build','timing']:summary=['Exit 0']
 (d/'QA').mkdir(exist_ok=True)
 (d/'QA'/(name+'.txt')).write_text('\n'.join(summary)+'\n')
for name in ['webqa','anchors','parity','search','check_real','checks','compare','roles','timing']:
 copy(w/'qa'/(name+'.py'),d/'QA'/(name+'.py'))
for name in ['parity','parity-search']:
 results=read(w/(name+'.json'))
 for r in results:r.pop('parts',None)
 (d/'QA'/(name+'.json')).write_text(json.dumps(results,indent=2))
for name in ['chromium','firefox','webkit']:
 copy(w/('webqa-'+name+'.json'),d/'QA'/('webqa-'+name+'.json'))
for p in (old/'Review/Bilder').glob('*.png'):copy(p,d/'Bilder'/p.name)
(d/'Stand.json').write_text(json.dumps(dict(source=code,docs=docs,release='HOLD',privateManifest=sha(w/'PRIVATE-Manifest.json'),testManifest=sha(s.parent/'manifest.json'),privateFiles=655,reviewScope='SYNTHETIC_ONLY'),indent=2))
files={p.relative_to(d).as_posix():sha(p) for p in d.rglob('*') if p.is_file() and p.name!='SHA256SUMS.txt'}
assert not any(k.startswith(('.local/','.git/')) or k.endswith(('.bundle','.zip','.pem','.key')) for k in files)
for k in files:
 body=(d/k).read_bytes()
 if k.endswith('owner-declaration.json') or re.search(rb'/Users/|BEGIN (?:OPENSSH |RSA )?PRIVATE KEY|[a-zA-Z0-9._%+-]+@shaye\.de',body):raise ValueError(k)
(d/'SHA256SUMS.txt').write_text(''.join(f'{v}  {k}\n' for k,v in sorted(files.items())))
files['SHA256SUMS.txt']=sha(d/'SHA256SUMS.txt')
allow=w/'REVIEW-ALLOWLIST.sha256'
allow.write_text(''.join(f'{v}  {k}\n' for k,v in sorted(files.items())))
allowed={k:v for v,k in (line.split('  ',1) for line in allow.read_text().splitlines())}
assert allowed==files
out=[zipfiles(w/'static2','PRIVATE-STATIC',m['outputs']),zipfiles(s,'SYNTHETIC-PUBLIC',test['outputs']),zipfiles(d,'Review',allowed)]
(w/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in out))
