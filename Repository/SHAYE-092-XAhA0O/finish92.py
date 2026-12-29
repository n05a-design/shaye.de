from pathlib import Path
import os,json,hashlib,subprocess,csv,shutil,re,sys,urllib.parse,zipfile,collections
from bs4 import BeautifulSoup
w=Path(os.environ['R'])
d=w/'Review'
qa=d/'QA'
source=Path('/Users/shaye/SHAYE-R03-7sKqw8')
def load(f):return json.loads(f.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args]).decode().strip()
def rows(f):return list(csv.DictReader(f.open(encoding='utf-8-sig'),delimiter=';'))
def writecsv(f,records):
 with f.open('w',encoding='utf-8-sig',newline='') as stream:
  out=csv.DictWriter(stream,fieldnames=records[0].keys(),delimiter=';')
  out.writeheader()
  out.writerows(records)
def copy(f,dest):
 dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(f,dest)
def sanitized(txt):
 for root in [Path.cwd(),w,source]:
  txt=txt.replace(str(root),'[lokal]').replace(urllib.parse.quote(str(root)),'[lokal]')
 return re.sub(r'/Users/shaye/[^\s"\']+','[lokal]',txt)
base=git('rev-parse','2ebc80e')
head=git('rev-parse','HEAD')
tested=git('rev-parse','5c8159a')
assert not git('status','--porcelain')
assert not git('remote')
exits=dict(x.split() for x in (w/'exits').read_text().splitlines())
for k in 'check2 build2 test2 private3 http2 roles3 checks2 cross2 compare5 preview-http2 rebuild2 rebuild-synthetic2 matrixE2 parity3 interaction2 synthetic2 receipt2 synthetic-release2 releasegraph2 owner2 focus2 nojs2 living2 real2 recheck2 staticWK staticFF staticCH graph07 intake intake-studio portable-install portable-release portable-graph portable-owner portable-grants portable-receipt portable-views2 studio browser wx focus07 negative motion gallery tester film header timing shots rights chromium firefox webkit policy'.split():assert exits[k]=='0',k
for k in 'hold2 portable-hold invalid'.split():assert exits[k]=='2',k
for k in 'neg-axe neg-overflow neg-error'.split():assert exits[k]=='1',k
m=load(w/'private2-manifest.json')
root=w/'static2'
assert m['design']=='E' and m['profile']=='PRIVATE_STATIC' and m['release']=='HOLD'
assert len(m['outputs'])==655 and len(m['snapshot']['routes'])==44
assert {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}==m['outputs']
assert not any(f.is_symlink() for f in root.rglob('*'))
assert all(sha(root/k)==h for k,h in m['outputs'].items())
sy=Path((w/'synthetic-release2.log').read_text().splitlines()[-1])
sm=load(sy.parent/'manifest.json')
assert sm['profile']=='SYNTHETIC_ONLY' and sm['release']=='HOLD'
assert len(sm['outputs'])==27
assert sm==load(Path((w/'portable-release.log').read_text().splitlines()[-1]).parent/'manifest.json')
assert sm['pin']==sha(Path('tests/projection-oda04.json'))
run=Path((w/'synthetic2.log').read_text().splitlines()[-2])
assert load(run/'synthetic10.json')['http']==sm['outputs']
assert load(run/'receipt10.json')['runner']==sha(Path('tests/synthetic10.py'))
for f in ('receipt10.json','synthetic10.json'):copy(run/f,qa/'Beleg'/f)
copy(sy.parent/'manifest.json',d/'SYNTHETIC_MANIFEST.json')
gen=w/'preview2/generation.json'
receipt=next((w/'preview2').glob('*receipt.json'))
matrix=load(receipt)
assert matrix['commit']==tested and matrix['generation_manifest_before']==matrix['generation_manifest_after']==sha(gen)
assert matrix['runner_sha256']==sha(w/'qa/matrix_e.py')
assert len(matrix['measurements'])==213 and not any(i['errors'] for i in matrix['measurements'])
assert len({tuple(i['scenario']) for i in matrix['measurements']})==213
summary=[]
for engine in ('chromium','firefox','webkit'):
 data=load(w/('webqa-'+engine+'.json'))
 assert len(data)==132 and len({(i['route'],i['js'],i['width']) for i in data})==132
 assert all(i['overflow']<=0 and i['nav']==8 and i['visible'] and not i['broken'] for i in data)
 probe=load(w/'qa/matrix'/(engine+'.json'))
 assert len(probe)==312 and not any(row[-1] or row[3]['overflow']>0 for row in probe)
 summary.append(dict(engine=engine,browser=(w/(engine+'.log')).read_text().splitlines()[0],private_static=len(data),nojs=sum(not i['js'] for i in data),preview=len(probe),static_log_sha256=sha(w/({'chromium':'staticCH','firefox':'staticFF','webkit':'staticWK'}[engine]+'.log'))))
