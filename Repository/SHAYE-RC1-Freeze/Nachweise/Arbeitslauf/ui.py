from playwright.sync_api import sync_playwright
from pathlib import Path
import os,json
F=Path(os.environ['F'])
with sync_playwright() as pw:
 for engine in ('chromium','firefox','webkit'):
  b=getattr(pw,engine).launch()
  p=b.new_page(color_scheme='dark',reduced_motion='reduce')
  err=[]
  p.on('pageerror',lambda e:err.append(str(e)))
  p.goto('http://127.0.0.1:4365/system/')
  p.wait_for_selector('.rv-proof')
  p.evaluate('document.fonts.ready')
  for w in [320,390,430,768,1024,1440,1920,2560]:
   p.set_viewport_size(dict(width=w,height=780 if w!=768 else 432))
   if w!=2560:p.select_option('#rv-width',str(w))
   print(engine,w,p.evaluate("document.documentElement.scrollWidth"),p.locator('.rv-scroll iframe').evaluate("e=>e.offsetWidth"),flush=True)
  p.set_viewport_size(dict(width=390,height=844))
  p.select_option('[data-reaccept-status="OA-RC1-01"]','korrektur')
  p.locator('#nachabnahme textarea').first.fill('Langer Text '*80)
  p.click('.rv-tools button:first-child')
  p.locator('[data-finding="NEU-1"] input').first.fill('Mobil')
  p.reload()
  p.wait_for_selector('[data-finding="NEU-1"]')
  with p.expect_download() as download:p.click('.rv-tools button:nth-child(2)')
  result=json.loads(download.value.path().read_bytes())['punkte']
  assert len(result)==24 and result[-1]['punkt']=='Mobil' and result[0]['status']=='KORREKTUR' and result[0]['datum'] and len(result[0]['wunsch'])>800
  assert not err,err
  if engine=='chromium':
   p.add_script_tag(path='node_modules/axe-core/axe.min.js')
   print('axe',p.evaluate("""async()=> (await axe.run({include:['#sichtung','#nachabnahme']})).violations.map(v=>[v.id,v.nodes[0].target])"""))
   for a in p.locator('.rv-proof a,.reacceptance-actions a').evaluate_all("aa=>aa.map(a=>a.href)"):assert p.request.head(a).ok,a
  print(engine,'roundtrip OK',flush=True)
  b.close()
