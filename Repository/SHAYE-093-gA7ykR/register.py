from pathlib import Path
import json,csv,os,collections,shutil,hashlib
from bs4 import BeautifulSoup
w=Path(os.environ['R'])
old=Path('/Users/shaye/SHAYE-092-XAhA0O')
def read(p):return json.loads(Path(p).read_bytes())
def csvout(name,header,rows):
 with (w/name).open('w',encoding='utf-8-sig',newline='') as f:
  x=csv.writer(f,delimiter=';')
  x.writerow(header)
  x.writerows(rows)
db=read('.local/catalog.json')
c={p.stem:read(p) for p in Path("content").glob("*.json")}
m=read(w/'private2-manifest.json')
a=read(next((w/'rights/.local').glob('attribution-*.json')))
rows=read(w/'rights/.local/living/uses09.json')
uses={x['useId']:x for x in rows}
assert len(a['origins'])==265 and a['overview']['exceptionGroups']==60
imgs=set(db['media'])-set(a['origins'])
fonts={x['id'] for x in db['variants']}-set(a['origins'])
assert len(imgs)==17 and len(fonts)==8 and len(db['downloads'])==7
print('unassigned',len(imgs),len(fonts),'shots',len(imgs & set(db['shots'].values())))
groups=collections.defaultdict(list)
for key,x in a['links'].items():
 if x['exception']:
  u=uses[key]
  groups[u['assetId'] or u['subjectId']].append((key,x,u))
assert len(groups)==60
assets={x['id']:x for x in [*db['media'].values(),*db['variants'],*db['videos'],*db['downloads']]}
rights=[]
for id,items in sorted(groups.items()):
 src=assets.get(id,{})
 reasons=sorted({x['reason'] for k,x,u in items})
 roles=sorted({u['role'].split('.')[0] for k,x,u in items})
 if id in db['shots'].values():reasons.append('Software-Screenshot')
 rights.append([id,src.get("original",src.get("name","")),src.get("sha256",""),', '.join(reasons),', '.join(roles),', '.join(sorted({u['route'] for k,x,u in items})),len(items),'GESPERRT' if id in {x['id'] for x in db['downloads']} else 'OFFEN',''])
csvout('Freigaberegister.csv',['ID','Quelle','SHA-256','Zu prüfen','Verwendung','Routen','Positionen','Status','Beleg und Bedingung'],rights)
csvout('Nutzungen.csv',['ID','Nutzung','Route','Rolle','Quellhash','Inhaltshash','Prüfgrund'],[[id,k,u['route'],u['role'],u['sourceHash'],u['contentHash'],x['reason']] for id,items in groups.items() for k,x,u in items])
pages={'/'+p['slug']+'/':p for p in db['pages']}
projects={'/projects/'+p['id']+'/':p for p in c['projects']}
out=[]
for route in m['snapshot']['routes']:
 p=pages.get(route,projects.get(route,{}))
 kind=p.get('kind','Software' if route in projects else 'Übersicht')
 title=p.get('title') or BeautifulSoup((w/'static2'/(route[1:]+'index.html')).read_bytes(),'html.parser').title.text
 state='Vorschau · offen'
 todo='Auswahl, Navigation und Texte sichten'
 source='site.json'
 if kind=='case':
  e=c['editorial'][p['id']]
  state=e['originStatus']
  todo='Herkunft und Text bestätigen'
  if not e['roleConfirmed']:todo+='; Rolle und Verantwortung klären'
  if not e['outcomeConfirmed']:todo+='; Ergebnis belegen oder weglassen'
  source='editorial.json · layouts.json'
 elif kind=='post':
  source='journal.json'
  todo='Archivtext, Schlagworte und Bildrechte prüfen'
  if 'styleguide' in route:todo+='; fehlende Tafeln 8–12 klären'
 elif kind=='Software':
  source='projects.json · software.json'
  todo='Beschreibung, Version, Screenshot, Linkbelege, Einsatzgrenzen und Materialien prüfen'
  state='Marketing fehlt' if not p.get('marketing') else p['marketing']['editorial']
 elif kind=='family':
  source='site.json'
  todo='Webfont-Einsatz und Schriftinformationen prüfen'
 elif kind=='series':
  source='captions.json · site.json'
  todo='Bildfolge, Bildbeschreibungen und Personenrechte prüfen'
 elif route in ('/about/','/tim/'):
  source='profile.json'
  todo='Profiltext, Portrait und berufliche Angaben bestätigen. Keine Einträge zu Laufbahn, Ausbildung, Kenntnissen und Verantwortung.'
 elif route=='/kontakt/':
  source='profile.json'
  todo='E-Mail und Kontakttext bestätigen'
 elif route=='/recht/':
  source='Eigentümerbeleg'
  todo='Impressum und Datenschutz fehlen für öffentliches Profil'
 elif route=='/downloads/':
  source='Katalog'
  todo='Sieben gesperrte Archive ausgeschlossen lassen. Externe Links einzeln prüfen.'
 out.append([route,title,kind,state,p.get('stage',''),todo,source])
csvout('Redaktion.csv',['Route','Titel','Typ','Redaktion','Katalogstatus','Aufgabe','Pflege'],out)
csvout('PRIVATE-Dateiliste.csv',['Datei','Bytes','SHA256'],[[k,(w/'static2'/k).stat().st_size,v] for k,v in sorted(m['outputs'].items())])
print(len(out),len(rights),sum(len(x) for x in groups.values()))
shutil.copyfile(old/'Entscheidungen.md',w/'Entscheidungen.md')
with (w/'Entscheidungen.md').open('a') as f:
 f.write('''

## Redaktion, Rechte und Betrieb

Die [Redaktion](Redaktion.csv) führt alle 44 Seiten. Die Herkunft der zwölf Case Studies ist offen. Die [Ausnahmen](Freigaberegister.csv) verweisen auf [Einzelverwendungen](Nutzungen.csv). Für jede Ausnahme Beleg, erlaubte Verwendung und Bedingungen festhalten. Die Eigentümererklärung bleibt auf den belegten historischen Umfang beschränkt. Keine Freigabe über dieses Arbeitsblatt.

Die [Projektablage](Projektablage.md) erfordert eine getrennte Entscheidung über die öffentlich sichtbaren QA-Daten. Für die spätere Website Zielhost, Impressum, Datenschutz, konkrete Ausgabe und Upload gesondert bestätigen. Die aktuelle Upload-Liste ist leer.
''')
p=w/'Entscheidungen.md'
p.write_text(p.read_text().replace('4330','4333'))
