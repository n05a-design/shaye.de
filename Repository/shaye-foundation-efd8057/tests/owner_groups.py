from pathlib import Path
import json,sys,tempfile
from playwright.sync_api import sync_playwright
with sync_playwright() as pw, tempfile.TemporaryDirectory() as temp:
 b=pw.chromium.launch(channel='chrome',headless=True)
 print(b.version)
 p=b.new_page(viewport={'width':360,'height':780})
 errors=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 p.goto(Path(sys.argv[1]).resolve().as_uri())
 assert p.locator('#roles textarea').count()==12
 p.locator('#roles summary').click()
 p.locator('[name=role-oase]').fill('TEST')
 p.locator('#results details').last.locator('summary').focus()
 assert p.evaluate("document.activeElement.getBoundingClientRect().bottom<=innerHeight")
 p.locator('#groups #next').click()
 assert 'Seite 2' in p.inner_text('#groups #progress')
 p.locator('#groups #prev').click()
 p.locator('#groups #filter').fill('oase')
 print(p.inner_text('#groups #progress'))
 p.locator('#groups #filter').fill('m-')
 p.locator('#results summary').first.click()
 p.locator('#results img').first.evaluate('i=>i.decode()')
 p.locator('#groups #filter').fill('')
 p.select_option('#groups #groupFilter','open')
 p.locator('#results summary').first.click()
 assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
 for t in p.locator('#results details[open] > label textarea').all():t.fill('SYNTHETIC TEST')
 sel=p.locator('#results details[open] article select').first
 sel.select_option('except')
 p.select_option('#groups #groupFilter','except')
 print(p.inner_text('#groups #progress'))
 with p.expect_download() as event:p.click('#groups #saveDraft')
 f=Path(temp)/'test.json'
 event.value.save_as(f)
 d=json.loads(f.read_bytes())
 assert d['status']=='DRAFT' and d['release']=='HOLD' and d['approvals']==0
 p.reload()
 for change in [{'status':'APPROVED'},{'registerDigest':'bad'},{'approvals':1}]:
  f.write_text(json.dumps(d|change))
  p.set_input_files('#groups #loadDraft',f)
  p.wait_for_function("document.querySelector('#groups #feedback').textContent.includes('blockiert')")
  p.reload()
 f.write_text(json.dumps(d))
 p.set_input_files('#groups #loadDraft',f)
 p.wait_for_function("document.querySelector('#groups #feedback').textContent.includes('geladen')")
 assert p.locator('[name=role-oase]').input_value()=='TEST'
 assert '1 Ausnahmen' in p.inner_text('#groups #progress')
 p.set_input_files('#groups #loadDraft',f)
 p.wait_for_function("document.querySelector('#groups #feedback').textContent.includes('blockiert')")
 assert not errors,errors
 print('PASS pagination, filter, exception, mobile, download, draft reload, 4 blocked imports')
 b.close()
