#!/usr/bin/env python3
"""V2.0 product qualification: browser workflows and adversarial integrity checks.
Synthetic work only; native origins, physical devices, current Foundation not implied.
"""
from pathlib import Path
import hashlib,io,json,os,sys,zipfile,traceback,re
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
from media import raster,fixture
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; sys.path.insert(0,str(R))
from verify_intake import verify, COMMON, PROFILES, MODULES
sha=lambda b:hashlib.sha256(b).hexdigest()
results=[];errors=[];foreign=[]
def check(name,fn):
 try:
  detail=fn();results.append(dict(name=name,status='PASS',detail=detail));print('PASS',name,detail or '',flush=True)
 except Exception as e:
  results.append(dict(name=name,status='FAIL',detail=str(e)));print('FAIL',name,str(e),flush=True);traceback.print_exc()
def panel(p,id):
 if p.locator('#mobilePanel').is_visible():p.locator('#mobilePanel').select_option(id)
 else:p.locator(f'.side nav a[href="#{id}"]').click()
def click(p,id):p.locator('#'+id).click()
def fill(p,id,value):p.locator('#'+id).fill(value)
def select(p,id,value):p.locator('#'+id).select_option(value)
def dl(p,id):
 with p.expect_download(timeout=12000) as d:click(p,id)
 return Path(d.value.path()).read_bytes()
def choose(p,*keys):
 for k in keys:p.locator(f'[data-agent-key="{k}"]').check()
def export(p,keys):
 panel(p,'export');choose(p,*keys);click(p,'agentPrepare');expect(p.locator('#agentPrepared')).to_be_visible(timeout=20000);p.locator('#agentConfirm').check();data=dl(p,'agentDownload');h=p.locator('#agentLastHash').inner_text();assert verify(io.BytesIO(data),h)['externalManifestMatch'];return data,h
def archive(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:return {n:z.read(n) for n in z.namelist()}
def repack(entries):
 d=dict(entries);m=json.loads(d['MANIFEST.json']);m['files']=[{'path':n,'bytes':len(v),'sha256':sha(v)} for n,v in d.items() if n not in {'MANIFEST.json','SHA256SUMS.txt'}];d['MANIFEST.json']=json.dumps(m).encode();d['SHA256SUMS.txt']=''.join(f'{sha(v)}  {n}\n' for n,v in d.items() if n!='SHA256SUMS.txt').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_STORED) as z:
  for n,v in d.items():z.writestr(n,v)
 return out.getvalue()
