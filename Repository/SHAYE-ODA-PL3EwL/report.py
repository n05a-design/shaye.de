from pathlib import Path
import os,json,csv,subprocess,hashlib,html,zipfile,shutil,re
from PIL import Image,ImageOps,ImageDraw
w=Path(os.environ['ODA'])
pkg=w/'Review'
pkg.mkdir(exist_ok=True)
data=w/'SHAYE_Owner_Design_Audit_2026-12-29'
def readcsv(p):
 return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter=';'))
def writecsv(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  a=csv.DictWriter(f,fieldnames=rows[0].keys(),delimiter=';')
  a.writeheader()
  a.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args]).decode().strip()
head=git('rev-parse','HEAD')
refs=readcsv(data/'02_Anforderungsmatrix.csv')
rows=readcsv(data/'04_Abnahmevorlage.csv')
details=[
('Variable Displays und Hover','E.css · wdth, ruhende Nebenachsen','03 04 08 30 32','PASS','Rift und Fokus mit reduzierter Bewegung geprüft.'),
('Versetzte Werk- und Serienbilder','E.css · asymmetrische Raster erhalten','16 25 26 27','PASS','Ausnahme Startseitenfotos.'),
('Bildbühne und Fotodetails','E.css · Hero, Billboard, native Links','05 17 19','PASS','Geprüfte Viewports und Reflow.'),
('Projekttext und zugehörige Motive','build.py · Bildmodule behalten','10 15 19 25 34','PASS','Text und Bildfolge in den Projekten erhalten.'),
('Dreispaltiger Index mit neun Zielen','build.py, E.css · Index mit Kurzlabel','07','PASS','Tastatur, Touch und Rückkehr zum Menü.'),
('Sieben stumme Videos mit Postern','Case.astro · Steuerung erhalten, Galerie bereinigt','18 35','PASS','Wiedergabe, Pause, Poster und Seek in drei Engines.'),
('Mehrere Achsen pro Hover','E.css, direction.css, system.css · einzelne Achse','03 04 08 30 32','PASS','Dekorative Übergänge. Lab und Regler als getrennte Proben.'),
('Erste Opaque-Tafel auf Grau','Media.astro · dunkler Träger bis zum Dialog','14 31','PASS','Sechs Modi in beiden Themes.'),
('N05A Type Foundry zweizeilig','build.py, E.css · N05A mit vollem aria-label','07','PARTIAL','Kurzname zur Bestätigung.'),
('Oase mit Wortbruch, Journal mit großen Bildern','E.css, build.py · Satz und Raster beruhigt','15 20 21 34','PASS','Lange Titel dürfen an Wortgrenzen umbrechen.'),
('Fotografie textbasiert, Architektur mit Bild','build.py, E.css · Vergleich unter /system/#vergleich','12 17','PARTIAL','Header-Regel offen. HEADER_MATRIX.csv und Vergleichsaufnahmen.'),
('Tracking bis −0,08 em','Tester.astro, client.ts · Familiengrenzen, Reset','06 22 36','PARTIAL','Grenzen für geprüfte Proben. Weitere Schriftkombinationen optisch offen.'),
('Wide im gemischten Satz','E.css, build.py · Lesetext neutral, Vergleich mit Versalien','01 04 10 16 24','PARTIAL','Schreibweise offen. Gemischter Satz bleibt aktiv.'),
('Lab lokal, historisches Testprofil mit Lab','routes.ts, schema.ts, catalog.ts, inventory.mjs, projection09.py, public-policy.mjs','23 28','PARTIAL','Privat erreichbar. Synthetischer Ausschluss geprüft. Reale Auslieferung gesperrt.'),
('Negative Laufweiten in Titel und Kontakt','E.css · Rollen für Display, Titel und Index','03 04 09 11 13 33','PASS','Technische Satzprüfung. Persönliche Sichtung ausstehend.'),
('Drei Fotografieserien','site.json, schema.ts, HomeView.astro, client.ts · Oase und Zähler','05 19','PARTIAL','Private Auswahl zur Bestätigung.'),
('Zwei gelbe Aussagen mit dunklem Abstand','build.py, E.css · ein Manifest mit beiden Zugängen','01 30','PARTIAL','Statische Naht beseitigt. Netzabhängiges Nachladen im Film sichtbar.'),
('Zweite Serie um 3vw versetzt','E.css · 2:1, gemeinsame Kanten','02','PASS','Ab 1024 px eine Reihe, darunter Umbruch.'),
('800 × 400 px in hohem Cover-Rahmen','E.css, build.py · contain, Größenhinweis, DPR2-Deckel','13','PARTIAL','Voller Ausschnitt. Größere Vorlage für größere Retina-Darstellung nötig.'),
('Bild vor Titel, großflächiger Artikelauftakt','build.py, E.css · Titel zuerst, kleine Vorschau','20 21','PASS','Sieben Titel und Artikelstruktur erhalten.'),
('109 Tafelverwendungen in zwölf Projekten','build.py · Abgleich der Quellidentität, Sprungziel erhalten','15 18 19 24 25','PASS','60 Wiederholungen entfallen, 49 Zusatztafeln bleiben. Drei ganze Galerien entfallen.')]
assert len(rows)==len(refs)==len(details)==21
for row,ref,info in zip(rows,refs,details):
 assert row['id']==ref['id']
 before,impl,ids,status,open_=info
 row.update(ist_vorher=before,implementierung=impl,evidenz=f"PDF {ref['pdf_seiten']} · {ref['bildreferenz']} · Bildpaare {ids}",status=status,offene_entscheidung_blocker=open_)
