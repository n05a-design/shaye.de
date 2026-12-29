from pathlib import Path
import os,json,csv,subprocess,hashlib,shutil,re,zipfile,urllib.parse,uuid,sys
from bs4 import BeautifulSoup
w=Path(os.environ['R'])
d=w/'Review'
qa=d/'QA'
qa.mkdir(exist_ok=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def git(*args):return subprocess.check_output(['git',*args]).decode().strip()
def csvread(p):return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter=';'))
def copy(src,dest):
 dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(src,dest)
def sanitize(s):
 for path,token in [(Path.cwd(),'[Projekt]'),(w,'[Prüfordner]')]:
  s=s.replace(str(path),token).replace(urllib.parse.quote(str(path)),token)
 return re.sub(r'/Users/shaye/[^\s"\']+','[lokaler Pfad]',s)
def load(p):return json.loads(p.read_bytes())
base=git('rev-parse','d943031')
head=git('rev-parse','HEAD')
tested=git('rev-parse','0a30902')
assert not git('status','--porcelain')
gen=w/'final/generation.json'
receipt=next((w/'final').glob('*receipt.json'))
matrix=load(receipt)
assert matrix['commit']==tested and matrix['runner_sha256']==sha(w/'qa/matrix_e.py')
assert matrix['generation_manifest_before']==matrix['generation_manifest_after']==sha(gen)
assert matrix['executed']==213 and not any(m['errors'] for m in matrix['measurements'])
assert len({tuple(m['scenario']) for m in matrix['measurements']})==213
assert len(list((w/'qa/matrix').glob('*.json')))==3
for f in (w/'qa/matrix').glob('*.json'):
 data=load(f)
 assert len(data)==len({(a,b,c,x['reduced_motion']) for a,b,c,x,err in data})==312
 assert all(not err and x['overflow']<=0 for a,b,c,x,err in data)
assert len(csvread(w/'HEADER_MATRIX_final.csv'))==204
assert len(list((w/'qa/shots').glob('*.jpg')))==144
assert len(list((w/'interaction').glob('*.json')))==12
assert len(list((d/'Bilder').glob('*')))==58
assert len(load(w/'shape/results.json'))==108
assert len(load(w/'adjusted/timing.json'))==len(load(w/'before/timing.json'))==16
assert len([l for l in (w/'views3.log').read_text().splitlines() if re.match(r'^\d+ /',l)])==36
exits=dict(x.split() for x in (w/'exits').read_text().splitlines())
for k in 'build final-check final-test final-nojs final-focus final-http http-final cross-final matrixE owner living shots policy gallery grants negative adapter2 synthetic receipt trial-release trial-graph trial-owner trial-gallery trial-grants recheck install film4 adjusted motion interaction tester3 views3 graph2 browser wx chromium firefox webkit header content'.split():assert exits[k]=='0',k
for k in 'neg-axe neg-overflow neg-error'.split():assert exits[k]=='1'
for k in 'hold final-hold trial-hold2 invalid'.split():assert exits[k]=='2'
site=Path((w/'adapter2.log').read_text().splitlines()[-1])
trial=Path((w/'trial-release.log').read_text().splitlines()[-1])
pin=Path('tests/projection-oda03.json')
manifest=load(site.parent/'manifest.json')
assert manifest==load(trial.parent/'manifest.json')
assert manifest['pin']==sha(pin) and manifest['release']=='HOLD' and manifest['design']=='E'
assert len(manifest['outputs'])==27
assert all(sha(site/k)==sha(trial/k)==h for k,h in manifest['outputs'].items())
run=Path((w/'synthetic.log').read_text().splitlines()[-2])
assert load(run/'receipt10.json')['runner']==sha(Path('tests/synthetic10.py'))
assert load(run/'synthetic10.json')['http']==manifest['outputs']
for f in ('receipt10.json','synthetic10.json'):copy(run/f,qa/'Beleg'/f)
copy(site.parent/'manifest.json',d/'SYNTHETIC_MANIFEST.json')
copy(gen,d/'generation.json')
copy(receipt,qa/receipt.name)
for f in ('focus-DE.json',):copy(w/'final'/f,qa/f)
for f in ('frames.json','HEADER_MATRIX_final.csv','exits','timing.py','timing2.py','shape.py','checkfont.py'):copy(w/f,qa/f)
for f in ('before','adjusted'):copy(w/f/'timing.json',qa/(f+'-timing.json'))
copy(w/'shape/results.json',qa/'shaping.json')
copy(w/'film4/events.json',qa/'events.json')
for f in ('verify_http.py','checks.py','content.py'):copy(w/'R02/QA'/f,qa/f)
for f in ('matrix_e','owner_browser','probe','header','motion','shots','tester','crosscheck','film_dense'):copy(w/'qa'/(f+'.py'),qa/(f+'.py'))
for path in ('qa/matrix','qa/shots','interaction'):
 for f in (w/path).glob('*.json'):copy(f,qa/path.split('/')[-1]/f.name)