assert len(load(w/'roles.json'))==1270
assert len(list((w/'interaction2').glob('*.json')))==12
assert len(rows(w/'HEADER_MATRIX_final.csv'))==204
assert len(list((w/'release-images').glob('*.png')))==12
assert len([l for l in (w/'portable-views2.log').read_text().splitlines() if re.match(r'^\d+ /',l)])==36
assert len((w/'parity3.log').read_text().splitlines())==88
for path in ('scripts/release_e.py','scripts/private_static.py','scripts/synthetic10.py','scripts/snapshot.py','scripts/snapshot.mjs','src/components/Foundry.astro','variants/build.py','variants/E.css','variants/references.py','tests/projection-oda04.json','package-lock.json','requirements.txt'):
 assert sha(Path(path))==sha(d/'Fixture'/path)==sha(w/'portable'/path),path
for file in (w/'release-images').glob('*.png'):copy(file,d/'Bilder'/file.name)
for f in ('SHAYE_BEDIENUNG_UND_WARTUNG.md','DEPLOYMENT.md','docs/RELEASE-0.9.2.md','docs/CREATIVE_DIRECTION.md','ROADMAP.md'):
 for target in (d,w):copy(Path(f),target/Path(f).name)
for f in ('webqa.py','check_real.py','timing.py','check_overflow.py'):
 copy(w/f,qa/f)
for f in ('matrix_e.py','owner_browser.py','compare.py','compare_screens.py','checks.py','crosscheck.py','roles.py','probe.py','film_dense.py','tester.py','motion.py','verify_http.py'):
 copy(w/'qa'/f,qa/f)
for f in ('tests/private_static.py','tests/website_wx.py','tests/negative09.py','tests/browser.py','tests/studio_browser.py','tests/quality08.py','tests/nojs.py','tests/intake10.py','tests/intake_studio10.py','tests/inputs08.sha256','scripts/public08.py'):
 copy(Path(f),qa/'Projekt'/f)
for f in ('check2 build2 test2 private3 http2 roles3 checks2 cross2 compare5 preview-http2 rebuild2 rebuild-synthetic2 matrixE2 parity3 interaction2 synthetic2 receipt2 synthetic-release2 releasegraph2 owner2 focus2 nojs2 living2 real2 recheck2 staticWK staticFF staticCH graph07 intake intake-studio portable-install portable-release portable-graph portable-owner portable-grants portable-receipt portable-views2 studio browser wx focus07 negative motion gallery tester film header timing shots rights chromium firefox webkit policy hold2 portable-hold invalid neg-axe neg-overflow neg-error overflow content'.split()):
 text=sanitized((w/(f+'.log')).read_text())
 if f=='rights':text='Lokale Zuordnungszahlen. Keine Einzelbelege.\n'+json.dumps(load(w/'rights/.local/delta-rights.json'),ensure_ascii=False,indent=2)
 if f in ('staticWK','staticFF','staticCH'):text='\n'.join(line for line in text.splitlines() if not line.startswith('visit '))+'\n'
 if f=='parity3':text='\n'.join(' '.join(line.split()[:2]) for line in text.splitlines())+'\n'
 (qa/(f+'.log')).write_text(text)
copy(w/'exits',qa/'Exitcodes.txt')
copy(w/'frames.json',qa/'frames.json')
copy(w/'static-timing/timing.json',qa/'timing.json')
copy(w/'film92/events.json',qa/'film-events.json')
for name in ['scripts/asset-guard.mjs','scripts/build.mjs','scripts/serve.mjs','astro.config.mjs','scripts/attribution.py','scripts/group_owner_register.py']:
 assert sha(Path(name))==sha(d/'Projekt'/name)
