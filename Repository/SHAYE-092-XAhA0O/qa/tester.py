from playwright.sync_api import sync_playwright
from pathlib import Path
import os,json
root=Path(os.environ['R'])
with sync_playwright() as pw:
 for engine in ('chromium','webkit'):
  b=getattr(pw,engine).launch()
  p=b.new_page(viewport=dict(width=390,height=844),has_touch=True,color_scheme='dark')
  p.goto('http://127.0.0.1:4330/rift/')
  p.evaluate("document.fonts.ready")
  warning=p.get_by_text('Experimentelle Achsen.',exact=False)
  assert warning.is_visible()
  selector=p.locator('.tester select')
  for i in range(selector.locator('option').count()):
   selector.select_option(index=i)
   text=p.locator('.tester textarea')
   text.fill('ÄÖÜ äöü ß 25 fl fi Kontakt')
   for a in p.locator('.tester .axes input').all():
    a.press('End')
    assert a.input_value()==a.get_attribute('max')
   tracking=p.locator('.tester [name=tracking]')
   tracking.press('End')
   assert tracking.input_value()=='0.2'
   p.locator('.tester button[type=reset]').tap()
   p.wait_for_timeout(120)
   assert selector.evaluate('e=>e.selectedIndex')==0
   assert tracking.input_value()=='0'
   assert p.locator('.tester .axes input').evaluate_all('a=>a.every(e=>Number(e.value)===JSON.parse(document.querySelector(".tester select").selectedOptions[0].dataset.axes)[e.name][1])')
   print(engine,i,'reset',text.input_value(),flush=True)
  b.close()
