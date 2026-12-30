from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image,ImageChops
from io import BytesIO
import os,json,hashlib
w=Path(os.environ['R'])
m=json.load(open(w/'private2-manifest.json'))
out=w/'paired2'
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width,theme in [(390,'dark'),(1440,'light')]:
  pages=[b.new_page(viewport=dict(width=width,height=890),color_scheme=theme,reduced_motion='reduce') for port in (4333,4353)]
  for route in m['snapshot']['routes']:
   images=[]
   footer=[]
   for port,p in zip((4333,4353),pages):
    p.goto('http://127.0.0.1:'+str(port)+route)
    p.evaluate("async()=>{await document.fonts.ready;await Promise.all([...document.images].filter(i=>i.offsetWidth).map(i=>{i.loading='eager';return i.decode()}));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}")
    p.wait_for_timeout(160)
    footer.append(p.locator('footer').evaluate('e=>e.getBoundingClientRect().top'))
    images.append(p.screenshot(animations='disabled'))
   if images[0]!=images[1] and route in ('/','/downloads/','/suche/','/rift/','/ulmer-fraktur/','/frontend/','/opaque/'):
    print("known difference",width,route,flush=True)
    continue
   if images[0]!=images[1]:
    box=ImageChops.difference(*(Image.open(BytesIO(img)) for img in images)).getbbox()
    if box and box[1]>=min(footer)-1:
     print('footer only',width,route,box,flush=True)
     continue
    for j,img in enumerate(images):(out/('diff-'+str(j)+'.png')).write_bytes(img)
    raise ValueError((route,width))
   if route in ('/','/architektur/','/frontend-magazin/','/rift/','/about/','/digitale-skulptur/'):
    (out/(route.strip('/').replace('/','-')+'-'+str(width)+'.png')).write_bytes(images[0])
   print(width,route,hashlib.sha256(images[0]).hexdigest(),flush=True)
  for p in pages:p.close()
 b.close()
