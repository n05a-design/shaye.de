from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image,ImageChops
from io import BytesIO
import os,json,hashlib
w=Path(os.environ['R'])
m=json.load(open(w/'private2-manifest.json'))
out=w/'paired-test'
out.mkdir(exist_ok=True)
rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width,theme in [(390,'dark'),(1440,'light')]:
  pages=[b.new_page(viewport=dict(width=width,height=890),color_scheme=theme,reduced_motion='reduce') for port in (4333,4353)]
  for route in ['/suche/']:
   images=[]
   for port,p in zip((4333,4353),pages):
    p.goto('http://127.0.0.1:'+str(port)+route)
    p.evaluate("async()=>{await document.fonts.ready;await Promise.all([...document.images].filter(i=>i.offsetWidth).map(i=>{i.loading='eager';return i.decode()}));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}")
    p.wait_for_timeout(160)
    images.append(p.screenshot(animations='disabled'))
   diff=ImageChops.difference(*(Image.open(BytesIO(img)).convert('RGB') for img in images))
   box=diff.getbbox()
   row=dict(route=route,width=width,box=box,hashes=[hashlib.sha256(i).hexdigest() for i in images])
   if box:
    name=route.strip('/').replace('/','-')+'-'+str(width)
    for j,img in enumerate(images):(out/(name+'-'+str(j)+'.png')).write_bytes(img)
    diff.save(out/(name+'-diff.png'))
    print(route,width,box,flush=True)
    row['parts']=[p.evaluate('''() => [...document.querySelectorAll('main h1,main h2,main li,main option,main input,main select,main article,main a,footer,footer span,footer a')].filter(e=>e.offsetWidth).map(e=>[e.tagName,e.textContent.trim().slice(0,40),...['x','y','width','height'].map(k=>Math.round(e.getBoundingClientRect()[k]))])''') for p in pages]
    for p in pages:
     if route=='/suche/':
      print('search',p.locator('.finder output').inner_text(),p.locator('.finder [data-kind=Lab]').count(),p.locator('.finder output').bounding_box())
     p.evaluate('''()=>{for(const e of document.querySelectorAll('header a[href="/lab/"],footer a[href="/system/"],[data-kind="Lab"],option[value="Lab"]'))e.remove();document.querySelector('footer span').textContent='SHAYE · Privat · HOLD';if(location.pathname==='/suche/')document.querySelector('.finder output').textContent=document.querySelectorAll('.finder a').length+' Treffer';if(location.pathname==='/downloads/')for(const e of document.querySelectorAll('main li'))e.remove()}''')
    matched=[p.screenshot(animations='disabled') for p in pages]
    row['after']=ImageChops.difference(*(Image.open(BytesIO(img)).convert('RGB') for img in matched)).getbbox()
    print('normalized',row['after'],flush=True)
   rows.append(row)
  for p in pages:p.close()
 b.close()
(w/'parity-search.json').write_text(json.dumps(rows,ensure_ascii=False))
print(len(rows),sum(not r['box'] for r in rows))
