from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json
out=Path(__file__).parent/sys.argv[1]
out.mkdir(exist_ok=True)
views=['/ .manifest','/ .photo-strip','/ .signoff','/ .signoff:hover','/ .hero','/opaque/ .tester','/type/ #primary','/frontend-magazin/ .lead h1:hover','/ .cover-page>h1','/shaye-design/ .statement','/work/ #auswahl','/fotografie/ .intro','/about/ .profile-intro','/opaque/ #tafel-1','/oase/ .palette','/ .home-selected .grid','/architektur/ .intro','/digitale-skulptur/ .clips','/oase/ .lead','/blog/ .grid','/blog/design-thinking/ .intro','/rift/ .tester','/system/ .intro','/frontend-magazin/ .lead','/shaye-design/ .process','/architektur/ .gallery','/work/ .grid','/lab/ .intro','/projects/ .softindex','/ .manifest','/opaque/ .gallery','/ .word','/ .cover-page>div','/oase/ .module.type','/digitale-skulptur/ .lead','/rift/ .gallery']
with sync_playwright() as pw:
 b=pw.chromium.launch()
 print(b.version)
 for width,theme in [(1440,'dark'),(390,'light'),(1440,'light')]:
  p=b.new_page(viewport={'width':width,'height':930},color_scheme=theme,device_scale_factor=1)
  data=[]
  for i,s in enumerate(views,1):
   if i not in (8,14,24,31): continue
   route,sel=s.split(' ',1)
   p.goto('http://127.0.0.1:4332'+route)
   if i==7:p.locator('#menu').click()
   if i==5:p.locator('[data-slide="1"]').click()
   if i==6:p.locator('[name=tracking]').press('Home')
   loc=p.locator(sel.replace(':hover','')).first
   if not loc.count(): print('missing',s);continue
   loc.scroll_into_view_if_needed()
   loc.evaluate('e=>Promise.all([...e.querySelectorAll("img")].filter(i=>i.offsetWidth).map(i=>{i.loading="eager";return i.decode()}))')
   if ':hover' in sel or i==32:p.locator('.switch' if i==32 else sel.replace(':hover','')).first.hover()
   p.evaluate('document.fonts.ready')
   p.wait_for_timeout(560)
   loc.evaluate('e=>e.scrollIntoView({block:"center"})')
   data.append([i,s,loc.evaluate('''e=>[e,...e.querySelectorAll("h1,h2,h3,a,img,video,p,textarea")].map(x=>{let s=getComputedStyle(x),r=x.getBoundingClientRect();return [x.tagName,x.textContent.trim().slice(0,40),s.fontFamily,s.fontVariationSettings,s.letterSpacing,s.fontSize,s.lineHeight,s.backgroundColor,s.objectFit,x.currentSrc,x.naturalWidth,x.naturalHeight,r.x,r.y,r.width,r.height,x.scrollWidth]})''')])
   p.screenshot(path=out/f'{i:02}-{width}-{theme}.jpg',quality=90)
   if i==18:
    print(p.locator('video').first.evaluate('''async v=>{await v.play();await new Promise(r=>setTimeout(r,350));return [v.currentTime,v.poster,v.controls,v.muted]}'''))
  (out/f'{width}-{theme}.json').write_text(json.dumps(data,ensure_ascii=False))
  p.close()
 b.close()
