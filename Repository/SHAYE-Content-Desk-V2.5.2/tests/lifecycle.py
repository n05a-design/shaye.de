#!/usr/bin/env python3
"""V2.2 synthetic recovery UI tests. No network, publication or native browser persistence claim."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
import base64,hashlib,json,os,traceback
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html';E=R/'evidence';results=[];errors=[];foreign=[]
sha=lambda b:hashlib.sha256(b).hexdigest()
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0uYAAAAASUVORK5CYII=')
def check(name,fn):
 try:fn();results.append({'name':name,'status':'PASS'});print('PASS',name,flush=True)
 except Exception as e:results.append({'name':name,'status':'FAIL','detail':str(e)});print('FAIL',name,str(e),flush=True);traceback.print_exc()
def panel(p,id):p.evaluate('(id)=>showPanel(id,false)',id)
def up(p,k,v):p.locator('#'+k).set_input_files({'name':'test.json','mimeType':'application/json','buffer':v if isinstance(v,bytes) else json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()})
def dl(p,k):
 with p.expect_download(timeout=20000) as d:p.locator('#'+k).click()
 return Path(d.value.path()).read_bytes()
def done(p,msg):expect(p.locator('#recStatus')).to_contain_text(msg,timeout=20000)
def digest_payload(x):return sha(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode())
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},color_scheme='dark',accept_downloads=True)
 def fresh():
  p=c.new_page();p.set_default_timeout(10000);p.on('dialog',lambda d:d.accept());p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.set_content(H.read_text());return p
 p=fresh();stash={}
 def setup():
  panel(p,'auftrag');p.locator('#f-title').fill('Recovery Test');p.locator('#f-summary').fill('Old');panel(p,'medien');p.locator('#mediaFiles').set_input_files({'name':'test.png','mimeType':'image/png','buffer':PNG});p.locator('#mediaHash').click();expect(p.locator('#mediaHash')).to_be_enabled(timeout=15000);assert p.evaluate('mediaInfo("M01").verified');panel(p,'projects');p.locator('#checkpointProject').click();p.locator('#lifecycleStage').select_option('2');assert p.evaluate('projectById().lifecycle.stage')==2
 check('UI: verified media, checkpoint and independent lifecycle',setup)
 def compare():
  panel(p,'auftrag');p.locator('#f-summary').fill('New');panel(p,'projects');p.get_by_role('button',name='Version 1 vergleichen').click();expect(p.locator('#versionCompare')).to_contain_text('1 geänderte Felder');assert 'Old' in p.locator('#versionCompare').text_content() and 'New' in p.locator('#versionCompare').text_content();panel(p,'medien');p.get_by_role('button',name='M01 entfernen').click();panel(p,'projects');p.get_by_role('button',name='Version 1 wiederherstellen').click();assert p.evaluate('mediaInfo("M01").verified');assert p.evaluate('state.fields.summary')=='Old';assert p.evaluate('projectById().history.length')==2
 check('Version comparison and byte recovery with protection version',compare)
 def archive():
  p.evaluate("state.fields.aiPermission='allowed';state.media[0].aiShare='allowed';renderAll();showPanel('projects',false)");raw=dl(p,'recDownload');x=json.loads(raw);assert x['format']=='shaye-content-desk-recovery' and digest_payload(x['payload'])==x['sha256'];m=x['payload']['media'];assert len(m)==1 and base64.b64decode(m[0]['data'])==PNG and m[0]['sha256']==sha(PNG);assert x['payload']['workspace']['projects'][0]['lifecycle']['stage']==2;stash['raw']=raw;stash['x']=x
 check('Portable full archive: independent Python payload and file SHA-256',archive)
 def restore():
  q=fresh();up(q,'recFile',stash['raw']);done(q,'Integrität bestätigt');assert q.evaluate('state.fields.title')=='Recovery Test';assert q.evaluate('mediaInfo("M01").verified');assert q.evaluate('state.fields.aiPermission')=='unknown' and q.evaluate('state.media[0].aiShare')=='unknown';assert q.evaluate('projectById().history.length')==2;assert q.evaluate('projectById().lifecycle.stage')==2;q.close()
 check('Actual download/import into fresh browser, no positive AI permission restored',restore)
 def invalid():
  q=fresh();before=q.evaluate('workspaceSnapshot()');x=json.loads(stash['raw']);x['sha256']='0'*64;up(q,'recFile',x);done(q,'Prüfsumme abweichend');assert q.evaluate('workspaceSnapshot()')==before;x=json.loads(stash['raw']);m=x['payload']['media'][0];m['data']=base64.b64encode(b'X'*m['bytes']).decode();x['sha256']=digest_payload(x['payload']);up(q,'recFile',x);done(q,'Medien-Prüfsumme abweichend');assert q.evaluate('workspaceSnapshot()')==before;q.close()
 check('Corrupt envelope and independently rehashed wrong media rejected atomically',invalid)
 def merge():
  p.evaluate('newProject();showPanel("projects",false)');assert p.evaluate('library.projects.length')==2;up(p,'recFile',stash['raw']);done(p,'Integrität bestätigt');assert p.evaluate('library.projects.length')==1;p.evaluate('newProject();showPanel("projects",false)');p.evaluate('openProject(library.projects[0],false);showPanel("projects",false)');raw=dl(p,'recSingle');assert len(json.loads(raw)['payload']['workspace']['projects'])==1;p.evaluate('openProject(library.projects[1],false);showPanel("projects",false)');p.locator('#recMerge').click();up(p,'recFile',raw);done(p,'Einzelprojekt hinzugefügt');assert p.evaluate('library.projects.length')==3 and p.evaluate('state.fields.id')=='' and p.evaluate('mediaInfo("M01").verified')
 check('Single project portable archive and append without overwriting existing projects',merge)
 def missing():
  q=fresh();q.evaluate("makeMedia('missing.png');renderMedia();refresh();showPanel('projects',false)");raw=dl(q,'recDownload');assert not json.loads(raw)['payload']['media'];done(q,'1 Referenz(en) ohne Hash');q.close()
 check('Missing reference bytes explicitly reported',missing)
 def delivery():
  q=fresh();q.evaluate("recordDelivery('a'.repeat(64));renderProjects()");assert q.locator('#deliveryHistory').inner_text().find('aaaaaaaaaaaaaaaa')>=0;plan={'schema':'shaye-foundation-plan/1','release':'HOLD','manifestSha256':'a'*64,'foundationHead':'b'*40,'snapshotSha256':'c'*64,'status':'READY_FOR_PRIVATE_REVIEW'};raw=json.dumps(plan,separators=(',',':')).encode();up(q,'recPlanFile',raw);done(q,'Planreferenz erfasst');r={'schema':'shaye-photo-staging/1','release':'HOLD','planSha256':sha(raw),'rightsSha256':'d'*64,'seriesSha256':'e'*64,'nativeImport':'UNVERIFIED'};up(q,'recStagingFile',r);done(q,'Staging-Quittung erfasst');q.evaluate("recordReview({schema:AGENT_RECEIPT,manifestSha256:'a'.repeat(64),status:'PASS',findings:['synthetic']});renderProjects()");raw=dl(q,'recDownload');q.close();z=fresh();up(z,'recFile',raw);done(z,'Integrität bestätigt');assert z.evaluate('projectById().lifecycle.deliveries[0].staging.nativeImport')=='UNVERIFIED';assert z.evaluate('projectById().lifecycle.deliveries[0].review.status')=='PASS';r['planSha256']='0'*64;up(z,'recStagingFile',r);done(z,'Planreferenz fehlt');assert z.evaluate('projectById().lifecycle.deliveries.length')==1;z.close()
 check('Persistent review, plan and staging references; mismatched receipt blocked',delivery)
 def storage():
  q=fresh();q.locator('#recSaveLocal').click();expect(q.locator('#recSaveLocal')).to_be_enabled(timeout=20000);txt=q.locator('#recStatus').inner_text();assert 'Nicht ausgeführt' in txt or 'Browser-Recovery gespeichert' in txt
  if 'gespeichert' in txt:
   q.locator('#recLoadLocal').click();done(q,'Browser-Recovery geöffnet');q.locator('#recForgetLocal').click();done(q,'Browser-Recovery-Browserablage' if False else 'Recovery-Browserablage gelöscht')
  stash['storage']=txt;q.close()
 check('Explicit browser persistence: capability or controlled rejection',storage)
 def ui():
  q=fresh();n=0
  for w in [320,390,768,1024,1440]:
   for theme in ['dark','light']:
    q.set_viewport_size({'width':w,'height':1000});q.evaluate('t=>document.documentElement.dataset.theme=t',theme);assert q.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,theme);n+=1
  assert q.evaluate('()=>{const a=[...document.querySelectorAll("[id]")].map(x=>x.id);return a.length===new Set(a).size}');q.screenshot(path=str(E/'lifecycle-desktop.png'),full_page=True);q.close();assert not foreign and not errors,(foreign,errors)
 check('10 theme/viewport combinations, unique IDs, no foreign requests or runtime errors',ui)
 b.close()
(E/'lifecycle-results.json').write_text(json.dumps({'sha256':sha(H.read_bytes()),'results':results,'browserStorageObservation':stash.get('storage','UNVERIFIED')},ensure_ascii=False,indent=2)+'\n');print(f'{sum(r["status"]=="PASS" for r in results)}/{len(results)} PASS',flush=True);assert all(r['status']=='PASS' for r in results)
