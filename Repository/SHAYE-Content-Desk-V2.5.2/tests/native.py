#!/usr/bin/env python3
"""Probe actual file:// and loopback HTTP, including byte-exact persisted metadata and deletion."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from browser_support import chromium_options
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json,hashlib,tempfile,shutil
r=Path(__file__).resolve().parents[1];h=r/'SHAYE-Content-Desk-V2.5.2.html';out={}
with tempfile.TemporaryDirectory() as d:
 path=Path(d)/'index.html';shutil.copyfile(h,path);server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=d));Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as pw:
   try:b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox'])
   except Exception as e:out={k:{'status':'BLOCKED','detail':'Chromium launch unavailable: '+str(e)[:800]} for k in ('file','http')}
   else:
    try:
     for name,url in [('file',path.as_uri()),('http',f'http://127.0.0.1:{server.server_port}/index.html')]:
      c=b.new_context();p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept())
      try:
       p.goto(url,timeout=10000);expect(p.locator('#projects')).to_be_visible(timeout=5000)
       p.locator('#enableStorage').click();assert p.evaluate('storageEnabled')
       p.evaluate("state.fields.title='Synthetic native metadata';renderAll();showPanel('projects',false)")
       p.locator('#persistWorkspace').click();raw=p.evaluate('localStorage.getItem(STORAGE_KEY)');assert raw and json.loads(raw)['projects'][0]['draft']['fields']['title']=='Synthetic native metadata'
       p.reload();p.locator('#enableStorage').click();assert p.evaluate('storageEnabled && state.fields.title==="Synthetic native metadata"');assert p.evaluate('localStorage.getItem(STORAGE_KEY)')==raw
       p.locator('#forgetStorage').click();assert p.evaluate('!storageEnabled && localStorage.getItem(STORAGE_KEY)===null');assert p.evaluate('state.fields.title')=='Synthetic native metadata'
       p.reload();assert p.evaluate('localStorage.getItem(STORAGE_KEY)===null');assert not errors,errors
       out[name]={'status':'PASS','version':b.version,'detail':'Native browser navigation, explicit metadata save, exact stored JSON and title after reload, explicit deletion and absence after second reload.'}
      except Exception as e:out[name]={'status':'BLOCKED' if 'ERR_BLOCKED_BY_ADMINISTRATOR' in str(e) else 'FAIL','detail':str(e)[:800]}
      finally:c.close()
    finally:b.close()
 finally:server.shutdown()
(r/'evidence/native-results.json').write_text(json.dumps({'sha256':hashlib.sha256(h.read_bytes()).hexdigest(),'results':out},indent=2));print(out)
if any(x['status']=='FAIL' for x in out.values()):raise SystemExit(1)
