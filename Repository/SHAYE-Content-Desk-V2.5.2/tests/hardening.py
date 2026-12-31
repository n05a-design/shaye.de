#!/usr/bin/env python3
"""V2.0.1 independent regressions: actual downloads, rehashed mutations, recovery."""
from pathlib import Path
import hashlib,io,json,os,sys,zipfile,traceback
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
from media import raster,fixture
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; sys.path.insert(0,str(R))
from verify_intake import verify,FIELD_RULES,MINIMUM,COMMON,PROFILES,SCHEMA
sha=lambda b:hashlib.sha256(b).hexdigest(); results=[]; errors=[]; foreign=[]

def check(name,fn):
 try: detail=fn();results.append(dict(name=name,status='PASS',detail=detail));print('PASS',name,detail or '',flush=True)
 except Exception as e: results.append(dict(name=name,status='FAIL',detail=str(e)));print('FAIL',name,str(e),flush=True);traceback.print_exc()
def panel(p,id):p.evaluate('(id)=>showPanel(id)',id)
def click(p,id):p.locator('#'+id).click()
def fill(p,id,value):p.locator('#'+id).fill(value)
def select(p,id,value):p.locator('#'+id).select_option(value)
def choose(p,*keys):
 for k in keys:p.locator(f'[data-agent-key="{k}"]').check()
def download(p,id):
 with p.expect_download(timeout=15000) as d:click(p,id)
 return Path(d.value.path()).read_bytes()
def package(p,keys):
 panel(p,'export');choose(p,*keys);click(p,'agentPrepare');expect(p.locator('#agentPrepared')).to_be_visible(timeout=15000);p.locator('#agentConfirm').check();data=download(p,'agentDownload');h=p.locator('#agentLastHash').inner_text();assert verify(io.BytesIO(data),h)['externalManifestMatch'];return data,h
def archive(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:return {n:z.read(n) for n in z.namelist()}
def repack(entries):
 d=dict(entries);m=json.loads(d['MANIFEST.json']);m['files']=[{'path':n,'bytes':len(v),'sha256':sha(v)} for n,v in d.items() if n not in {'MANIFEST.json','SHA256SUMS.txt'}];d['MANIFEST.json']=json.dumps(m).encode();d['SHA256SUMS.txt']=''.join(f'{sha(v)}  {n}\n' for n,v in d.items() if n!='SHA256SUMS.txt').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_STORED) as z:
  for n,v in d.items():z.writestr(n,v)
 return out.getvalue()
def rejected(data):
 try:verify(io.BytesIO(data))
 except (ValueError,TypeError,KeyError,zipfile.BadZipFile,UnicodeError):return
 raise AssertionError('Malformed package accepted')
