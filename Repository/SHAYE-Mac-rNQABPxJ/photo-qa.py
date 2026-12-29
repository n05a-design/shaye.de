from pathlib import Path
import json,sys,subprocess,os,time,socket,urllib.request as u
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path.cwd()/'scripts'))
from intake import intake,need
src=Path('.local/inbox/test')
src.mkdir(parents=True)
photos=[]
for i in range(3):
 name=f'test{i}.png'
 Image.new('RGB',(800,480),(50,i*80,50)).save(src/name)
 photos.append(dict(file=name,alt=f'Motiv {i}',caption=f'Bild {i}',rightsBasis='fixture',selected=True))
(src/'series.json').write_text(json.dumps(dict(id='test-aufnahme',title='Aufnahme',summary='Test',photos=photos)))
r=intake('test',fixture=True)
base=Path('.local/intake-'+r['key'])
with sync_playwright() as pw:
 b=pw.chromium.launch()
 p=b.new_page()
 p.goto((base/'selection.html').resolve().as_uri())
 need(p.locator('img').count()==3,'images')
 p.locator('input').last.uncheck()
 with p.expect_download() as save:p.click('button')
 spec=json.loads(save.value.path().read_bytes())
 need([a['selected'] for a in spec['photos']]==[True,True,False],'export')
 b.close()
with socket.socket() as s:
 s.bind(('127.0.0.1',0));port=s.getsockname()[1]
url='http://127.0.0.1:'+str(port)
env=dict(os.environ,SHAYE_INTAKE=r['key'],STUDIO_PORT=str(port))
def request(route,data=None):
 headers={'X-Studio-Read':'1'}
 if data:headers.update({'Content-Type':'application/json','Origin':url,'X-Studio':state['token']})
 with u.urlopen(u.Request(url+'/'+route,headers=headers,data=json.dumps(data).encode() if data else None),timeout=30) as resp:return json.load(resp)
for i in range(2):
 server=subprocess.Popen(['node','studio/server.mjs'],env=env)
 try:
  for _ in range(50):
   try: state=request('data');break
   except u.URLError:time.sleep(.1)
  series=state['draft']['series']['test-aufnahme']
  key=next(iter(series))
  if not i:
   series[key]='Bearbeitete Bildunterschrift'
   saved=request('save',dict(revision=state['revision'],draft=state['draft']))
  else:
   need(state['revision']==saved['revision'] and series[key]=='Bearbeitete Bildunterschrift','revision')
   preview=request('preview',dict(revision=state['revision'],draft=state['draft']))
   with u.urlopen(preview['url']+'test-aufnahme/') as f:html=f.read().decode()
   need('Bearbeitete Bildunterschrift' in html and 'Motiv 0' in html,'preview')
 finally:
  server.terminate();server.wait(timeout=10)
print('PASS synthetic photo selection, JSON download, Studio save, restart, revision, caption and alt in preview')
