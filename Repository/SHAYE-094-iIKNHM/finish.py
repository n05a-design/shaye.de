from pathlib import Path
import os,json,csv,hashlib,zipfile,shutil,re,subprocess,stat
from collections import Counter
w=Path(os.environ['R'])
d=w/'Review'
p=Path(os.environ['P'])
def load(path):return json.loads(path.read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def writecsv(path,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,delimiter=';').writerows(rows)
def readcsv(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.reader(f,delimiter=';'))
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
def zipfiles(tree,name,files):
 out=w/('SHAYE-V0.9.4-'+name+'.zip')
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for key in sorted(files):
   file=tree/key
   assert not file.is_symlink() and file.is_file() and sha(file)==files[key]
   assert not Path(key).is_absolute() and '..' not in Path(key).parts and '\\' not in key
   z.write(file,key)
 with zipfile.ZipFile(out) as z:
  assert not z.testzip() and sorted(z.namelist())==sorted(files)
  for info in z.infolist():
   assert not stat.S_ISLNK(info.external_attr>>16)
   assert hashlib.sha256(z.read(info)).hexdigest()==files[info.filename]
 print(out.name,len(files),sha(out))
 return out
assert not git('status','--porcelain')
code=git('rev-parse','7947403')
docs=git('rev-parse','HEAD')
for name in 'private public syn test build check atomic index chrome studio intake restore nodefloor http'.split():
 assert (w/(name+'.exit')).read_text().strip()=='0',name
for name in ['std','hold']:assert (w/(name+'.exit')).read_text().strip()=='2'
assert 'PASS 109 JS False' in (w/'anchors.log').read_text()
assert 'PASS 132' in (w/'chrome.log').read_text()
assert 'PASS TLS TLSv1.2 44' in (w/'case-http.log').read_text()
assert 'PASS install' in (w/'deploy.log').read_text()
assert 'PASS 24' in (w/'nodefloor.log').read_text()
assert 'PASS model' in (w/'studio-test2.log').read_text()
assert '23 page(s)' in (w/'studio-build.log').read_text()
for name in ['Entscheidungen.md','Redaktion.csv','Freigaberegister.csv','Nutzungen.csv','V0.9.3-Status.csv']:
 assert sha(w/name)==sha(p/name)
m=load(w/'PRIVATE-Manifest.json')
s=load(w/'SYNTHETIC-PUBLIC-Manifest.json')
assert m['outputs']==load(p/'PRIVATE-Manifest.json')['outputs']
assert len(m['outputs'])==655 and len(s['outputs'])==28 and len(s['snapshot']['uses'])==400
assert len(readcsv(w/'URL-Register.csv'))==264
assert len(readcsv(w/'Redaktion.csv'))==45 and len(readcsv(w/'Nutzungen.csv'))==204
assert len(readcsv(w/'Freigaberegister.csv'))==61
assert len(load(w/'webqa-chromium.json'))==132
rows=readcsv(p/'Einzelabnahme.csv')
assert len(rows)==30 and Counter(x[-1] for x in rows[1:])=={'PASS':20,'PARTIAL':9}
rows[0]+=['V0.9.4 · Nachweis','V0.9.4 · Status']
for r in rows[1:]:
 proof={'N01':'655 identische Dateien, 28 synthetische Dateien, reale Sperre Exit 2.',
 'N02':'109 Ziele mit und ohne JavaScript erneut geprüft.',
 'N03':'Chrome 132 Fälle und gezielte Axe-Prüfung.',
 'N04':'24 Negativfälle und lokale Fehlerproben.',
 'N05':'Privater Stand identisch, Hero-Auswahl offen.',
 'N08':'Neue Review-Allowlist und isolierter Neubuild.',
 'A08':'Private 655 Dateien identisch, keine Produktionsfreigabe.',
 'F03':'Profilquelle weiter offen.'}.get(r[0],'Bytegleicher privater Stand. V0.9.3-Evidenz übernommen, Chrome-Regression ergänzt.')
 r.extend([proof,r[-1]])
writecsv(w/'Einzelabnahme.csv',rows)
writecsv(w/'PRIVATE-Dateiliste.csv',[['Pfad','Größe','SHA-256']]+[[n,(w/'site-private'/n).stat().st_size,h] for n,h in sorted(m['outputs'].items())])
writecsv(w/'SYNTHETIC-Dateiliste.csv',[['Pfad','Größe','SHA-256']]+[[n,(w/'site-public'/n).stat().st_size,h] for n,h in sorted(s['outputs'].items())])
phase=[
 ('01','Ausgangsstand','PASS','PASS','Branch, SHA-256 und Sicherung geprüft.'),
 ('02','Vorarbeiten','PASS','PASS','V0.9.3-Archive, 29 Kriterien, 13 Abschnitte und Addendum abgeglichen.'),
 ('03','Gate 0','PASS','PASS','Atomare Quittung, Abbruch, Pin und Wiederherstellung.'),
 ('04','E und technische Betriebsfähigkeit','PASS','PASS','655 Webdateien identisch.'),
 ('05','Hosting','PASS','PARTIAL','Apache lokal geprüft. Produktionshost offen.'),
 ('06','Historische URLs','PASS','PARTIAL','263 Positionen, 47 direkte und 22 lokale 301. Entscheidungen offen.'),
 ('07','Geräte','PASS','PARTIAL','Chrome 132. Physische Geräte und Safari offen.'),
 ('08','Portabilität','PASS','PARTIAL','Zwei Node-Versionen auf macOS. Windows offen.'),
 ('09','Studio','PASS','PASS','39 Prüfeinträge, isolierte Foto- und Katalogprobe.'),
 ('10','Projektablage','PASS','PARTIAL','Sechs öffentliche QA-Verzeichnisse. Eigentümerauftrag offen.'),
 ('11','Freigabe','PASS','PARTIAL','Synthetische Pin-Prüfung. Kein realer Beleg.'),
 ('12','Deployment-Probe','PASS','PASS','28 synthetische Dateien. Rücknahme, Wiederherstellung, erneute Installation.'),
 ('13','Persönliche Abnahme','PASS','PARTIAL','Aufgaben konsolidiert. Keine Entscheidung übernommen.'),
 ('14','Regression','PASS','PASS','109 Ziele mit und ohne JS. Chrome, Build, Typen und Tests.'),
 ('15','Liefergegenstände','PASS','PASS','Drei Archive, Dateihashes und Review-Allowlist.'),
 ('16','Abschlussgrenzen','PASS','PASS','Lokale, reale und produktive Nachweise getrennt.'),
 ('17','Bestandsschutz','PASS','PASS','HOLD. Keine Remote-Änderung.'),
 ('R093-01','Pin und Rechte','PASS','PASS','Besitzer, Dateimodus, Widerruf, Rotation, Wiederherstellung getestet.'),
 ('R093-02','Atomare Quittung','PASS','PASS','Fehler bei fsync und Link, Prozessabbruch vor Übernahme.'),
 ('R093-03','Parallele Builds','PASS','PASS','Zwei getrennte erfolgreiche Läufe. Fehler markiert.'),
 ('R093-04','Indexierung','PASS','PASS','Zwei Produktionsprofile mit synthetischen Eingängen ohne Freigabe.'),
 ('R093-05','Nachweistiefe','PASS','PASS','Laufprotokolle, Eingangs- und Ausgabehashes.'),
 ('R093-06','Minimales Review','PASS','PASS','Eigenständige Fixture mit begrenzten Befehlen.'),
 ('R093-07','Laufzeit','PASS','PARTIAL','Node 22.23.4 und 26.15.1 auf macOS. Windows offen.'),
 ('R093-08','Öffentliche Ablage','PASS','PARTIAL','25.406 QA-Dateien. Bereinigung nicht beauftragt.'),
 ('RC1-01','Lokale technische Qualifikation','PASS','PASS','Entwicklung und private Ausgabe auf macOS.'),
 ('RC1-02','Plattformübergreifende Ausführung','PARTIAL','UNVERIFIED','Windows nicht ausgeführt.'),
 ('RC1-03','Physische Geräte','PASS','UNVERIFIED','Manueller Prüflauf ausstehend.'),
 ('RC1-04','Produktionshosting','PARTIAL','UNVERIFIED','Kein Hostzugang verwendet.'),
 ('RC1-05','Design','PASS','BLOCKED','Fünf Entscheidungen offen.'),
 ('RC1-06','Redaktion','PASS','BLOCKED','Persönliche Textfreigaben fehlen.'),
 ('RC1-07','Rechte','PASS','BLOCKED','60 Ausnahmegruppen offen.'),
 ('RC1-08','Autorisierter öffentlicher Export','PASS','BLOCKED','Kein Eigentümerbeleg.'),
 ('RC1-09','Produktives Deployment','PASS','BLOCKED','Kein Auftrag, keine Upload-Dateien.')]
writecsv(w/'V0.9.4-Status.csv',[['ID','Bereich','Umsetzung','Nachweis','Evidenz']]+phase)
report=f'''# SHAYE 0.9.4 · Technische Abnahme

**HOLD.** Die lokale technische Qualifikation ist abgeschlossen. Die persönliche Abnahme, reale Rechtefreigabe, Windows, Geräte und der konkrete Produktionshost sind offen.

Quellstand {code}

Deployment-Test {git('rev-parse','64c7da4')}

Dokumentation {docs}

## Gate 0

Die drei V0.9.3-Archive bestanden den Hashabgleich. 141 Review-Dateien wurden einzeln geprüft. Die 29 Kriterien führen 20 PASS und neun PARTIAL. Die 13 früheren Abschnitte führen acht PASS und fünf PARTIAL. Der Addendum-Befund zur unterbrochenen Manifest-Erstellung ließ sich reproduzieren. Vor der Korrektur blieb eine Teilquittung stehen. Der neue Ablauf bindet die Dateihashes, synchronisiert und übernimmt atomar. Eine fehlende oder unvollständige Quittung ist kein Freigabebeleg. Die vorherige Ausgabe blieb bei Prozessabbruch, fehlgeschlagener Übernahme, verändertem Inhalt und einem Rendererfehler erhalten. Zwei parallele Builds hatten identische Manifeste und getrennte Verzeichnisse.

Die synthetische Pin-Prüfung erfasste Dateimodus, Widerruf, Wechsel, Verlust und Wiederherstellung. Der real gesperrte Standardaufruf und der öffentliche Aufruf lieferten Exit 2. Die 24 synthetischen Negativfälle bestanden. Es wurde kein echter Eigentümerbeleg erzeugt.

## Kanonische Ausgabe

Der private Webroot umfasst 655 Dateien, 44 reguläre Seiten und eine Fehlerseite. Alle 655 Hashes stimmen mit dem finalen V0.9.3-Stand überein. 1549 Graphverweise. Der Referenznachweis von 83 identischen und fünf einzeln erklärten Aufnahmen bleibt deshalb gültig. Die frühere 396-Fälle-Matrix wurde übernommen. Die zusätzliche Regression mit installiertem Chrome 159.0.8154.113 umfasste 132 Fälle einschließlich 44 ohne JavaScript. Alle 109 Projektziele wurden mit und ohne JavaScript erneut aufgerufen.

Der synthetische öffentliche Export hat 28 Dateien, 400 Freigabepositionen und 312 Graphverweise. Gegenüber V0.9.3 änderte sich ausschließlich die Robots-Metadatenzeile in 19 HTML-Dateien. Die zwei Produktionsprofile wurden anhand synthetischer Inhalte in PENDING-Verzeichnissen geprüft. Es gab keinen autorisierten öffentlichen Lauf.

## Betrieb und Wiederherstellung

npm run check, npm run build, npm test und npm run qa:studio bestanden. Die SHA-256-Git-Bundles wurden in getrennten Klonen mit git fsck geprüft. Eine frische Foundation mit Unicode-Pfad und Leerzeichen, separat wiederhergestelltem Katalog und Medien sowie npm ci reproduzierte alle 655 privaten, 27 bisherigen synthetischen und 28 neuen synthetischen Dateien. Node 26.15.1, npm 11.21.3, Python 3.12.16. Der minimale Teststand bestand mit Node 22.23.4 und npm 10.9.9 in einem neuen npm-Cache. Der unterstützte npm-Mindestwert 9.6.5 wurde nicht separat ausgeführt.

Apache 2.4.67 auf Loopback bestand HTTP, 44 HTTPS-Aufrufe, MIME, Range, gzip und Fehlerseiten. Die Testkonfiguration benötigte für 301-Antworten Header always set. Das normale Mac-Dateisystem akzeptierte falsche Großschreibung. Ein case-sensitives APFS-Testvolume wies sie ab. Das lokale Modul unterstützte für die Probe TLS 1.2. Ein Produktionshost wurde nicht geprüft.

Die synthetische Übertragungsprobe blockierte Teiltransfer, veränderte und zusätzliche Dateien. Der Wechsel zurück, die Wiederherstellung und erneute Installation bestanden. Die drei simulierten Nachbaranwendungen blieben bytegleich.

## Grenzen

Der öffentliche HEAD stimmte mit dem vorgegebenen Commit überein. Sechs QA-Verzeichnisse enthalten 25.406 Dateien. Das historische Verzeichnis und die geprüften geschützten Pfade zeigten gegenüber 814671e keine Git-Differenz. Die öffentliche Bereinigung steht aus. Der Glide-Upstream wurde mit dem bestehenden Pin verglichen. Sein neuer Stand bleibt außerhalb der aktuellen Release-Qualifikation. Der Auftrag wurde ohne Push, Deployment oder Änderung der Sichtbarkeit bearbeitet.
'''
(w/'ABNAHME.md').write_text(report)
(d/'START_HIER.md').write_text('''# SHAYE V0.9.4 · Synthetische Prüfung

Das Paket enthält eine isolierte Fixture und die für diese Prüfung benötigten Quellen. Die vollständige Entwicklungsplattform, das Studio, private Inhalte und der reale Webroot sind getrennt. Die Datei package.json wurde auf die vorhandenen Befehle begrenzt. Alle Testfreigaben sind synthetisch und bleiben auf HOLD.

## macOS

In einer frischen Kopie arbeiten. Node mindestens 22.23.4, npm mindestens 9.6.5, Python 3.12.16 geprüft. Bei fehlendem Cache die Online-Installation verwenden.

```sh
cd Fixture
npm ci --ignore-scripts --no-audit --no-fund
python3 -m venv .local/venv
source .local/venv/bin/activate
python -m pip install -r requirements.txt
npm test
npm run release -- --synthetic
npm run test:atomic
npm run test:index
npm run test:gallery
```

npm test erzeugt die synthetische öffentliche Ausgabe. Der Pfad steht in der letzten Ausgabezeile. Diesen Pfad als einziges Argument an python -B tests/deploy_fixture.py übergeben. Für den älteren synthetischen Export den Pfad aus npm run release -- --synthetic an python -B tests/release_graph.py übergeben. Das öffentliche Kommando npm run release -- --public muss ohne Eigentümerbeleg sperren.

Unter Windows die venv über py -3.12 anlegen und .local\\venv\\Scripts\\python.exe für die Installation verwenden. Die Testbefehle wählen die lokale Python-Umgebung selbst. Windows bleibt unbestätigt.

[Abnahme](ABNAHME.md) · [Status](V0.9.4-Status.csv) · [Freigabe](Freigabe.md) · [Hosting](Hosting.md)
''')
docslist=['ABNAHME.md','V0.9.4-Status.csv','V0.9.3-Status.csv','Einzelabnahme.csv','SYNTHETIC-PUBLIC-Manifest.json','SYNTHETIC-Dateiliste.csv','Exportparitaet.md','Geraete.md','Windows.md','Hosting.md','Freigabe.md','DEPLOYMENT.md','RELEASE-0.9.4.md','RELEASE-0.9.3.md','SHAYE_BEDIENUNG_UND_WARTUNG.md','Studio.md','Upload-Dateiliste.txt']
for name in docslist:
 path=w/name
 raw=path.read_bytes()
 if name.endswith('.md'):raw=raw.replace(b'/Users/shaye/Developer/shaye-foundation',b'~/Developer/shaye-foundation')
 (d/name).write_bytes(raw)
q=d/'QA'
q.mkdir(exist_ok=True)
for name in ['nodefloor','chrome','atomic','index','public','case-http','http','anchors','deploy','intake','studio','studio-test2','studio-build','restore','test','check','build','hold','std']:
 lines=(w/(name+'.log')).read_text().splitlines()
 evidence=[x for x in lines if x.startswith(('PASS','BLOCKED','Chrome ','added ','v22.','10.9.','- 0 ', 'node-v22.')) or ' page(s) built in ' in x or 'errors' in x and '0 errors' in x]
 if name=='test':evidence=[x for x in lines if x.startswith('PASS') or x.startswith('{"html"')]
 if name=='hold':evidence=['BLOCKED: missing owner authority, exit 2']
 if name=='studio':evidence=[x for x in lines if x.startswith('PASS')]
 if name=='restore':evidence=[x for x in lines if x.startswith(('PASS','added ')) or ' page(s) built in ' in x]
 if not evidence:raise ValueError(name)
 (q/(name+'.txt')).write_text('\n'.join(evidence)+'\n')
(q/'Chrome.json').write_bytes((w/'webqa-chromium.json').read_bytes())
(q/'Stand.json').write_text(json.dumps(dict(source=code,docs=docs,release='HOLD',privateManifest=sha(w/'PRIVATE-Manifest.json'),syntheticManifest=sha(w/'SYNTHETIC-PUBLIC-Manifest.json'),qualifications=dict(Files=655,Targets=109,Chrome=132,HTTP=44,Studio=39),commands=['npm run check','npm run build','npm test','npm run qa:studio','python -B tests/release_atomic.py','python -B tests/indexing_policy.py','python -B tests/test_public_release.py','npm run release -- --private-static','npm run release -- --public']),indent=2))
for image in (p/'Review/Bilder').glob('*.png'):
 (d/'Bilder').mkdir(exist_ok=True)
 assert sha(image)==dict((k,h) for h,k in [x.split('  ',1) for x in (p/'REVIEW-ALLOWLIST.sha256').read_text().splitlines()])['Bilder/'+image.name]
 shutil.copyfile(image,d/'Bilder'/image.name)
keys=set((w/'selection.txt').read_text().splitlines())|set(docslist)|{'START_HIER.md','QA/Chrome.json','QA/Stand.json'}|{'QA/'+x+'.txt' for x in ['nodefloor','chrome','atomic','index','public','case-http','http','anchors','deploy','intake','studio','studio-test2','studio-build','restore','test','check','build','hold','std']}|{'Bilder/'+x.name for x in (p/'Review/Bilder').glob('*.png')}
files={key:sha(d/key) for key in keys}
assert {x.relative_to(d).as_posix() for x in d.rglob('*') if x.is_file() and x.name!='SHA256SUMS.txt'}==keys
for k in files:
 body=(d/k).read_bytes()
 assert not k.endswith(('.zip','.bundle','.key','.crt','.pem','owner-declaration.json'))
 assert not re.search(rb'/Users/|BEGIN (?:OPENSSH |RSA )?PRIVATE KEY|[a-zA-Z0-9._%+-]+@shaye\.de',body),k
 assert not body.startswith((b'PK\x03\x04',b'\x1f\x8b',b'7z\xbc\xaf',b'# v2 git bundle',b'# v3 git bundle')),k
(d/'SHA256SUMS.txt').write_text(''.join(f'{v}  {k}\n' for k,v in sorted(files.items())))
files['SHA256SUMS.txt']=sha(d/'SHA256SUMS.txt')
allow=w/'REVIEW-ALLOWLIST.sha256'
allow.write_text(''.join(f'{v}  {k}\n' for k,v in sorted(files.items())))
checked={k:v for v,k in (line.split('  ',1) for line in allow.read_text().splitlines())}
assert checked==files
out=[zipfiles(w/'site-private','PRIVATE-STATIC',m['outputs']),zipfiles(w/'site-public','SYNTHETIC-PUBLIC',s['outputs']),zipfiles(d,'Review',checked)]
(w/'SHA256SUMS.txt').write_text(''.join(f'{sha(x)}  {x.name}\n' for x in out))