def upload(p,id,data):p.locator('#'+id).set_input_files(fixture('fixture.json',json.dumps(data).encode(),'application/json'))
base=['f:type','f:operation','f:title','f:id','f:summary']
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
 def fresh(old=False):
  p=c.new_page();p.set_default_timeout(7000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content((R/'reference/SHAYE-Content-Desk-V2.0.html' if old else H).read_text());p.locator('[data-depth="expert"]').click() if p.locator('[data-depth="expert"]').is_visible() else p.evaluate("setDepth('expert')");return p
 def setup(p,typ='post',extra=None):
  d=dict(type=typ,operation='new',title='Synthetic intake',id='synthetic-intake',summary='Synthetic description',rights='own',rightsBasis='Synthetic rights proof',aiPermission='allowed',aiService='Codex')
  if typ=='post':d.update(intro='Synthetic introduction',postDate='2024-02-29',language='de',weight='2')
  if extra:d.update(extra)
  p.evaluate('(d)=>{Object.assign(state.fields,d);renderAll();showPanel("export")}',d)
 saved={}
 def catalog():
  p=fresh();setup(p);panel(p,'projects');raw=download(p,'exportCatalog');data,h=package(p,base+['f:intro']);v=json.loads(archive(data)['02_CONTENT.json']);assert v['schema']==SCHEMA and v['reference']=='RC1 / 27812d1';assert v['contract']['catalogSha256']==sha(raw) and v['contract']['catalogSource']=='embedded' and v['contract']['foundationHead'] is None
  panel(p,'projects');upload(p,'catalogFile',dict(format='shaye-route-inventory',version=1,reference='SYNTHETIC-CATALOG-202',routes=['/','/test/']));expect(p.locator('#catalogStatus')).to_contain_text('SYNTHETIC-CATALOG-202');raw=download(p,'exportCatalog');data,h=package(p,base+['f:intro','f:language','f:weight','f:postDate']);v=json.loads(archive(data)['02_CONTENT.json']);assert v['reference']=='SYNTHETIC-CATALOG-202' and v['contract']['catalogReference']==v['reference'];assert v['contract']['contentReference']=='SHAYE V1.0.0-RC1 / 27812d1' and v['contract']['catalogSha256']==sha(raw) and v['contract']['catalogSource']=='imported' and v['contract']['foundationHead'] is None;saved.update(data=data,hash=h);p.close();return 'Actual exported inventory bytes independently hashed; historical content and imported catalog never mistaken for a verified HEAD.'
 check('PR-001: Inventarherkunft und Hash an Paket gebunden',catalog)
 def invalidate_catalog():
  p=fresh();setup(p);choose(p,*base,'f:intro');click(p,'agentPrepare');expect(p.locator('#agentPrepared')).to_be_visible();p.locator('#agentConfirm').check();panel(p,'projects');upload(p,'catalogFile',dict(format='shaye-route-inventory',version=1,reference='Another catalog',routes=['/']));expect(p.locator('#catalogStatus')).to_contain_text('Another catalog');panel(p,'export');assert p.locator('#agentDownload').is_disabled() and p.locator('#agentPrepared').is_hidden();assert p.locator('[data-agent-key]:checked').count()==0;p.close();return 'Changed catalog invalidates prepared bytes and selection.'
 check('PR-001: Inventarwechsel sperrt alte Ausgabe',invalidate_catalog)
 def contact():
  p=fresh();setup(p,'profile',{'contact':'private@example.invalid'});assert p.evaluate('validate().missing')==[];assert p.locator('#agentPrepare').is_disabled() and 'Kontaktadresse bleibt privat' in p.locator('#agentGate').inner_text();assert p.locator('[data-agent-key="f:contact"]').count()==0;panel(p,'review');assert 'Export-Mindestangabe fehlt' in p.locator('#agentReviewGate').inner_text();panel(p,'inhalt');fill(p,'f-positioning','Synthetic position');data,_=package(p,base+['f:positioning']);assert b'private@example.invalid' not in b'\n'.join(archive(data).values());p.close();return 'Private master can be complete; explicit separate export gate and actual valid package without contact.'
 check('PR-002: Privat- und Export-Mindestanforderungen getrennt',contact)
 def semantics():
  orig=archive(saved['data']);v=json.loads(orig['02_CONTENT.json']);assert v['fields']['weight']=='2' and v['fields']['postDate']=='2024-02-29'
  for key,val in [('language','invalid-enum'),('weight','not-a-number'),('weight','9007199254740992'),('weight','1.5'),('postDate','2025-02-29'),('id','Invalid ID'),('title','x'*301),('target','/%ZZ'),('target','/safe/#bad anchor')]:
   d=dict(orig);v=json.loads(d['02_CONTENT.json']);v['fields'][key]=val;d['02_CONTENT.json']=json.dumps(v).encode();rejected(repack(d))
  for key,val in [('catalogReference','different'),('catalogSha256','bad'),('foundationHead','a'*40),('catalogSource','fake')]:
   d=dict(orig);v=json.loads(d['02_CONTENT.json']);v['contract'][key]=val;d['02_CONTENT.json']=json.dumps(v).encode();rejected(repack(d))
  p=fresh();setup(p,'software',{'purpose':'Synthetic purpose','softwareDescription':'Synthetic description','repo':'https://example.invalid/path','checkedDate':'2026-12-31','verifiedHead':'a'*40});data,_=package(p,base+['f:purpose','f:softwareDescription','f:repo','f:checkedDate','f:verifiedHead']);orig=archive(data)
  for val in ['http://example.invalid/','https://user:password@example.invalid/','https://','https://example.invalid:99999/','https://example.invalid/with space']:
   d=dict(orig);v=json.loads(d['02_CONTENT.json']);v['fields']['repo']=val;d['02_CONTENT.json']=json.dumps(v).encode();rejected(repack(d))
  p.close();return '18 internally rehashed semantic/provenance mutations rejected, actual valid post and software exports verified.'
 check('PR-003: Semantische Negativmatrix mit neu berechneten Hashes',semantics)
 def parity():
  p=fresh();data=p.evaluate("""()=>{const out={};for(const [type] of types){if(type==='download')continue;state.fields.type=type;out[type]={rules:agentFieldRules(),minimum:agentRequirements()}}return out}""")
  for typ,entry in data.items():
   assert set(entry['rules'])==COMMON|PROFILES[typ]
   assert entry['rules']=={k:FIELD_RULES[k] for k in entry['rules']}
   assert [set(g) for g in entry['minimum']]==MINIMUM[typ]
  p.close();return 'Every exportable profile: exact enum, field kind, max length, field and minimum parity.'
 check('PR-003: Vollständiger Browser-/Verifier-Vertragsabgleich',parity)
 def legacy():
  p=fresh(True);setup(p);data,_=package(p,base+['f:intro','f:language','f:weight']);v=verify(io.BytesIO(data));assert v['schema']=='shaye-agent-intake/1' and v['catalogProvenance']=='legacy-unbound';d=archive(data);ct=json.loads(d['02_CONTENT.json']);ct['fields']['language']='unknown';d['02_CONTENT.json']=json.dumps(ct).encode();rejected(repack(d));p.close();return 'Actual historical V2.0 export accepted as legacy, invalid legacy enum rejected.'
 check('Kompatibilität: historisches Intake /1 und neues /2',legacy)
 def scope():
  p=fresh();setup(p);p.evaluate("()=>{for(const [id,share] of [['one.png','allowed'],['two.png','denied'],['three.png','local']]){const m=makeMedia(id);m.aiShare=share;}renderAll()}");panel(p,'rechte');select(p,'f-audience','application');assert p.evaluate('state.fields.aiPermission')=='unknown';assert p.evaluate('state.media.map(m=>m.aiShare)')==['unknown','denied','local'];select(p,'f-aiPermission','denied');fill(p,'f-rightsBasis','Changed rights proof');assert p.evaluate('state.fields.aiPermission')=='denied';p.close();return 'Changed usage/rights invalidates positive claims only; negative restrictions retained.'
 check('Nutzungsrahmenwechsel: positive Bestätigungen verfallen',scope)
 def media_scope():
  p=fresh();setup(p);p.evaluate("()=>{for(const n of ['one.png','two.png']){const m=makeMedia(n);m.aiShare='allowed';}renderAll();showPanel('medien')}");p.get_by_role('button',name='M01 bearbeiten',exact=True).click();fill(p,'m-M01-rightsBasis','Changed scope');assert p.evaluate('state.media[0].aiShare')=='unknown';select(p,'m-M01-aiShare','allowed');click(p,'mediaSelectAll');select(p,'batchField','role');select(p,'batchChoice','process');click(p,'batchApply');assert p.evaluate('state.media.map(m=>m.aiShare)')==['unknown','unknown'];p.close();return 'Individual and batch changes invalidate positive media claims.'
 check('Medienrechte: Einzel- und Stapelbearbeitung',media_scope)
 def restore():
  p=fresh();setup(p);p.evaluate("()=>{const m=makeMedia('one.png');m.aiShare='allowed';m.rights='own';renderAll();checkpoint();state.fields.aiPermission='denied';state.fields.rights='restricted';m.aiShare='local';m.rights='restricted';renderAll();showPanel('projects')}");p.get_by_role('button',name='Version 1 wiederherstellen').click();assert p.evaluate('state.fields.aiPermission')=='denied' and p.evaluate('state.fields.rights')=='restricted';assert p.evaluate('state.media[0].aiShare')=='local' and p.evaluate('state.media[0].rights')=='restricted';assert p.evaluate('projectById().history.length')==2 and p.evaluate('projectById().history[0].draft.fields.aiPermission')=='allowed';before=p.evaluate('workspaceSnapshot()');bad=json.loads(json.dumps(before));bad['projects'][0]['draft'].pop('media');upload(p,'workspaceFile',bad);expect(p.locator('#status')).to_contain_text('nicht geöffnet');assert p.evaluate('workspaceSnapshot()')==before;p.close();return 'Historical snapshot untouched; recovery does not reactivate prior positive claims; malformed backup rejected without state change.'
 check('Recovery: historische Rechte, Schutzversion, fehlerhaftes Backup',restore)
 def catalog_bad():
  p=fresh();setup(p);panel(p,'projects');before=p.evaluate('workspaceSnapshot()');forbidden=[['/%2fhidden/'],['/%252fhidden/'],['/%ZZ/']];
  for paths in forbidden:
   upload(p,'catalogFile',dict(format='shaye-route-inventory',version=1,reference='BAD',routes=paths));expect(p.locator('#status')).to_contain_text('nicht geöffnet');assert p.evaluate('workspaceSnapshot()')==before
  upload(p,'catalogFile',dict(format='shaye-route-inventory',version=1,reference='BAD',routes=['/'],unknown='private'));expect(p.locator('#status')).to_contain_text('nicht geöffnet');assert p.evaluate('workspaceSnapshot()')==before;p.close();return 'Ambiguous encoding and unknown inventory fields rejected atomically.'
 check('Routeninventar: fail-closed Import',catalog_bad)
 browser=b.version;b.close()
check('Keine externen Anfragen und Laufzeitfehler',lambda: (None if not errors and not foreign else (_ for _ in ()).throw(AssertionError((errors,foreign)))))
(E/'hardening-results.json').write_text(json.dumps(dict(browser=browser,sha256=sha(H.read_bytes()),results=results,errors=errors,externalRequests=foreign),ensure_ascii=False,indent=2)+'\n');print(f'{sum(x["status"]=="PASS" for x in results)}/{len(results)} PASS');assert all(x['status']=='PASS' for x in results)