stand=dict(version='0.9.2',branch='development',base=base,head=head,tested_source=tested,
 public_main='814671e89534c668bf198cdd3a582748908ac4e24d65e986d11bd699bfba0eaa',
 generation_sha256=sha(gen),matrix_run=matrix['run_id'],synthetic_run=load(run/'receipt10.json')['run'],
 renderer_sha256=sha(Path('variants/build.py')),pin_sha256=sm['pin'],private_manifest_sha256=sha(w/'private2-manifest.json'),
 lock_sha256=sha(Path('package-lock.json')),runner_sha256={f.relative_to(d).as_posix():sha(f) for f in sorted(d.rglob('*')) if f.suffix in ('.mjs','.py')},
 runtime=dict(node=subprocess.check_output(['node','-v'],text=True).strip(),npm=subprocess.check_output(['npm','-v'],text=True).strip(),python=sys.version.split()[0],platform=sys.platform),
 browser=summary,release='HOLD')
(d/'Stand.json').write_text(json.dumps(stand,indent=2,ensure_ascii=False))
copy(d/'Stand.json',w/'Stand.json')
writecsv(w/'PRIVATE-Dateiliste.csv',[dict(Pfad=k,Bytes=(root/k).stat().st_size,SHA256=v,Status='HOLD · nur lokal') for k,v in sorted(m['outputs'].items())])
writecsv(d/'Dateiinventar.csv',[dict(Typ=s,Anzahl=n,Scope='PRIVATE_STATIC',Freigabe='HOLD') for s,n in sorted(collections.Counter(Path(k).suffix for k in m['outputs']).items())])
(w/'Upload-Dateiliste.txt').write_text('Produktion HOLD · 0 freigegebene Dateien\nDie private Liste PRIVATE-Dateiliste.csv ist ausschließlich für die lokale Abnahme bestimmt.\n')
(w/'Ausschlussliste.txt').write_text('Gesamte private und synthetische Ausgabe. Kein Upload.\n'+(w/'DEPLOYMENT.md').read_text().split('## Ausschlüsse')[1])
copy(w/'Upload-Dateiliste.txt',d/'Upload-Dateiliste.txt')
copy(w/'Ausschlussliste.txt',d/'Ausschlussliste.txt')
old=rows(source/'Einzelabnahme.csv')
original=rows(w/'02_STATUS.csv')
assert len(old)==len(original)==29
assert all(x['ID']==y['ID'] and x['Kriterium']==y['Original_Kriterium'] and x['Anforderung']==y['Original_Anforderung'] for x,y in zip(old,original,strict=True))
tests={
'K01':('motion interaction2 roles3','Rift-Animation, schnelle Wechsel und Reduced Motion erneut geprüft.'),
'K02':('compare5 parity3 checks2','Unveränderte Raster und Modulstruktur im privaten Export.'),
'K03':('matrixE2 focus2 parity3','E-Bühnen, Zoom, schmale Ansichten und beide Themes geprüft.'),
'K04':('checks2 content compare5','Alle zwölf Projekte mit Text, Bildfolge und Bild-IDs verglichen.'),
'K05':('staticCH staticFF staticWK interaction2','Neun Ziele in der Vorschau, acht im statischen Portfolio. Navigation und Fokus geprüft.'),
'K06':('http2 staticCH staticFF staticWK motion','Sieben Videos mit Wiedergabe, Pause, Seek und HTTP-Range geprüft.'),
'A01':('roles3 motion','Tatsächliche Achsengrenzen geprüft. Hover verändert jeweils die vorgesehene Achse.'),
'A02':('interaction2 staticCH','Opaque mit dunkler Fläche. Dialog und sechs Galeriemodi geprüft.'),
'A03':('interaction2 focus2 motion','N05A und N05A Type Foundry im privaten Vergleich. Kurzform bleibt vorläufig.'),
'A04':('content roles3 matrixE2','Journal und Projektüberschriften vollständig. Wortgrenzen und Überlauf geprüft.'),
'A05':('header interaction2 compare5','204 Zustände der Vorschau. Vergleich von Fotografie und Architektur bleibt offen.'),
'A06':('roles3 tester interaction2','1270 Rollenproben und zehn Dateien. Foundry-Titel nutzen tatsächliche Achsen. Experimentelle Extremwerte bleiben gekennzeichnet.'),
'A07':('interaction2 roles3','Gemischter Satz und lokale Versalienprobe mit gleichem Inhalt.'),
'A08':('http2 real2 hold2 owner2','Lab, System und Studio fehlen in der statischen Ausgabe. Die Produktion bleibt gesperrt.'),
'A09':('roles3 timing motion','Getrennte Laufweite und Breitenachse. Der Wortmarken-Fallback bleibt aktiv.'),
'A10':('staticCH staticFF staticWK portable-grants','Vier Motive im realen privaten Export. Zwei Testmotive und leerer Fallback synthetisch geprüft.'),
'F01':('timing film parity3','Ein Manifest ohne Zwischenstreifen. Die Wortmarke bleibt bei langsamer Schriftladung stabil.'),
'F02':('chromium firefox webkit compare5','Gemeinsame Bildkanten. WebKit differiert um 1/64 CSS-Pixel bei 1920 px.'),
'F03':('interaction2 compare5','Voller Ausschnitt der 800 × 400 px großen Vorlage. Keine neue Quelle.'),
'F04':('content compare5 staticCH','Sieben vollständige Artikel mit Titel und Text in der privaten Ausgabe.'),
'F05':('gallery checks2 cross2','Alle 109 Ziele der zwölf Projektseiten mit und ohne JavaScript. Fünf isolierte Galeriefälle.'),
'N01':('real2 http2 parity3 synthetic2 hold2','Realer statischer E-Export mit 655 Dateien und unabhängig geprüfter Testausgabe.'),
'N02':('real2 releasegraph2 cross2','Fehlende Ziele, kodierte Fragmente und doppelte IDs geprüft.'),
'N03':('neg-axe neg-error neg-overflow interaction2','Drei erzwungene Fehler liefern Exit 1. Positive Browserproben bestanden.'),
'N04':('negative synthetic2 receipt2','Transportprofil und R04-Vertrag bestanden. 162 HTTP-Fälle und 453 Negativfälle.'),
'N05':('owner2 portable-grants real2 living2','Private Slides bleiben in der lokalen Fassung. Synthetische Auswahl und Berechtigungen geprüft.'),
'N06':('timing film','16 Ladeproben und kontinuierliche Aufnahme. Fallback bleibt bei fehlender Schrift lesbar.'),
'N07':('staticCH staticFF staticWK matrixE2 nojs2','396 statische Fälle, 213 E-Fälle im Chromium-Lauf. Ergänzend 312 E-Proben pro Engine vor dem Foundry-Fix.'),
'N08':('portable-install portable-release portable-owner portable-views2 portable-receipt','Separate Fixture-Installation, 27 identische Hashes, 36 Bildvergleiche und Quittung geprüft.')}
codes={'A06':'src/components/Foundry.astro · src/components/Tester.astro · src/client.ts','N01':'scripts/release.mjs · scripts/release_e.py · scripts/private_static.py · scripts/snapshot.py · variants/build.py','N04':'tests/projection-oda04.json · scripts/evidence10.py · tests/synthetic10.py','N08':'package-lock.json · scripts/evidence10.py · tests/receipt10.py','N07':'QA/webqa.py · QA/matrix_e.py · QA/probe.py','A08':'scripts/snapshot.mjs · scripts/private_static.py · scripts/release.mjs','A10':'src/components/HomeView.astro · scripts/snapshot.mjs · src/lib/schema.ts'}
updated=[]
for row in old:
 k=row['ID']
 names,result=tests[k]
 row['R03']=row.pop('Status')
 row['Status']=row['R03']
 row['Code']=codes.get(k,row['Code'])
 row['Ergebnis']=result
 row['Nachweis']=' · '.join('QA/'+n+'.log' for n in names.split())
 row['Test']=' · '.join(n+' [Exit '+exits[n]+']' for n in names.split())
 row['Öffentlich']='HOLD · kein Produktionslauf'
 row['Scope']='Privat und synthetisch' if k in ('N01','N02','N05','A08','A10','F05') else ('Synthetisch' if k in ('N04','N08') else 'Private E-Vorschau und statischer Export')
 if k=='N01':row['Offen']='Öffentliche Einzelrechte, freigegebener Snapshot und Host fehlen.'
 if k=='A06':row['Offen']='Extreme Kombinationen im Tester bleiben experimentell.'
 if k=='N06':row['Offen']='Ersatzschrift beim Laden sichtbar. Messpunkte maximal 1.119 s auseinander.'
 updated.append(row)