writecsv(w/'OWNER_DESIGN_AUDIT_STATUS.csv',rows)
writecsv(pkg/'OWNER_DESIGN_AUDIT_STATUS.csv',rows)
for dest in (w,pkg):
 shutil.copyfile('docs/CREATIVE_DIRECTION.md',dest/'CREATIVE_DIRECTION.md')
 shutil.copyfile(w/'HEADER_MATRIX_final.csv',dest/'HEADER_MATRIX.csv')
fonts=json.loads((w/'proofs/FONT_QUALIFICATION.json').read_text())
for name,item in fonts.items():
 item['tracking_em']=[dict(opaque=.02,frontend=.01,rift=0,**{'ulmer-fraktur':.02})[item['family']],.2]
 item['step_em']=.01
 item['sample']='48 px · −.08 / 0 / Untergrenze / .2 em · wdth 0/50/100 nur bei vorhandener Achse'
 item['assessment']='Geprüfte Satzprobe, keine Garantie für beliebige Zeichenfolgen und Achsenkombinationen.'
(w/'FONT_QUALIFICATION.json').write_text(json.dumps(fonts,indent=2,ensure_ascii=False))
shutil.copyfile(w/'FONT_QUALIFICATION.json',pkg/'FONT_QUALIFICATION.json')
shutil.copyfile(w/'gallery.json',pkg/'gallery.json')
shutil.copyfile(w/'film-final/events.json',pkg/'film-events.json')
def thumb(p,dim):
 im=Image.open(p).convert('RGB')
 return ImageOps.contain(im,dim)
def save(im,p):
 p.parent.mkdir(exist_ok=True,parents=True)
 im.save(p,quality=87,optimize=True)
