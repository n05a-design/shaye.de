from pathlib import Path
import os,json,sys,threading,hashlib
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
sys.path.insert(0,'variants')
sys.path.insert(0,'scripts')
from build import compose
from synthetic10 import graph,inputs,authorize,claims,ROUTES,PIN,ROOT,need,render
w=Path(os.environ['R'])
out=w/'release-images'
out.mkdir(exist_ok=True)
files=inputs()
pin=json.loads(PIN.read_bytes())
authorized=authorize(files,claims(files),pin['authority'])
site=Path(os.environ["SHAYE_FIXTURE_SITE"])
result=graph(site)
need(all(result[k]==pin[k] for k in result),'release hashes')
import subprocess
ref_root=ROOT/'.local'/'r04-reference'
ref_root.mkdir()
for name,body in authorized.items():
 path=ref_root/name
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_bytes(body)
subprocess.run(['node',str(ROOT/'node_modules/astro/bin/astro.mjs'),'build'],cwd=ref_root,
 env={'HOME':str(ref_root),'PATH':os.environ['PATH'],'ASTRO_TELEMETRY_DISABLED':'1'},check=True)
ref=ref_root/'dist'
for path in ref.rglob('index.html'):
 page=BeautifulSoup(path.read_bytes(),'html.parser')
 compose(page,'E')
 path.write_text(str(page))
for path in site.rglob('index.html'):
 a=BeautifulSoup(path.read_bytes(),'html.parser')
 b=BeautifulSoup((ref/path.relative_to(site)).read_bytes(),'html.parser')
 need(a.title.text==b.title.text and a.select_one('style.composition').text==b.select_one('style.composition').text,'title/styles')
 need(a.body==b.body,'markup parity')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
servers=[ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=x)) for x in (site,ref)]
for server in servers:threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width,theme in [(390,'dark'),(1440,'light')]:
  pages=[b.new_page(viewport=dict(width=width,height=900),color_scheme=theme,reduced_motion='reduce') for _ in servers]
  for page in pages:
   page.route("**/*",lambda req:req.continue_() if req.request.url.startswith("http://127.0.0.1:") else req.abort())
  for route in sorted(ROUTES):
   imgs=[]
   for i,(p,server) in enumerate(zip(pages,servers)):
    base='http://127.0.0.1:'+str(server.server_port)
    need(p.goto(base+route).status==200,route)
    p.evaluate("document.fonts.ready")
    p.evaluate("()=>Promise.all([...document.images].filter(e=>e.offsetWidth).map(e=>{e.loading='eager';return e.decode()}))")
    need(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(route,width))
    need(p.locator('h1').count()==1,route)
    if route=='/':
     p.locator('[data-slide="1"]').click()
     need(p.locator('.slide:visible a').get_attribute('href')=='/oase/','case slide')
     p.locator('.slide:visible img').evaluate("e=>e.loading='eager'")
     p.wait_for_function("()=>{const img=document.querySelector('.slide:not([hidden]) img');return img?.complete&&img.naturalWidth>0}")
     p.locator('.slide:visible img').evaluate("e=>e.decode()")
    if route=='/type/':p.locator('#menu').click()
    p.evaluate("async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}")
    p.wait_for_timeout(200)
    imgs.append(p.screenshot(animations='disabled'))
   if imgs[0]!=imgs[1]:
    for j,img in enumerate(imgs):(out/f'error-{j}.png').write_bytes(img)
   need(imgs[0]==imgs[1],(route,width,'render drift'))
   if route in ('/','/type/','/oase/','/blog/','/rift/','/architektur/'):
    (out/(route.strip('/').replace('/','-')+'-'+str(width)+'.png')).write_bytes(imgs[0])
   print(width,route,hashlib.sha256(imgs[0]).hexdigest(),flush=True)
  for p in pages:p.close()
 b.close()
for server in servers:server.shutdown()