def rejected(fn):
 try:fn()
 except (ValueError,TypeError,KeyError,zipfile.BadZipFile):return
 raise AssertionError('Expected rejection')
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},color_scheme='dark',accept_downloads=True)
 def fresh(old=False):
  p=c.new_page();p.set_default_timeout(7000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content((R/'reference/SHAYE-Content-Desk-V1.6.html' if old else H).read_text());return p
 def identity(p,t='case'):
  click(p,'newProject');select(p,'f-type',t);fill(p,'f-title','SYNTHETIC '+t);fill(p,'f-summary','Synthetic description');p.locator('[data-depth="expert"]').click()
 def rights(p):
  panel(p,'rechte');fill(p,'f-aiService','Codex');select(p,'f-rights','own');fill(p,'f-rightsBasis','Synthetic private evidence (never in controlled package)');select(p,'f-aiPermission','allowed')
 def add_image(p):
  panel(p,'medien');p.locator('#mediaFiles').set_input_files(fixture('synthetic.png',raster(0),'image/png'));click(p,'mediaHash');expect(p.locator('#mediaHash')).to_be_enabled(timeout=20000);fill(p,'m-M01-alt','Synthetic image');fill(p,'m-M01-caption','Synthetic caption');select(p,'m-M01-rights','own');fill(p,'m-M01-rightsBasis','Synthetic proof');select(p,'m-M01-aiShare','allowed')
 last={}
 def e2e():
  p=fresh();identity(p,'series');panel(p,'inhalt');fill(p,'f-photoStory','Synthetic narrative');rights(p);add_image(p);panel(p,'module');p.locator('#moduleLibrary button').filter(has_text=re.compile(r'^cover',re.I)).click();p.locator('.comp-candidate').first.click();panel(p,'review');assert p.evaluate('validate().missing')==[];p.screenshot(path=str(E/'v2-review-flow.png'));data,h=export(p,['f:type','f:operation','f:title','f:id','f:summary','f:photoStory','m:M01','s:0']);last.update(data=data,hash=h);z=archive(data);assert z['media/M01.png']==raster(0);assert json.loads(z['04_COMPOSITION.json'])[0]['refs']==['M01'];assert b'Synthetic proof' not in b'\n'.join(z.values());panel(p,'projects');click(p,'checkpointProject');backup=dl(p,'backupWorkspace');q=fresh();q.locator('#workspaceFile').set_input_files(fixture('backup.json',backup,'application/json'));expect(q.locator('#status')).to_contain_text('Backup geöffnet');assert q.evaluate('state.fields.title')=='SYNTHETIC series';assert not q.evaluate('mediaInfo("M01")');panel(q,'medien');q.locator('#reconnectFiles').set_input_files(fixture('synthetic.png',raster(0),'image/png'));expect(q.locator('#mediaHash')).to_be_enabled(timeout=20000);assert q.evaluate('mediaInfo("M01").verified');new,h2=export(q,['f:type','f:operation','f:title','f:id','f:summary','f:photoStory','m:M01','s:0']);assert archive(new)['media/M01.png']==raster(0);assert h==h2;# package deterministic when no state or selection difference
  p.close();q.close();return 'UI capture → media → composition → review → actual ZIP → backup → reload/import → byte-verified reconnect → identical manifest.'
 check('Durchgängiger synthetischer Fotografie-Workflow inkl. Recovery',e2e)
 def rollback():
  p=fresh();identity(p);panel(p,'inhalt');fill(p,'f-role','Design');fill(p,'f-idea','Synthetic');panel(p,'projects');click(p,'checkpointProject');raw=dl(p,'backupWorkspace');q=fresh(True);q.locator('#workspaceFile').set_input_files(fixture('v20.json',raw,'application/json'));expect(q.locator('#status')).to_contain_text('Backup geöffnet');assert q.evaluate('snapshot().version')=='1.6';assert q.evaluate('state.fields.title')=='SYNTHETIC case';old=dl(q,'backupWorkspace');p.locator('#workspaceFile').set_input_files(fixture('v16.json',old,'application/json'));expect(p.locator('#status')).to_contain_text('Backup geöffnet');assert p.evaluate('state.fields.title')=='SYNTHETIC case';p.close();q.close();return 'Original V1.6 program opens V2.0-generated backup and returns it; schema unchanged.'
 check('V1.6↔V2.0 tatsächlicher Gesamtbackup-Roundtrip',rollback)
 def recipient():
  p=fresh();identity(p);panel(p,'inhalt');fill(p,'f-role','Design');fill(p,'f-idea','Test');rights(p);add_image(p);panel(p,'rechte');fill(p,'f-aiService','NotCodex');assert p.evaluate('state.fields.aiPermission')=='unknown';assert p.evaluate('state.media[0].aiShare')=='unknown';select(p,'f-aiPermission','allowed');panel(p,'export');assert p.locator('#agentPrepare').is_disabled();select(p,'agentProfile','other');assert p.locator('#agentPrepare').is_enabled();assert p.locator('#agentRecipient').inner_text()=='NotCodex';p.close();return 'Service change resets positive attestations; substring no longer matches known profile.'
 check('Empfängerwechsel und exakter Profilabgleich',recipient)
 def import_guard():
  p=fresh();identity(p);old=p.evaluate('snapshot()');before=p.evaluate('workspaceSnapshot()');bad=json.loads(json.dumps(old));bad['fields']['unexpectedPrivateField']='DO NOT LOSE';p.locator('#draftFile').set_input_files(fixture('unknown.json',json.dumps(bad).encode(),'application/json'));expect(p.locator('#status')).to_contain_text('unbekanntes Feld');assert p.evaluate('workspaceSnapshot()')==before;p.evaluate("Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:()=> 'private',removeItem:()=>{window.removed=true}}})");panel(p,'projects');assert p.locator('#forgetStorage').is_disabled();assert p.evaluate('()=>{try{forgetStorage();return false}catch{return !window.removed}}');p.close();return 'Unknown data rejected atomically; uninspected private browser storage cannot be deleted.'
 check('Import- und Speicher-Bestandsschutz',import_guard)
 def csp():
  p=fresh();assert p.evaluate('VERSION')=='2.5.2';p.evaluate("()=>{const s=document.createElement('script');s.textContent='window.injected=1';document.body.append(s);const b=document.createElement('button');b.setAttribute('onclick','window.injected=2');document.body.append(b);b.click();}");assert p.evaluate('typeof window.injected')=='undefined';assert p.evaluate("async()=>{try{await fetch('https://example.invalid/');return false}catch{return true}}")
  # Focus the real skip-link by keyboard and navigate from dashboard and an editor.
  p.locator('#skipWorkspace').focus();p.keyboard.press('Enter');assert p.evaluate('document.activeElement===document.querySelector("#projects h2")');panel(p,'rechte');p.locator('#skipWorkspace').focus();p.keyboard.press('Enter');assert p.evaluate('document.activeElement===document.querySelector("#rechte h2")');p.close();return 'Unknown inline script/handler rejected; CSP fetch blocked; keyboard skip-link targets visible section.'
 check('CSP-Hashbindung und Tastatur-Sprungziel',csp)
 def paths():
  p=fresh();identity(p);bad=['/%252e%252e/','/%2fhidden/','/a/%2e/b/','/a/%3fquery/','/a/%23frag/'];
  for path in bad:
   fill(p,'f-target',path);assert any('Zielpfad' in x for x in p.evaluate('validate().missing')),path
  fill(p,'f-target','/valid-new/');assert not any('Zielpfad' in x for x in p.evaluate('validate().missing'));p.close();return 'Five ambiguous encodings rejected, valid internal path preserved.'
 check('Mehrfachkodierte und mehrdeutige Zielpfade',paths)
 def adversarial():
  z=archive(last['data']);old=last['hash'];mutations=[]
  for file,key,value in [('02_CONTENT.json','fields',dict(json.loads(z['02_CONTENT.json'])['fields'],factEvidence='PRIVATE')),('02_CONTENT.json','recipient',{'profile':'codex','service':'NotCodex'}),('05_REVIEW.json','extra','PRIVATE')]:
   d=dict(z);obj=json.loads(d[file]);obj[key]=value;d[file]=json.dumps(obj).encode();mutations.append(repack(d))
  d=dict(z);m=json.loads(d['03_MEDIA_MANIFEST.json']);d['media/M01.png']=b'not PNG';m[0]['sha256']=sha(d['media/M01.png']);m[0]['bytes']=len(d['media/M01.png']);d['03_MEDIA_MANIFEST.json']=json.dumps(m).encode();mutations.append(repack(d))
  d=dict(z);m=json.loads(d['04_COMPOSITION.json']);m[0]['refs']=['M01','M01'];d['04_COMPOSITION.json']=json.dumps(m).encode();mutations.append(repack(d))
  for blob in mutations:rejected(lambda:verify(io.BytesIO(blob)))
  d=dict(z);obj=json.loads(d['02_CONTENT.json']);obj['fields']['summary']='different otherwise valid text';d['02_CONTENT.json']=json.dumps(obj).encode();forged=repack(d);assert verify(io.BytesIO(forged))['release']=='HOLD';rejected(lambda:verify(io.BytesIO(forged),old));return 'Five internally rehashed but semantically invalid archives rejected; valid rehash rejected against independently supplied manifest.'
 check('Unabhängige Empfängerverifikation gegen neu berechnete Hashes',adversarial)
 def contract():
  p=fresh();data=p.evaluate("({common:[...new Set([...base,...design,...sequence].filter(x=>agentAllowed.has(x.id)).map(x=>x.id))],profiles:Object.fromEntries(types.filter(([k])=>k!=='download').map(([k])=>[k,[...new Set(fieldsByType[k].filter(x=>agentAllowed.has(x.id)).map(x=>x.id))]])),moduleTypes})");assert set(data['common'])==COMMON;assert {k:set(v) for k,v in data['profiles'].items()}==PROFILES;assert set(data['moduleTypes'])==MODULES;p.close();return 'Browser allowlists independently mirrored in Python.'
 check('Abgleich der Empfänger-Feld- und Modul-Allowlist',contract)
 def visual():
  p=fresh();identity(p);forbidden=[]
  # DOM geometry across all workspace regions in both themes and five viewport sizes.
  for theme in ['dark','light']:
   if p.evaluate('document.documentElement.dataset.theme')!=theme:click(p,'theme')
   for width in [320,390,768,1024,1440]:
    p.set_viewport_size(dict(width=width,height=950))
    for id in ['projects','auftrag','inhalt','praesentation','medien','module','rechte','review','export']:
     panel(p,id);assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(theme,width,id)
   panel(p,'projects');p.screenshot(path=str(E/f'v2-projects-{theme}.png'))
  p.close();return '90 theme/viewport/workspace combinations without horizontal document overflow.'
 check('Ganzheitliche Responsive- und Theme-Geometrie',visual)
 browser=b.version;b.close()
assert not errors,errors;assert not foreign,foreign
results.append(dict(name='Keine externen HTTP(S)-Anfragen oder JS-Laufzeitfehler',status='PASS',detail='0 / 0'))
(E/'product-results.json').write_text(json.dumps(dict(browser=browser,sha256=sha(H.read_bytes()),results=results,errors=errors,externalRequests=foreign),ensure_ascii=False,indent=2)+'\n');print(f'{sum(x["status"]=="PASS" for x in results)}/{len(results)} PASS');assert all(x['status']=='PASS' for x in results)
