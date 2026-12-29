import os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
root=Path(os.environ['R'])
base='http://127.0.0.1:4350'
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for js in (False,True):
  p=b.new_page(viewport=dict(width=390,height=844),java_script_enabled=js,reduced_motion='reduce')
  count=0
  for path in sorted((root/'preview2/R').glob('*/index.html')):
   doc=BeautifulSoup(path.read_bytes(),'html.parser')
   if doc.body['data-page']!='case':continue
   p.goto(base+'/'+path.parent.name+'/')
   p.evaluate('document.fonts.ready')
   for f in doc.select('#strecke figure[data-asset]'):
    count+=1
    target=f['id']
    p.goto(base+'/'+path.parent.name+'/#'+target)
    p.wait_for_timeout(40)
    state=p.evaluate('''()=>{const t=document.querySelector(':target');if(!t)return null;let y=t.getBoundingClientRect().top;return [t.id,y, t.className]}''')
    if not state or state[0]!=target or state[1]<-1 or state[1]>=844:raise ValueError((path.parent.name,target,state))
  print('PASS deep links',count,js)
  p.close()
 b.close()