writecsv(d/'Einzelabnahme.csv',updated)
assert sum(i['Status']=='PASS' for i in updated)==20
phase=[
('01','Repository und Ausgangsstand','PASS','Lokaler Fast-forward und öffentlicher SHA-256-HEAD geprüft.'),
('02','Arbeitsgrundlagen','PASS','V1.2.0, Audit, R02, R03 und 29 Originalkriterien abgeglichen.'),
('03','Öffentlicher Bestand','PASS','Git-Referenz, 15381 Dateien und 802 Blobs bestätigt. Historische Detailzahlen aus dem unabhängigen Bericht übernommen.'),
('04','Reale Distribution','PASS','44 reguläre Routen und 404, 655 Dateien.'),
('05','Creative Direction','PASS','Rollen, E-Komposition und private Vergleichsmöglichkeiten erhalten.'),
('06','Sicherung','PASS','132327 Sicherungseinträge, Git-Bundles und Wiederherstellung geprüft.'),
('07','Release-Adapter','PARTIAL','Privater echter und synthetischer Pfad angebunden. Öffentliches Freigabeprofil gesperrt.'),
('08','Statischer Dateisatz','PASS','Nur Webdateien. Sieben geschützte Downloadarchive ausgeschlossen.'),
('09','Unabhängiger Betrieb','PASS','Apache-Kopie mit 396 Browserfällen, direkten HTML-Aufrufen und Medienprüfung.'),
('10','Hosting','PARTIAL','Lokale MIME-, 404-, Range- und Pfadprüfung. Realer Anbieter, HTTPS und Cache offen.'),
('11','Konsolidierung','PASS','Aktive, private und historische Bestandteile klassifiziert. Gemeinsame Fehlerseite und Git-Regeln.'),
('12','Wartung','PASS','Bedienungsanleitung und zwei unabhängige Installationen mit Lockfile.'),
('13','Studio','PASS','39 Prüfeinträge und Fotoaufnahme in isolierten Testketten. Produktionsbetrieb unabhängig.'),
('14','Typografie','PARTIAL','1270 Rollenproben. Experimentelle Extremwerte und sichtbare Ersatzschrift bleiben.'),
('15','Persönliche Entscheidungen','PARTIAL','Ein Vergleichsbereich. Bestätigung und Profilquelle ausstehend.'),
('16','Rechte','PARTIAL','Herkunft mit Erklärung abgeglichen. Null technische Freigaben.'),
('17','Git und Gerätewechsel','PARTIAL','Lokale SHA-256-Strategie und Ausschlüsse. Windows-Test steht aus.'),
('18','Qualifikation','PASS','Reale Browser- und HTTP-Prüfungen sowie synthetische Verträge bestanden.'),
('19','Abschlussrevision','PASS','29 Einzelprüfungen, getrennte Phasenmatrix und geprüfte Nachweise.'),
('20','Liefergegenstände','PASS','Drei Archive, Dateilisten, Anleitungen, Integritätsnachweis.'),
('21','Abschlussgrenzen','PASS','Private Website eigenständig nutzbar. Öffentliches Release bleibt HOLD.'),
('22','Schutzgrenzen','PASS','Kein Push, kein Deployment, keine Änderung der Rechte oder geschützten Bestände.')]
writecsv(d/'V0.9.2-Status.csv',[dict(ID='V092-'+k,Anforderung=t,Status=s,Evidenz=e) for k,t,s,e in phase])
for name in ('Einzelabnahme.csv','V0.9.2-Status.csv'):copy(d/name,w/name)
print('Rows',len(updated),'phase',len(phase))
