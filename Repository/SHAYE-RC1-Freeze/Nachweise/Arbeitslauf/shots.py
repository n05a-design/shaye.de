from playwright.sync_api import sync_playwright
import os,subprocess,sys
from pathlib import Path
F=Path(os.environ['F'])
old=subprocess.Popen([sys.executable,'scripts/serve_rc1.py',os.environ['O']+'/site-private','4371'])
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  p=b.new_page(viewport=dict(width=1320,height=880))
  for i,url in [(8,'architektur/#strecke'),(9,''),(11,'work/'),(17,'ulmer-fraktur/#probe'),(20,'architektur/'),(7,'rift/#probe'),(11,'work/')]:
   new=i==7 or i==11 and (F/'proof/vor-11.png').exists()
   p.goto(f'http://127.0.0.1:{4364 if new else 4371}/'+url)
   p.evaluate('document.fonts.ready')
   if i==9:p.click('#menu')
   if '#' in url and p.locator('#'+url.split('#')[1]).count():p.locator('#'+url.split('#')[1]).evaluate('e=>e.scrollIntoView({behavior:"instant"})')
   p.wait_for_timeout(350)
   p.screenshot(path=F/'proof'/f'{"neu" if new else "vor"}-{i}.png')
  p.goto('http://127.0.0.1:4365/system/')
  p.wait_for_timeout(500)
  print(p.locator('#rv-reference').inner_text(),p.locator('.rv-proof').count())
  p.screenshot(path=F/'system.png')
  p.goto('http://127.0.0.1:4365/system/#nachabnahme')
  p.wait_for_timeout(750)
  p.screenshot(path=F/'review.png')
finally:old.terminate();old.wait()
