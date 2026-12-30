from playwright.sync_api import sync_playwright
from pathlib import Path
import os
F=Path(os.environ['F'])
with sync_playwright() as pw:
 b=pw.chromium.launch()
 p=b.new_page(reduced_motion="reduce")
 for route,selector in [('','main h1'),('fotografie/','.intro h1'),('oase/','main h1'),('about/','main h1'),('projects/','.softindex a b'),('rift/','.tester textarea'),('architektur/','.gallery figure img'),('kontakt/','.contact-pill'),('','header #primary a[href="/work/"]')]:
  p.goto('http://127.0.0.1:4364/'+route)
  if 'header' in selector:p.click('#menu')
  e=p.locator(selector).first
  if not e.count():print('absent',route,selector);continue
  if selector.endswith('img'):e.evaluate("e=>e.style.aspectRatio='1/3'")
  elif selector.endswith('textarea'):e.fill('Ausstellung und visuelle Identität '*6)
  elif route!='kontakt/':e.evaluate("e=>e.append(' für zeitgenössische Gestaltung und visuelle Kommunikation')")
  p.evaluate("document.fonts.ready")
  for w,h in [(320,640),(430,932),(844,390),(1024,768),(1440,900),(2560,1080)]:
   p.set_viewport_size(dict(width=w,height=h))
   ov=p.evaluate('document.documentElement.scrollWidth-innerWidth')
   if ov>1:print(route,selector,w,ov)
  print('checked',selector)
 p.goto('http://127.0.0.1:4365/system/')
 p.set_viewport_size(dict(width=1320,height=880))
 p.wait_for_selector('.rv-proof')
 p.evaluate('document.fonts.ready')
 for name,sel in [('hub','#sichtung'),('families','#familien'),('protocol','#nachabnahme')]:
  p.locator(sel).evaluate("e=>e.scrollIntoView()")
  p.wait_for_timeout(500)
  p.screenshot(path=F/(name+'.png'))
