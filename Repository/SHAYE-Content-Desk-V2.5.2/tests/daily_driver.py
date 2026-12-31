#!/usr/bin/env python3
"""Synthetic V2.5 tests. Real Chromium document, actual downloads; IDB event doubles explicitly simulated."""
from pathlib import Path
import base64, hashlib, io, json, os, random, time, traceback
from PIL import Image
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; results=[]; errors=[]; foreign=[]
sha=lambda b:hashlib.sha256(b).hexdigest()
def check(name,fn):
 try:
  detail=fn();results.append(dict(name=name,status='PASS',detail=detail));print('PASS',name,detail,flush=True)
 except Exception as e:
  results.append(dict(name=name,status='FAIL',detail=str(e)));print('FAIL',name,str(e),flush=True);traceback.print_exc()
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
 def fresh(old=False):
  p=c.new_page();p.set_default_timeout(20000);p.on('dialog',lambda d:d.accept());p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.set_content((R/'reference/SHAYE-Content-Desk-V2.4.html' if old else H).read_text());return p
 def panel(p,id):p.evaluate('id=>showPanel(id,false)',id)
 def click(p,id):p.locator('#'+id).click()
 def dl(p,id):
  with p.expect_download(timeout=60000) as d:click(p,id)
  return Path(d.value.path()).read_bytes()
 def delayed():
  p=fresh();p.evaluate('''()=>{window.pendingRead=null;const raw=JSON.stringify(workspaceSnapshot());const input={files:[{size:raw.length,text:()=>new Promise(r=>window.pendingRead=()=>r(raw))}],value:'x'};window.pendingImport=readFile(input,MAX_WORKSPACE,loadWorkspaceFile);}''');p.evaluate("state.fields.title='Newer edit';renderAll();pendingRead()");p.evaluate('pendingImport');assert p.evaluate('state.fields.title')=='Newer edit';expect(p.locator('#status')).to_contain_text('zwischenzeitlich geändert');p.close();return 'Delayed metadata import rejected after intervening edit; newer work retained.'
 check('Stale asynchronous workspace import',delayed)
 def identity():
  p=fresh();assert p.evaluate('''()=>{const f=new File(['A'],'same.png',{type:'image/png',lastModified:1});const m=makeMedia(f);const g=recoveryGuard();linkFile(m,new File(['B'],'same.png',{type:'image/png',lastModified:1}));return !g();}''');p.close();return 'Different File objects, same name/type/size/mtime, rejected by operation guard.'
 check('File identity, not only file metadata',identity)
 def storage_blocked():
  p=fresh();v=p.evaluate('''async()=>{let req={},closed=0,aborted=0;Object.defineProperty(window,'indexedDB',{configurable:true,value:{open:()=>req}});const promise=recoveryDb().then(()=>false,e=>e.message.includes('blockiert'));req.onblocked();req.result={close(){closed++}};req.transaction={abort(){aborted++}};req.onupgradeneeded();req.onsuccess();return [await promise,closed,aborted]}''');assert v==[True,1,1],v;p.close();return 'Synthetic blocked open -> late upgrade abort and late handle close.'
 check('IndexedDB blocked-open cleanup (event double)',storage_blocked)
 def transaction():
  p=fresh();v=p.evaluate('''async()=>{let req={},get={},put=0,closed=0,abort=0,deleted=0,tx;const db={close(){closed++},transaction(){tx={objectStore(){return {get(){return get},put(){put++},delete(){deleted++}}},abort(){abort++;tx.onabort()}};return tx}};Object.defineProperty(window,'indexedDB',{configurable:true,value:{open:()=>req}});async function attempt(mode,expected,actual,guard){recoveryExpected=expected;let result=recoveryStore(mode,'new',()=>guard).then(()=>true,e=>e.message);req.result=db;req.onsuccess();await Promise.resolve();get.result=actual;get.onsuccess();if(tx.oncomplete&&guard&&actual===expected)tx.oncomplete();return await result;}const a=await attempt('write','old','other',true);const z=await attempt('delete','old','other',true);const d=await attempt('write','old','old',false);const ok=await attempt('write','old','old',true);return {a,z,d,ok,put,closed,abort,deleted}}''');assert 'anderen' not in v['a'] and 'geändert' in v['a'] and 'geändert' in v['z'] and 'Arbeitsstand' in v['d'] and v['ok'] is True and v['put']==1 and v['abort']==3 and v['closed']==4 and v['deleted']==0,v;p.close();return 'Synthetic compare-and-write/delete, stale guard, transaction abort, completion and connection close.'
 check('IndexedDB transaction conflict and stale write (event double)',transaction)
 def editorial_protection():
  p=fresh();p.evaluate("Object.assign(state.fields,{type:'case',title:'Source',idea:'New text',rights:'own'});renderAll();newProject();Object.assign(state.fields,{type:'case',title:'Destination',idea:'Original text',rights:'own'});renderAll();showPanel('inhalt',false);$('edReuseBox').open=true;renderEditorial(validate())");p.locator('#edSource').select_option('P0001');p.locator('#edSourceField').select_option('idea');p.locator('#edDestField').select_option('idea');click(p,'edReuseApply');assert p.evaluate('state.fields.idea')=='New text';assert p.evaluate('projectById().history.at(-1).draft.fields.idea')=='Original text';panel(p,'projects');p.get_by_role('button',name='Version 1 wiederherstellen').click();assert p.evaluate('state.fields.idea')=='Original text';p.close();return 'UI reuse with protected original and actual version restore.'
 check('Editorial overwrite creates a restorable checkpoint',editorial_protection)
 def limits():
  p=fresh();v=p.evaluate('''()=>{for(let i=1;i<100;i++)makeProject();let a,b;try{makeProject()}catch(e){a=e.message}const n=library.projects.length;for(let i=0;i<20;i++){state.fields.title='Version '+i;checkpoint()}const before=JSON.stringify(workspaceSnapshot());try{checkpoint()}catch(e){b=e.message}return [n,a,b,JSON.stringify(workspaceSnapshot())===before]}''');assert v[0]==100 and '100' in v[1] and '20' in v[2] and v[3],v;p.close();return '100-project and 20-version boundaries, no silent eviction.'
 check('Workspace capacity and history fail closed',limits)
 def recovery_scale():
  p=fresh();files=[];rng=random.Random(25)
  for i in range(4):
   im=Image.frombytes('RGB',(1024,1024),rng.randbytes(1024*1024*3));stream=io.BytesIO();im.save(stream,'PNG',compress_level=0);raw=stream.getvalue();files.append({'name':f'synthetic-{i}.png','mimeType':'image/png','buffer':raw})
  size=sum(len(f['buffer']) for f in files);p.evaluate("state.fields.title='Synthetic daily-driver media';renderAll();showPanel('medien',false)");p.locator('#mediaFiles').set_input_files(files);t=time.monotonic();click(p,'mediaHash');expect(p.locator('#mediaHash')).to_be_enabled(timeout=60000);hash_ms=round((time.monotonic()-t)*1000);assert p.evaluate('state.media.every(m=>mediaInfo(m.id).verified)');panel(p,'projects');assert '4 verbundene Arbeitsdatei(en)' in p.locator('#dailyStatus').inner_text();t=time.monotonic();raw=dl(p,'recDownload');export_ms=round((time.monotonic()-t)*1000);x=json.loads(raw);assert sha(json.dumps(x['payload'],separators=(',',':'),ensure_ascii=False).encode())==x['sha256'];assert {sha(f['buffer']) for f in files}=={m['sha256'] for m in x['payload']['media']};assert all(sha(base64.b64decode(m['data']))==m['sha256'] for m in x['payload']['media']);q=fresh();t=time.monotonic();q.locator('#recFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':raw});expect(q.locator('#recStatus')).to_contain_text('Integrität bestätigt',timeout=60000);restore_ms=round((time.monotonic()-t)*1000);assert q.evaluate('state.media.length===4&&state.media.every(m=>mediaInfo(m.id).verified)');assert q.evaluate('state.fields.title')=='Synthetic daily-driver media';q.close();p.close();return {'mediaBytes':size,'archiveBytes':len(raw),'hashMs':hash_ms,'exportMs':export_ms,'restoreMs':restore_ms,'method':'4 deterministic PNGs; one measurement under test load, not a production SLA'}
 check('Actual multi-MiB media archive and independent SHA-256 roundtrip',recovery_scale)
 def status_ui():
  p=fresh();panel(p,'projects');assert 'keine Medienbytes' in p.locator('#dailyStatus').inner_text();assert 'HOLD' in p.locator('#dailyStatus').inner_text();p.set_viewport_size({'width':320,'height':900});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');assert p.evaluate("(()=>{const a=[...document.querySelectorAll('[id]')].map(e=>e.id);return new Set(a).size===a.length})()");p.set_viewport_size({'width':1440,'height':1000});p.screenshot(path=str(E/'daily-driver.png'),full_page=True);p.close();assert not errors and not foreign,(errors,foreign);return '320px viewport, status announcement, unique IDs, no foreign requests or page errors.'
 check('Daily-driver data protection messaging and UI',status_ui)
 b.close()
(E/'daily-driver-results.json').write_text(json.dumps({'sha256':sha(H.read_bytes()),'results':results,'runtime_errors':errors,'http_requests':foreign},indent=2,ensure_ascii=False)+'\n');print(f'{sum(r["status"]=="PASS" for r in results)}/{len(results)} PASS',flush=True);assert all(r['status']=='PASS' for r in results)
