#!/usr/bin/env python3
"""V2.4 creative handoff and recovery: real downloads, unchanged prior reader."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
import hashlib,json,os,traceback,sys,io,zipfile
from PIL import Image
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; sys.path.insert(0,str(R))
from verify_intake import verify
sha=lambda b:hashlib.sha256(b).hexdigest();results=[];errors=[];foreign=[]
def check(name,fn):
 try: detail=fn();results.append(dict(name=name,status='PASS',detail=detail));print('PASS',name,detail,flush=True)
 except Exception as e:results.append(dict(name=name,status='FAIL',detail=str(e)));print('FAIL',name,str(e),flush=True);traceback.print_exc()
def png(color):
 b=io.BytesIO();Image.new('RGB',(16,12),color).save(b,format='PNG');return b.getvalue()
red=png('red');blue=png('blue')
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
 def fresh(old=False):
  p=c.new_page();p.set_default_timeout(10000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content((R/'reference/SHAYE-Content-Desk-V2.3.html' if old else H).read_text());return p
 def click(p,id):p.locator('#'+id).click()
 def panel(p,id):p.evaluate('id=>showPanel(id,false)',id)
 def dl(p,id):
  with p.expect_download(timeout=20000) as d:click(p,id)
  return Path(d.value.path()).read_bytes()
 p=fresh()
 def handoff():
  p.evaluate("Object.assign(state.fields,{type:'case',title:'Synthetic composition',id:'synthetic-composition',summary:'Description',role:'Design',idea:'Concept',rights:'own',rightsBasis:'SYNTHETIC_PROOF_PRIVATE',aiService:'Codex',aiPermission:'allowed'});renderAll();showPanel('medien',false)");p.locator('#mediaFiles').set_input_files([{'name':'red.png','mimeType':'image/png','buffer':red},{'name':'blue.png','mimeType':'image/png','buffer':blue}]);p.evaluate("state.media.forEach(m=>Object.assign(m,{rights:'own',rightsBasis:'PRIVATE_MEDIA_PROOF',aiShare:'allowed',alt:'Synthetic image',caption:'Synthetic caption'}));renderMedia();refresh()");click(p,'mediaHash');expect(p.locator('#mediaHash')).to_be_enabled(timeout=20000);assert p.evaluate('state.media.every(m=>mediaInfo(m.id).verified)');p.evaluate("showPanel('module',false);addModule('grid');state.modules[0].refs='M01, M02';renderModules();refresh();$('cwWorkspace').open=true;refreshCreative()");p.locator('#cwModule').select_option('0');p.locator('#cwLayout').select_option('asym');click(p,'cwApplyLayout');p.locator('#cwMode').select_option('photo');p.locator('#cwPhotoModule').select_option('0');click(p,'cwPhotoFromModule');p.get_by_role('button',name='Bild M02 nach oben').click();click(p,'cwPhotoApply');panel(p,'export');assert not p.evaluate('agentGate()'),p.evaluate('agentGate()')
  for key in ['f:type','f:operation','f:title','f:id','f:summary','f:role','f:idea','m:M01','m:M02','s:0']:p.locator(f'[data-agent-key="{key}"]').check()
  click(p,'agentPrepare');expect(p.locator('#agentPrepared')).to_be_visible(timeout=20000);p.locator('#agentConfirm').check();raw=dl(p,'agentDownload');h=p.locator('#agentLastHash').inner_text();assert verify(io.BytesIO(raw),h)['externalManifestMatch'];z=zipfile.ZipFile(io.BytesIO(raw));m=json.loads(z.read('04_COMPOSITION.json'))[0];assert m['refs']==['M02','M01'] and 'Layout: asym' in m['notes'];assert z.read('media/M01.png')==red and z.read('media/M02.png')==blue;assert b'PRIVATE_MEDIA_PROOF' not in b'\n'.join(z.read(n) for n in z.namelist());assert json.loads(z.read('02_CONTENT.json'))['release']=='HOLD';return 'Actual ZIP /2, independently verified digest, curated order, layout note, exact media bytes and excluded private proof.'
 check('Creative decisions in controlled agent intake /2',handoff)
 def recovery():
  panel(p,'projects');raw=dl(p,'recDownload');q=fresh(True);q.locator('#recFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':raw});expect(q.locator('#recStatus')).to_contain_text('Integrität bestätigt',timeout=20000);assert q.evaluate("state.modules[0].refs==='M02, M01'&&state.modules[0].notes.includes('Layout: asym')&&state.media.every(m=>mediaInfo(m.id).verified)");back=dl(q,'recDownload');q.close();n=fresh();n.locator('#recFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':back});expect(n.locator('#recStatus')).to_contain_text('Integrität bestätigt',timeout=20000);assert n.evaluate("state.modules[0].refs==='M02, M01'&&state.modules[0].notes.includes('Layout: asym')&&state.media.every(m=>mediaInfo(m.id).verified)");assert n.evaluate("state.fields.aiPermission!=='allowed'");assert not errors and not foreign,(errors,foreign);n.close();return 'V2.4 → unchanged V2.3 → V2.4 real recovery, preserved notes, sequence, verified media and reset AI permission.'
 check('Creative recovery and prior-version roundtrip',recovery)
 p.close();b.close()
(E/'creative-delivery-results.json').write_text(json.dumps({'sha256':sha(H.read_bytes()),'results':results,'runtime_errors':errors,'http_requests':foreign},indent=2,ensure_ascii=False)+'\n');print(f'{sum(r["status"]=="PASS" for r in results)}/{len(results)} PASS');assert all(r['status']=='PASS' for r in results)
