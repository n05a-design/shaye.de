#!/usr/bin/env python3
"""Positive native IndexedDB qualification when available. Isolated ephemeral contexts and loopback; no deployment."""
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
with tempfile.TemporaryDirectory() as d:
 path=Path(d)/'index.html';shutil.copyfile(H,path);server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=d));Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as pw:
   for engine in ('chromium','firefox','webkit'):
    bt=getattr(pw,engine);explicit=os.environ.get({'chromium':'CHROMIUM','firefox':'SHAYE_FIREFOX','webkit':'SHAYE_WEBKIT'}[engine]);binary=explicit or ('/usr/bin/chromium' if engine=='chromium' and Path('/usr/bin/chromium').exists() else bt.executable_path)
    if not Path(binary).exists():out[engine]={'file':{'status':'BLOCKED','detail':'Executable not installed'},'http':{'status':'BLOCKED','detail':'Executable not installed'}};continue
    out[engine]={};options={'executable_path':binary} if explicit or binary!=bt.executable_path else {};options.update({'args':['--no-sandbox']} if engine=='chromium' else {})
    try:b=bt.launch(**options)
    except Exception as e:
     out[engine]={'file':{'status':'BLOCKED','detail':'Engine launch failed: '+str(e)[:600]},'http':{'status':'BLOCKED','detail':'Engine launch failed: '+str(e)[:600]}};continue
    try:
     for scheme,url in [('file',path.as_uri()),('http',f'http://127.0.0.1:{server.server_port}/index.html')]:
      c=b.new_context(viewport={'width':1440,'height':1000});errors=[]
      def tab():
       p=c.new_page();p.set_default_timeout(12000);p.on('dialog',lambda dialog:dialog.accept());p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url,timeout=10000);expect(p.locator('#projects')).to_be_visible();return p
      def panel(p,id):p.evaluate('id=>showPanel(id,false)',id)
      def action(p,id,msg):p.locator('#'+id).click();expect(p.locator('#recStatus')).to_contain_text(msg,timeout=25000)
      try:
       a=tab();a.evaluate("state.fields.title='Native Recovery A';renderAll();showPanel('medien',false)");a.locator('#mediaFiles').set_input_files({'name':'test.png','mimeType':'image/png','buffer':PNG});a.locator('#mediaHash').click();expect(a.locator('#mediaHash')).to_be_enabled(timeout=20000);assert a.evaluate('mediaInfo("M01").verified');panel(a,'projects');a.locator('#recSaveLocal').click();expect(a.locator('#recSaveLocal')).to_be_enabled(timeout=25000);status=a.locator('#recStatus').inner_text()
       if 'Browser-Recovery gespeichert' not in status:
        if any(s in status.lower() for s in ('denied','securityerror','not allowed','not supported','nicht verfügbar','verweigert')):out[engine][scheme]={'status':'BLOCKED','detail':status};continue
        raise AssertionError(status)
       z=tab();action(z,'recSaveLocal','Browserbestand geändert');action(z,'recLoadLocal','Browser-Recovery geöffnet');assert z.evaluate('state.fields.title')=='Native Recovery A' and z.evaluate('mediaInfo("M01").verified');z.evaluate("state.fields.title='Native Recovery B';renderAll();showPanel('projects',false)");action(z,'recSaveLocal','Browser-Recovery gespeichert');action(a,'recSaveLocal','Browserbestand geändert');action(a,'recForgetLocal','Browserbestand geändert');z.reload();expect(z.locator('#projects')).to_be_visible();action(z,'recLoadLocal','Browser-Recovery geöffnet');assert z.evaluate('state.fields.title')=='Native Recovery B';assert z.evaluate('mediaInfo("M01").verified');actual=z.evaluate('async()=>Array.from(new Uint8Array(await mediaInfo("M01").file.arrayBuffer()))');assert bytes(actual)==PNG;action(z,'recForgetLocal','Recovery-Browserablage gelöscht');action(z,'recLoadLocal','Kein Recovery-Bestand gespeichert');assert not errors,errors
       out[engine][scheme]={'status':'PASS','version':b.version,'detail':'Actual IndexedDB: explicit media save, second tab conflict, compare-and-write/delete, reload/reopen, byte verification, explicit deletion; isolated origin/profile.'}
      except Exception as e:out[engine][scheme]={'status':'BLOCKED' if 'ERR_BLOCKED_BY_ADMINISTRATOR' in str(e) else 'FAIL','detail':str(e)[:1000]}
      finally:c.close()
    finally:b.close()
 finally:server.shutdown()
(R/'evidence/native-recovery-results.json').write_text(json.dumps({'sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'results':out},indent=2,ensure_ascii=False)+'\n');print(json.dumps(out,indent=2,ensure_ascii=False));assert not any(x['status']=='FAIL' for engine in out.values() for x in engine.values())
