from pathlib import Path
import csv,os,json,gzip,ssl,hashlib
from urllib.parse import urlsplit
from http.client import HTTPSConnection
from bs4 import BeautifulSoup
w=Path(os.environ['R'])
m=json.load(open(w/'PRIVATE-Manifest.json'))
routes=set(m['snapshot']['routes'])
files=m['outputs']
ctx=ssl.create_default_context(cafile=str(w/'loopback.crt'))
conn=HTTPSConnection('127.0.0.1',4454,context=ctx,timeout=10)
def get(path,status=200,headers={}):
 conn.request('GET',path,headers=headers)
 r=conn.getresponse()
 data=r.read()
 assert r.status==status,(path,status,r.status)
 assert r.getheader('Cache-Control')=='no-store' and r.getheader('X-Robots-Tag')=='noindex, nofollow',path
 return r,data
def verify(data,key):
 assert hashlib.sha256(data).hexdigest()==files[key],key
for path in sorted(routes):
 r,data=get(path)
 verify(data,path[1:]+'index.html')
 doc=BeautifulSoup(data,'html.parser')
 assert doc.select_one('link[rel=canonical]')['href']=='https://preview.invalid'+path
 assert doc.select_one('meta[name=robots]')['content']=='noindex,nofollow'
 assert not doc.select('[data-study],.owner-comparison')
print('PASS TLS',conn.sock.version(),len(routes),'routes, canonical, no-store, noindex')
for path in ['/robots.txt','/sitemap.xml','/work/index.html','/%77ork/']:
 r,data=get(path)
 verify(data,'work/index.html' if 'work' in path or '%77' in path else path[1:])
assert get('/robots.txt')[1]==b'User-agent: *\nDisallow: /\n'
assert {x.text for x in BeautifulSoup(get('/sitemap.xml')[1],'html.parser').select('loc')}=={'https://preview.invalid'+r for r in routes}
for ext in ['.html','.css','.js','.xml','.txt','.woff2','.webp','.webm']:
 key=next(k for k in files if k.endswith(ext))
 resp,data=get('/'+key,headers={'Accept-Encoding':'gzip'})
 if resp.getheader('Content-Encoding')=='gzip':
  assert ext in ('.html','.css','.js','.xml','.txt')
  data=gzip.decompress(data)
  assert 'Accept-Encoding' in resp.getheader('Vary')
 verify(data,key)
 print('PASS',ext,resp.getheader('Content-Encoding') or 'identity')
for path in ['/WORK/','/Work/','/unknown/','/lab/','/system/','/studio/','/review/','/.local/catalog.json','/.git/config','/variants/','/audit/','/media/']:
 r,data=get(path,200 if path in ('/WORK/','/Work/') else 404)
 verify(data,'work/index.html' if path in ('/WORK/','/Work/') else '404.html')
print('PASS case, missing, excluded paths, no directory listing')
for key in files:
 if key.endswith('.webm'):
  r,data=get('/'+key,206,{'Range':'bytes=32-95'})
  assert data==(w/'site-private'/key).read_bytes()[32:96]
  assert r.getheader('Content-Range').startswith('bytes 32-95/')
print('PASS seven video ranges')
rows=list(csv.DictReader(open('.local/url_matrix.csv',encoding='utf-8-sig')))
out=[]
for row in rows:
 a=row['candidate']
 path=row['candidate_path']
 t=row['candidate_target']
 scheme=row['legacy_scheme']
 quote=row['legacy_url']
 current=t if t in routes or t[1:] in files else ''
 if not current and row['private_preview'] in routes and a not in ('PROTECTED','EXTERNAL'):current=row['private_preview']
 if a in ('EXTERNAL','PROTECTED'):current=''
 if a=='KEEP' and not current:action='Intern · ausgeschlossen'
 elif a=='KEEP':action='Direkt'
 elif a=='301':action='301 prüfen' if current else 'Ziel fehlt · prüfen'
 elif a=='410':action='Entfernung prüfen'
 else:action='Außerhalb des Portfolios'
 direct='Ja' if a=='KEEP' and current else 'Nein'
 decision='Ausgeschlossen' if a in ('PROTECTED','EXTERNAL') or action.startswith('Intern') else 'Offen'
 test='Nicht aufgerufen'
 if a=='301' and scheme=='https' and path.rstrip('/')+'/'==current and current in routes:
  res,data=get(path,301)
  assert urlsplit(res.getheader('Location')).path==current
  test='Lokal 301 über DirectorySlash'
 if a=='KEEP' and current:test='Lokal 200'
 out.append([quote,current,row['status'],row['reason'],a,direct,action,decision,test,'HOLD'])
with (w/'URL-Register.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f,delimiter=';')
 writer.writerow(['Historische URL','E-Ziel','Zuordnung','Begründung','Kandidat','Direkt','Maßnahme','Entscheidung','Lokale Probe','Release'])
 writer.writerows(out)
from collections import Counter
print('PASS',len(out),Counter(x[8] for x in out),Counter(x[6] for x in out))
