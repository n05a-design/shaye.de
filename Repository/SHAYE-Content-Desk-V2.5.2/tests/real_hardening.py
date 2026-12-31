#!/usr/bin/env python3
"""Reproducible V2.5.2 regressions, Chromium document context, no real data."""
from pathlib import Path
import hashlib,json,base64
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; OLD=R/'reference/SHAYE-Content-Desk-V2.5.html'; E=R/'evidence'; results=[]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0uYAAAAASUVORK5CYII=')
def record(name,detail):
 results.append(dict(name=name,status='PASS',detail=detail));print('PASS',name,detail,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']); c=b.new_context(accept_downloads=True); errors=[]; foreign=[]
 def fresh(path):
  p=c.new_page();p.on('dialog',lambda d:d.accept());p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.set_content(path.read_text());return p
 for path,expected in [(OLD,False),(H,True)]:
  p=fresh(path);p.evaluate("showPanel('medien',false)");p.locator('#mediaFiles').set_input_files({'name':'test.png','mimeType':'image/png','buffer':PNG});p.evaluate("showPanel('projects',false)")
  with p.expect_download() as d:p.locator('#backupWorkspace').click()
  raw=json.loads(Path(d.value.path()).read_bytes());assert raw['projects'][0]['draft']['media'][0]['filename']=='test.png';assert p.evaluate('workspaceChanged()')==expected
  if expected:expect(p.locator('#status')).to_contain_text('Arbeitsmedien separat')
  p.evaluate('''()=>{const data=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k)}})}''');p.locator('#enableStorage').click();p.locator('#persistWorkspace').click();assert p.evaluate('workspaceChanged()')==expected;p.close()
 record('Metadata-only backup and simulated storage never imply media saved','Reproduced false clean status in V2.5; corrected in V2.5.2 (actual download, storage shim).')
 for path,expected in [(OLD,'unknown'),(H,'denied')]:
  p=fresh(path);result=p.evaluate('''()=>{const a=makeMedia('a.png');a.sha256='a'.repeat(64);a.aiShare='allowed';checkpoint();a.sha256='b'.repeat(64);a.aiShare='unknown';const other=makeMedia('b.png');other.sha256='a'.repeat(64);other.aiShare='denied';other.rights='restricted';restoreVersion(0);return {share:state.media[0].aiShare,rights:state.media[0].rights,history:projectById().history.length}}''');assert result['share']==expected and result['history']==2,result
  if path==H:assert result['rights']=='restricted',result
  p.close()
 record('Version restoration preserves every matching current restriction','V2.5 ID-first lookup missed matching SHA-256 denial; V2.5.2 aggregates ID and hash matches and keeps protection version.')
 p=fresh(H);p.evaluate("showPanel('medien',false)");p.locator('#mediaFiles').set_input_files({'name':'test.png','mimeType':'image/png','buffer':PNG});p.locator('#mediaHash').click();expect(p.locator('#mediaHash')).to_be_enabled(timeout=20000);p.evaluate("showPanel('projects',false)")
 with p.expect_download() as d:p.locator('#recDownload').click()
 raw=Path(d.value.path()).read_text();obj=json.loads(raw);assert base64.b64decode(obj['payload']['media'][0]['data'])==PNG
 assert p.evaluate('async t=>{const r=await validateRecovery(t);return r.files.size===1}',raw)
 assert p.evaluate('''async t=>{const r=JSON.parse(t),m=r.payload.media[0];m.data='!'+m.data.slice(1);r.sha256=await recHash(JSON.stringify(r.payload));try{await validateRecovery(JSON.stringify(r));return false}catch{return true}}''',raw)
 record('Recovery decoding preserves exact bytes and rejects malformed Base64','Actual archive and independent Python decode; tampered payload with recomputed outer hash rejected. Contract unchanged.')
 p.close();assert not errors and not foreign,(errors,foreign);b.close()
(E/'real-hardening-results.json').write_text(json.dumps({'sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'baselineSha256':hashlib.sha256(OLD.read_bytes()).hexdigest(),'results':results},indent=2)+'\n')
