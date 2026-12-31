#!/usr/bin/env python3
"""Actual previous-version compatibility: V2.5.2 -> byte-identical V2.5.1 -> V2.5.2."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
import os,hashlib,json,base64
R=Path(__file__).resolve().parents[1];H=R/'SHAYE-Content-Desk-V2.5.2.html';OLD=R/'reference/SHAYE-Content-Desk-V2.5.1.html';sha=lambda b:hashlib.sha256(b).hexdigest();PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0uYAAAAASUVORK5CYII=')
assert sha(OLD.read_bytes())=='3389a4e95952b8db81b2c3b2a26689e887554b757f6dd4f1581d652925645ad8'
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(accept_downloads=True,viewport={'width':1440,'height':1000});errors=[];foreign=[]
 def fresh(path):
  p=c.new_page();p.on('dialog',lambda d:d.accept());p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.set_content(path.read_text());return p
 def archive(p):
  p.evaluate("showPanel('projects',false)")
  with p.expect_download(timeout=20000) as d:p.locator('#recDownload').click()
  return Path(d.value.path()).read_bytes()
 def restore(p,raw):
  p.locator('#recFile').set_input_files({'name':'recovery.json','mimeType':'application/json','buffer':raw});expect(p.locator('#recStatus')).to_contain_text('Integrität bestätigt',timeout=20000);assert p.evaluate('state.fields.title')=='New title';assert p.evaluate('projectById().history[0].draft.fields.title')=='Original title';assert p.evaluate('mediaInfo("M01").verified');assert bytes(p.evaluate('async()=>Array.from(new Uint8Array(await mediaInfo("M01").file.arrayBuffer()))'))==PNG
 p=fresh(H);p.evaluate("state.fields.title='Original title';renderAll();showPanel('medien',false)");p.locator('#mediaFiles').set_input_files({'name':'test.png','mimeType':'image/png','buffer':PNG});p.locator('#mediaHash').click();expect(p.locator('#mediaHash')).to_be_enabled(timeout=20000);p.evaluate("checkpoint();state.fields.title='New title';renderAll();showPanel('projects',false)");raw=archive(p);q=fresh(OLD);restore(q,raw);back=archive(q);n=fresh(H);restore(n,back);assert not errors and not foreign,(errors,foreign);b.close()
result={'sha256':sha(H.read_bytes()),'referenceSha256':sha(OLD.read_bytes()),'results':[{'name':'V2.5.2 to exact V2.5.1 to V2.5.2 recovery','status':'PASS','detail':'Actual archive downloads and imports, title, protection version and independently compared media bytes unchanged.'}]};(R/'evidence/daily-rollback-results.json').write_text(json.dumps(result,indent=2)+'\n');print('1/1 PASS —',result['results'][0]['detail'])