def panel(paths,labels,where,size):
 width,height=size
 out=Image.new('RGB',(width*len(paths),height+30),'#151518')
 draw=ImageDraw.Draw(out)
 for i,(p,label) in enumerate(zip(paths,labels)):
  im=thumb(p,size)
  out.paste(im,(i*width+(width-im.width)//2,30+(height-im.height)//2))
  draw.text((i*width+10,7),label,fill='white')
 save(out,where)
original=next(w.glob('2026*Shaye'))/'images'
views=json.loads((w/'final-shots/1440-dark.json').read_text())
images=[]
for i,site,_ in views:
 before=w/('baseline-extra' if i in (8,14,24,31) else 'before')/f'{i:02}-1440-dark.jpg'
 after=w/'final-shots'/f'{i:02}-1440-dark.jpg'
 files=[before,after]
 labels=['PA2 · E','ODA-01 · E']
 if i<=17:
  panel([original/f'image{i}.png',*files],['Owner · image'+str(i),*labels],w/'Vergleiche'/f'{i:02}.jpg',(830,545))
 panel(files,labels,pkg/'Bilder'/f'{i:02}.jpg',(810,525))
 images.append((i,site))
for p in sorted((w/'verified-interaction').glob('chromium-*.jpg')):
 save(thumb(p,(900,680)),pkg/'Entscheidungen'/p.name)
for p in sorted((w/'proofs').glob('f-*.jpg')):
 save(thumb(p,(1050,760)),pkg/'Schriftproben'/p.name)
for p in sorted((w/'film-final').glob('*.jpg')):
 save(thumb(p,(500,320)),pkg/'Film'/p.name)
for p in sorted((w/'final-shots').glob('*390-light.jpg')):
 save(thumb(p,(390,930)),pkg/'Mobil'/p.name)
decisions='''# Eigentümerentscheidungen · ODA-01

## Satz

[A/B und Header im privaten System](http://127.0.0.1:4330/system/#vergleich). Beide Proben verwenden Frontend Magazin, gleiche Größe und denselben semantischen Text. Der Vergleich zeigt wdth 34 → 62 bei konstantem Gewicht 800 und rift 84. Die Versalien reagieren stärker auf Wide. Empfehlung für lange Titel ist der gemischte Satz. Versalien eignen sich für kurze plakatartige Aussagen. Die Entscheidung bleibt offen.

## Header

Fotografie und Architektur sind jeweils mit Text vor dem Bild und als Bildbühne zu sehen. Empfehlung für die Sichtung ist Text bei Übersichten und Journal, Bild bei geeigneten Details, Text als Fallback. Für die Foundry dient die Schrift als Motiv. Alternative ist ein einheitlicher Texteinstieg. Die Matrix enthält die realen Zustände aller 51 Routen in zwei Ansichten. Die Entscheidung bleibt offen.

## Weitere Vorschläge

- Index mit N05A, alternativ Type Foundry. N05A hält den Namen kurz und bewahrt die vollständige Bezeichnung für assistive Technik.
- Oase als vierter privater Einstieg nach Streetart, Architektur und Landschaft. Weitere Motive erst nach redaktioneller Auswahl.
- Tester-Untergrenzen nach den Schriftproben. Opaque und Ulmer Fraktur .02em, Frontend .01em, Rift 0em. Dunkle Opaque-Fläche für die helle Schrift.
- Profil mit vollständigem Originalausschnitt. Für 691 CSS-Pixel bei DPR 2 wäre eine Vorlage von mindestens 1382 × 691 Pixeln sinnvoll. Die vorhandene Datei liefert 800 × 400. Bei DPR 2 begrenzt E die Darstellung auf 400 CSS-Pixel.
- Lab und System als interne Werkzeuge. Eine kuratierte öffentliche Auswahl braucht eine eigenständige Freigabe.
'''
for dest in [w,pkg]:(dest/'OWNER_DECISIONS.md').write_text(decisions)
for dest in [pkg]:
 (dest/'Code.patch').write_text(git('diff','--no-ext-diff','a19b91e','HEAD','--','src','scripts','tests','variants','content/site.json')+'\n')
 (dest/'Commits.txt').write_text(git('log','--format=%h %s','a19b91e..HEAD')+'\n')
 (dest/'Pruefung').mkdir(exist_ok=True)
 for name in ['oda-http','oda-browser','oda-matrix','oda-nojs','oda-conformity','oda-scan','oda-focus','oda-parity','oda-design','oda-wx','oda-verify','oda-distribution','retry','final-double','final-schema','final-delivery','W4-visual','W4-plates','W4-studies']:
  p=w/(name+'.log')
  if not p.exists():continue
  t=p.read_text()
  if name in ['oda-distribution','final-double','oda-verify']:t=t.splitlines()[-1]
  t=t.replace(str(w),'[Prüfordner]').replace(str(Path.cwd()),'[Projekt]')
  (dest/'Pruefung'/p.name).write_text(t)
 for p in (w/'oda').glob('*.receipt.json'):
  d=json.loads(p.read_text())
  if d['commit']==head:
   assert not any(m['errors'] for m in d['measurements'])
   (dest/'Pruefung'/(d['engine']+'.json')).write_text(json.dumps(d,ensure_ascii=False))
 for p in (w/'verified-interaction').glob('*.json'):
  shutil.copyfile(p,dest/'Pruefung'/p.name)
 for p in [w/'owner_browser.py',w/'probe.py',w/'verify_http.py',w/'film.py']:
  shutil.copyfile(p,dest/'Pruefung'/p.name)
def index(dest,private):
 contents=['<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SHAYE · ODA-01</title><style>body{background:#121214;color:#eee;font:18px/1.5 system-ui;margin:4vw}a{color:#fedb43}img{width:100%;display:block}h1{font-size:clamp(2rem,6vw,6rem);line-height:1.04}section{margin:4rem 0}nav{display:flex;flex-wrap:wrap;gap:1em}h2{font-size:1.4rem}small{color:#ccc}</style><h1>SHAYE · Variante E</h1><nav>']
 for i,site in images:
  if private and i>17:continue
  contents.append(f'<a href="#v{i}">{i:02}</a>')
 contents.append('</nav>')
 for i,site in images:
  if private and i>17:continue
  name=('Vergleiche' if private else 'Bilder')+f'/{i:02}.jpg'
  ids=', '.join(row['id'] for row,info in zip(rows,details) if f'{i:02}' in info[2].split())
  contents.append(f'<section id="v{i}"><h2>{i:02} · {html.escape(site)} <small>{ids}</small></h2><a href="{name}"><img loading="lazy" src="{name}" alt="Bildvergleich {i:02}"></a></section>')
 contents.append('</html>')
 (dest/'Vergleich.html').write_text('\n'.join(contents))
index(w,True)
index(pkg,False)
print('Vergleiche',len(images),'IDs',len(rows),'Schriften',len(fonts))