for path in ('tests/browser.py','tests/nojs.py','tests/website_wx.py','tests/negative09.py','tests/distribution08.py','tests/inputs08.sha256','scripts/public08.py','variants/check.py','variants/verify.py','variants/focus.py','variants/capture.py'):
 copy(Path(path),qa/'Projekt'/path)
for f in ('docs/CREATIVE_DIRECTION.md','docs/RELEASE-0.9.1.md'):copy(Path(f),d/Path(f).name)
for f in ('before3','adjusted','checkfont','shape','build','final-check','final-test','final-http','final-hold','final-nojs','final-focus','http-final','cross-final','matrixE','negative','policy','invalid','gallery','graph2','grants','owner','living','views3','synthetic','receipt','trial-release','trial-graph','trial-grants','trial-owner','trial-gallery','trial-hold2','install','recheck','film4','interaction','motion','tester3','chromium','firefox','webkit','header','content','browser','wx','shots','neg-axe','neg-error','neg-overflow','views2','film','tester','tester2','graph-initial','trial-hold','releasegraph','pinB','pin08b'):
 (qa/(f+'.log')).write_text(sanitize((w/(f+'.log')).read_text()))
patch=subprocess.check_output(['git','diff','--no-ext-diff',base,head])
(d/'Code.patch').write_bytes(patch)
subprocess.run(['git','-C',str(w/'restored'),'apply','--check',str(d/'Code.patch')],check=True)
original=csvread(next(w.glob('SHAYE*/02_STATUS.csv')))
old={r['ID']:r for r in csvread(w/'R02/OWNER_DESIGN_AUDIT_STATUS.csv')}
assert len(original)==len(old)==29
assert all(x['Original_Kriterium']==old[x['ID']]['Kriterium'] and x['Original_Anforderung']==old[x['ID']]['Anforderung'] for x in original)
private='Private Website'
synthetic='Synthetische Ausgabe'
both=private+' und '+synthetic
tests={
'K01':('P','motion interaction shots','Dynamische Breite 34 → 62 bei konstantem Gewicht und Rift. Hover, Fokus, Touch und reduzierte Bewegung geprüft.'),
'K02':('P','shots http-final','Werk- und Serienraster mit dem Bestand verglichen. Startseitenfotos bleiben eine eigene Reihe.'),
'K03':('B','matrixE final-focus views3','Vollbildbühne und Fokus bei 200 % Zoom. Synthetische E-Referenz und Ausgabe pixelgleich.'),
'K04':('P','http-final content','Text, Bildunterschriften und Bild-IDs der zwölf Projekte stimmen mit dem Ausgangsbestand überein.'),
'K05':('B','interaction motion film4 final-focus owner','Neun private Ziele und acht Testziele. Tab, Enter, Escape, Touch und Fokusrückkehr geprüft.'),
'K06':('P','motion interaction final-http','Sieben Poster, Wiedergabe, Pause und Seek. Bei reduzierter Bewegung kein Autostart. Range-Antworten geprüft.'),
'A01':('P','motion shape','Einachsige Übergänge und Rückkehr nach schnellen Wechseln. Alle drei Rift-Dateien mit dem Register abgeglichen.'),
'A02':('P','interaction shots','Dunkler Träger, sechs Galeriemodi und Dialog in beiden Themes.'),
'A03':('P','motion final-focus chromium firefox webkit','N05A bleibt einzeilig, N05A Type Foundry ist der zugängliche Name und die Zielüberschrift.'),
'A04':('P','content shots chromium firefox webkit','Oase und Journal ohne abgeschnittene Titel in den geprüften Ansichten.'),
'A05':('P','header interaction','204 Headerzustände und direkte Vergleiche von Fotografie und Architektur.'),
'A06':('P','shape tester3 interaction','Drei Rift-Dateien, 108 Browserproben mit 7 Texten. Ligaturen bestätigt. Maximale Achsen überlagern Buchstaben und Zeilen. Hinweis im Tester.'),
'A07':('P','interaction shots','Gemischter Satz und Versalien mit gleicher Textgrundlage, Fokus und Hover.'),
'A08':('B','owner grants graph2 final-hold','Privater Zugriff auf System und Lab. Synthetisch ausgeschlossen in Ausgabe, Navigation, Suche und Sitemap. Echter Aufruf sperrt.'),
'A09':('P','shape motion shots','Geprüfte Rollen mit getrennten Werten für Breite und Laufweite. Keine Schnittflächen in den gemessenen E-Rollenproben.'),
'A10':('B','interaction grants views3','Vier private Motive. Synthetisch zwei freigegebene Motive und Textfallback bei leerer Auswahl.'),
'F01':('P','adjusted film4 shots','Gelbes Manifest ohne Zwischenstreifen. Die lokale Ersatzschrift verkleinert den Breitenwechsel der Wortmarke.'),
'F02':('P','chromium firefox webkit shots','Drei Startseitenbilder mit übereinstimmenden gerundeten Kanten. WebKit differiert um 1/64 CSS-Pixel bei 1920 px.'),
'F03':('P','interaction shots','Profil vollständig mit contain. Quelle 800 × 400 px. DPR 2 begrenzt die Breite auf 400 CSS-Pixel.'),
'F04':('P','content shots','Sieben Titel und Artikeltexte gegen Astro verglichen. Titel führt vor den Metadaten.'),
'F05':('B','gallery http-final cross-final','Fünf synthetische Galeriefälle. 60 Dubletten entfallen, 49 Zusatztafeln bleiben. Alle 109 privaten Ziele geprüft.'),
'N01':('S','adapter2 views3 synthetic trial-release final-hold','Regulärer Einstieg mit isoliertem E-Profil. Zwei Builds, 27 Dateien, 18 Routen und 36 identische Vergleichsbilder. Produktionsaufruf gesperrt.'),
'N02':('B','graph2 gallery cross-final','Gemeinsame ID- und Fragmentprüfung. Kodierte Ziele funktionieren. Fehlende lokale und externe Dokumentziele sowie doppelte IDs werden abgewiesen.'),
'N03':('P','interaction neg-axe neg-overflow neg-error','Drei erzwungene Fehler beenden die Prüfung mit Exit 1. In den zwölf positiven Kontexten keine axe- oder Seitenfehler.'),
'N04':('S','negative synthetic receipt recheck','Historisches Transportprofil erneut geprüft. 162 HTTP-Fälle und 453 Mutationen. Acht Quittungsmanipulationen abgewiesen.'),
'N05':('B','grants owner living trial-grants','Private Slides ausgefiltert. Fehlende Einzelrechte, falsche Bytes, abgelaufene und widerrufene Testberechtigungen abgewiesen.'),
'N06':('P','before3 adjusted film4','16 Vorher- und 16 Nachherläufe. 397 Videoframes bei 25 fps und 108 Einzelmessungen. Ersatzschrift bleibt sichtbar.'),
'N07':('P','matrixE chromium firefox webkit final-nojs interaction motion final-focus','213 E-Fälle mit Chromium und 312 E-Ansichten je Engine. Die Abdeckung überlappt. NoJS, Zoom, DPR, Touch und Dialoge geprüft.'),
'N08':('S','install trial-release trial-owner trial-grants trial-graph recheck','Offline-Installation mit Lockfile. Zweiter isolierter Export stimmt in allen 27 Dateihashes überein. Quittung erneut validiert.')}
cmd={
'build':'npm run build','final-check':'npm run check','final-test':'npm test','final-nojs':'npm run nojs','final-focus':'python -B variants/focus.py','final-http':'python -B QA/verify_http.py','http-final':'python -B QA/checks.py','cross-final':'python -B QA/crosscheck.py','matrixE':'PYTHONPATH=variants python -B QA/matrix_e.py chromium','owner':'python -B tests/owner_distribution.py','living':'python -B tests/living.py','shots':'python -B QA/shots.py shots','policy':'node tests/test_release_policy.mjs','gallery':'python -B variants/test_owner.py','grants':'python -B grants.py','negative':'python -B tests/negative09.py','adapter2':'npm run release -- --synthetic','synthetic':'python -B tests/synthetic10.py','receipt':'python -B tests/receipt10.py <Laufordner>','trial-release':'npm run release -- --synthetic','trial-graph':'python -B tests/release_graph.py <Ausgabe>','trial-owner':'python -B tests/owner_distribution.py','trial-gallery':'python -B variants/test_owner.py','trial-grants':'python -B grants.py','recheck':'python -B tests/receipt10.py <Laufordner>','install':'npm ci --offline --no-audit --no-fund','film4':'python -B QA/film_dense.py','adjusted':'python -B QA/timing2.py adjusted','before3':'python -B QA/timing.py before','shape':'python -B QA/shape.py','motion':'python -B QA/motion.py','interaction':'python -B QA/owner_browser.py interaction','tester3':'python -B QA/tester.py','views3':'python -B release_views.py','graph2':'python -B tests/release_graph.py <Ausgabe>','browser':'npm run browser','wx':'python -B tests/website_wx.py','header':'python -B QA/header.py','content':'python -B QA/content.py','neg-axe':'python -B QA/owner_browser.py negative-axe','neg-overflow':'python -B QA/probe.py negative-overflow chromium','neg-error':'python -B QA/owner_browser.py negative-pageerror','final-hold':'npm run release'}
for e in ('chromium','firefox','webkit'):cmd[e]='python -B QA/probe.py matrix '+e
codes={'N01':'scripts/release.mjs · scripts/release_e.py · scripts/synthetic10.py · variants/build.py','N02':'variants/references.py · variants/check.py · variants/verify.py · tests/release_graph.py','N04':'tests/projection-oda03.json · scripts/evidence10.py · tests/synthetic10.py · tests/negative09.py','A06':'src/components/Tester.astro · src/client.ts · QA/shape.py','F01':'variants/E.css · variants/build.py · .word','N06':'variants/E.css · variants/build.py · QA/timing2.py','N07':'QA/matrix_e.py · QA/probe.py · variants/focus.py','N08':'scripts/release_e.py · scripts/evidence10.py · Fixture/package-lock.json'}
limits={'A03':'Kurzname zur Bestätigung.','A05':'Header-Regel zur Bestätigung.','A06':'Extreme Kombinationen bleiben experimentell. Keine allgemeine Kollisionsfreiheit.','A07':'Selektive Versalien zur Bestätigung.','A08':'Rechte und realer Host offen.','A10':'Motivwahl zur Bestätigung.','F01':'Ersatzschrift bei langsamer oder fehlender Datei sichtbar.','F03':'Höher aufgelöste Originalquelle fehlt.','N06':'Netzabhängiger Schriftwechsel. Einzelmessungen mit bis zu 1.081 s Abstand.','K06':'Native Bedienung auf echten Geräten offen.','F02':'Subpixelabweichung bleibt.','N01':'Produktive Autorisierung fehlt.','N07':'Engines, keine Geräteabnahme.'}
rows=[]
for x in original:
 key=x['ID']
 scope,ids,result=tests[key]
 names=ids.split()
 rows.append(dict(ID=key,Anforderung=x['Original_Anforderung'],Kriterium=x['Original_Kriterium'],R02=x['Codex_Status'],Status=x['Codex_Status'],Scope={'P':private,'S':synthetic,'B':both}[scope],Öffentlich='HOLD · kein realer Export',Code=codes.get(key,old[key]['Code']),Test=' | '.join(cmd[n]+' [Exit '+exits.get(n,'0')+']' for n in names),Ergebnis=result,Nachweis=' · '.join('QA/'+n+'.log' for n in names),Offen=limits.get(key,'')))
with (d/'Einzelabnahme.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 writer=csv.DictWriter(stream,fieldnames=rows[0],delimiter=';')
 writer.writeheader()
 writer.writerows(rows)
print('Rows',len(rows),'PASS',sum(x['Status']=='PASS' for x in rows))
