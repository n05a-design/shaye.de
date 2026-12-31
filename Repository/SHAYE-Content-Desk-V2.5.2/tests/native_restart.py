#!/usr/bin/env python3
"""Native persistent-profile restart test. Synthetic data, temporary profiles, same local origin; no user profile."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,hashlib,tempfile,shutil,json,base64
R=Path(__file__).resolve().parents[1];H=R/'SHAYE-Content-Desk-V2.5.2.html';out={}
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0uYAAAAASUVORK5CYII=')
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
with tempfile.TemporaryDirectory(prefix='shaye-native-restart-') as d:
 root=Path(d);web=root/'web';web.mkdir();path=web/'index.html';shutil.copyfile(H,path);server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=web));Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as pw:
   for engine in ('chromium','firefox','webkit'):
    bt=getattr(pw,engine);explicit=os.environ.get({'chromium':'CHROMIUM','firefox':'SHAYE_FIREFOX','webkit':'SHAYE_WEBKIT'}[engine]);binary=explicit or ('/usr/bin/chromium' if engine=='chromium' and Path('/usr/bin/chromium').exists() else bt.executable_path);out[engine]={}
    for scheme,url in [('file',path.as_uri()),('http',f'http://127.0.0.1:{server.server_port}/index.html')]:
     if not Path(binary).exists():out[engine][scheme]={'status':'BLOCKED','detail':'Executable not installed'};continue
     options={'executable_path':binary} if explicit or binary!=bt.executable_path else {};options.update({'args':['--no-sandbox']} if engine=='chromium' else {});profile=root/f'{engine}-{scheme}';context=None;errors=[];started=False
     def start():return bt.launch_persistent_context(str(profile),viewport={'width':1440,'height':1000},**options)
     def page(c):
      p=c.pages[0] if c.pages else c.new_page();p.set_default_timeout(12000);p.on('dialog',lambda a:a.accept());p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url,timeout=10000);expect(p.locator('#projects')).to_be_visible();return p
     def action(p,id,msg):p.locator('#'+id).click();expect(p.locator('#recStatus')).to_contain_text(msg,timeout=25000)
     try:
      context=start();started=True;p=page(context);p.evaluate("state.fields.title='Synthetic restart';renderAll();showPanel('medien',false)");p.locator('#mediaFiles').set_input_files({'name':'test.png','mimeType':'image/png','buffer':PNG});p.locator('#mediaHash').click();expect(p.locator('#mediaHash')).to_be_enabled(timeout=20000);assert p.evaluate('mediaInfo("M01").verified');p.evaluate("showPanel('projects',false)");p.locator('#recSaveLocal').click();expect(p.locator('#recSaveLocal')).to_be_enabled(timeout=25000);status=p.locator('#recStatus').inner_text()
      if 'Browser-Recovery gespeichert' not in status:
       if any(s in status.lower() for s in ('denied','securityerror','not allowed','not supported','nicht verfügbar','verweigert')):out[engine][scheme]={'status':'BLOCKED','detail':status};continue
       raise AssertionError(status)
      context.close();context=None
      context=start();p=page(context);action(p,'recLoadLocal','Browser-Recovery geöffnet');assert p.evaluate('state.fields.title')=='Synthetic restart';assert p.evaluate('mediaInfo("M01").verified');actual=p.evaluate('async()=>Array.from(new Uint8Array(await mediaInfo("M01").file.arrayBuffer()))');assert bytes(actual)==PNG;action(p,'recForgetLocal','Recovery-Browserablage gelöscht');context.close();context=None
      context=start();p=page(context);action(p,'recLoadLocal','Kein Recovery-Bestand gespeichert');assert not errors,errors
      out[engine][scheme]={'status':'PASS','detail':'Actual persistent temporary profile: save, close entire browser, reopen exact media bytes, delete, restart and verify absence.'}
     except Exception as e:out[engine][scheme]={'status':'BLOCKED' if not started or 'ERR_BLOCKED_BY_ADMINISTRATOR' in str(e) else 'FAIL','detail':str(e)[:1000]}
     finally:
      if context:context.close()
 finally:server.shutdown()
(R/'evidence/native-restart-results.json').write_text(json.dumps({'sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'results':out},indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(out,indent=2,ensure_ascii=False));assert not any(x['status']=='FAIL' for engine in out.values() for x in engine.values())
