#!/usr/bin/env python3
"""Synthetic local Git checkout plus actual Content Desk browser export; not the Foundation runtime."""
from pathlib import Path
import hashlib,io,json,os,subprocess,sys,tempfile,zipfile,traceback
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
from media import raster,fixture
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html';sys.path.insert(0,str(R))
from foundation_bridge import snapshot,encoded,digest,load_package,plan,report,photo_entries,output_dir,SCHEMA,SOURCE_PATHS
from verify_intake import verify,j
results=[]
def check(name,fn):
 try: detail=fn();results.append(dict(name=name,status='PASS',detail=detail));print('PASS',name,detail or '',flush=True)
 except Exception as e:results.append(dict(name=name,status='FAIL',detail=str(e)));print('FAIL',name,str(e),flush=True);traceback.print_exc()
def reject(fn):
 try:fn()
 except (ValueError,OSError,KeyError,TypeError,zipfile.BadZipFile,subprocess.CalledProcessError):return
 raise AssertionError('Expected rejection')
def g(root,*args):return subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.STDOUT)
def put(path,blob):path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(blob)
def repack(data,changes):
 d=dict(data);d.update(changes);m=j(d['MANIFEST.json']);m['files']=[{'path':n,'bytes':len(v),'sha256':digest(v)} for n,v in d.items() if n not in {'MANIFEST.json','SHA256SUMS.txt'}];d['MANIFEST.json']=encoded(m);d['SHA256SUMS.txt']=''.join(digest(v)+'  '+n+'\n' for n,v in d.items() if n!='SHA256SUMS.txt').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_STORED) as z:
  for n,v in d.items():z.writestr(n,v)
 return out.getvalue(),digest(d['MANIFEST.json'])
with tempfile.TemporaryDirectory() as td:
 t=Path(td).resolve();root=t/'foundation';root.mkdir();g(root,'init','-q');g(root,'config','user.name','Synthetic QA');g(root,'config','user.email','qa@example.invalid')
 
 for path in SOURCE_PATHS:put(root/path,b'{}\n' if path.endswith('.json') else b'Synthetic fixture, not Foundation; never executed\n')
 g(root,'add','.');g(root,'commit','-qm','Synthetic fixture')
 catalog=t/'catalog/catalog.json';site=t/'site';db={'pages':[{'id':'existing','slug':'existing','kind':'series'},{'id':'old-experiment','slug':'old-experiment','kind':'experiment'}],'media':{},'variants':[],'videos':[],'downloads':[],'shots':{}};put(catalog,encoded(db));put(site/'index.html',b'<h1>Home</h1>');put(site/'existing/index.html',b'<h1 id="strecke">Existing</h1><p id="duplicate"></p><p id="duplicate"></p>')
 args=['--foundation',str(root),'--catalog',str(catalog),'--site',str(site)];bridge=[sys.executable,str(R/'foundation_bridge.py')]
 s=snapshot(root,catalog,site);actual={}
 def inventory():
  raw=subprocess.check_output(bridge+['inventory',*args]);assert raw==encoded(s['inventory']);assert j(raw)['routes']==['/','/existing/'];assert s['head']==g(root,'rev-parse','HEAD').decode().strip();return 'Real local synthetic Git HEAD; exact route inventory bytes; source and snapshot digest.'
 check('Git- und Routen-Snapshot',inventory)
 def browser():
  with sync_playwright() as pw:
   b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},accept_downloads=True);p=c.new_page();p.set_default_timeout(10000);errors=[];foreign=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content(H.read_text());assert p.evaluate('VERSION')=='2.5.2';p.locator('#catalogFile').set_input_files(fixture('inventory.json',encoded(s['inventory']),'application/json'));expect(p.locator('#catalogStatus')).to_contain_text(s['head']);p.evaluate("showPanel('auftrag')");p.locator('#f-type').select_option('series');p.locator('#f-title').fill('Synthetic series');p.locator('#f-id').fill('synthetic-series');p.locator('#f-summary').fill('Synthetic summary');p.evaluate("setDepth('expert');showPanel('inhalt')");p.locator('#f-photoStory').fill('Synthetic story');p.evaluate("showPanel('rechte')");p.locator('#f-aiService').fill('Codex');p.locator('#f-rights').select_option('own');p.locator('#f-rightsBasis').fill('Private synthetic project proof');p.locator('#f-aiPermission').select_option('allowed');p.evaluate("showPanel('medien')");p.locator('#mediaFiles').set_input_files(fixture('synthetic.png',raster(0),'image/png'));p.locator('#mediaHash').click();expect(p.locator('#mediaHash')).to_be_enabled(timeout=20000);p.locator('#m-M01-alt').fill('Synthetic alt');p.locator('#m-M01-caption').fill('Synthetic caption');p.locator('#m-M01-rights').select_option('own');p.locator('#m-M01-rightsBasis').fill('Private synthetic media proof');p.locator('#m-M01-aiShare').select_option('allowed');p.evaluate("showPanel('export')")
   for k in ('f:type','f:operation','f:title','f:id','f:summary','f:photoStory','m:M01'):p.locator(f'[data-agent-key="{k}"]').check()
   p.locator('#agentPrepare').click();expect(p.locator('#agentPrepared')).to_be_visible(timeout=20000);p.locator('#agentConfirm').check()
   with p.expect_download(timeout=20000) as d:p.locator('#agentDownload').click()
   raw=Path(d.value.path()).read_bytes();h=p.locator('#agentLastHash').inner_text();assert verify(io.BytesIO(raw),h)['externalManifestMatch'];assert not errors and not foreign,(errors,foreign);b.close()
  file=t/'package.zip';put(file,raw);rb,data,receipt=load_package(file,h);ct=j(data['02_CONTENT.json']);assert ct['contract']['catalogSha256']==digest(encoded(s['inventory']));assert ct['contract']['foundationHead'] is None;assert b'Private synthetic media proof' not in b'\n'.join(data.values());actual.update(raw=raw,data=data,receipt=receipt,h=h,file=file);return 'Actual browser inventory import, UI photo intake and confirmed downloaded ZIP; independent receiver verified manifest.'
 check('Browser → Intake /2 → Bridge',browser)
 def makeplan(ss=s,dd=None):return plan(ss,dd or actual['data'],actual['receipt'],digest(actual['raw']))
 def valid():
  p=makeplan();assert p['status']=='READY_FOR_PRIVATE_REVIEW' and p['photoStagingAvailable'] and p['target']=='/synthetic-series/' and p['release']=='HOLD';assert p['foundationHead']==s['head'];assert b'keine gerenderte SHAYE.DE-Seite' in report(p);actual['plan']=p;return 'Deterministic plan, no repository writes, explicit historical contract and HOLD.'
 check('Korrekte private Planerzeugung',valid)
 def cli():
  out=t/'review';base=bridge+['plan',*args,'--package',str(actual['file']),'--manifest-sha256',actual['h'],'--out',str(out)];res=subprocess.run(base,capture_output=True,text=True);assert res.returncode==0,res.stderr;assert (out/'PLAN.json').read_bytes()==encoded(actual['plan']);assert (out/'PREVIEW.html').is_file();assert subprocess.run(base,capture_output=True).returncode!=0;assert not g(root,'status','--porcelain');return 'CLI preview and plan, no overwrite of existing output, Git remains clean.'
 check('CLI-Plan und Bestandsschutz',cli)
 def stage():
  rights=t/'rights.json';put(rights,encoded({'M01':'Synthetic private owner evidence'}));out=t/'photo';base=bridge+['prepare-photo',*args,'--package',str(actual['file']),'--manifest-sha256',actual['h'],'--out',str(out),'--rights',str(rights),'--rights-sha256',digest(rights.read_bytes()),'--confirm-private-storage','--plan-sha256'];bad=subprocess.run(base+['0'*64],capture_output=True);assert bad.returncode!=0 and not out.exists();ok=subprocess.run(base+[digest(encoded(actual['plan']))],capture_output=True,text=True);assert ok.returncode==0,ok.stderr;spec=j((out/'inbox/series.json').read_bytes());assert spec=={'id':'synthetic-series','title':'Synthetic series','summary':'Synthetic summary','tags':[],'photos':[{'file':'M01.png','alt':'Synthetic alt','caption':'Synthetic caption','rightsBasis':'Synthetic private owner evidence','selected':True}]};assert (out/'inbox/M01.png').read_bytes()==raster(0);assert j((out/'STAGING-RECEIPT.json').read_bytes())['rightsSha256']==digest(rights.read_bytes());assert not g(root,'status','--porcelain');return 'Explicit rights supplied locally; native historical series.json shape; exact media bytes; confirmed plan hash; no automatic native import.'
 check('Privater Foto-Eingang und Planbindung',stage)
 def changed():
  old=(site/'index.html').read_bytes();put(site/'index.html',old+b'<!-- changed -->');ss=snapshot(root,catalog,site);p=makeplan(ss);assert p['status']=='BLOCKED' and not p['photoStagingAvailable'];put(site/'index.html',old);return 'Preview changes invalidate imported snapshot even with unchanged routes and HEAD.'
 check('Stale Snapshot / Inventar',changed)
 def conflicts():
  for op,ident,target in [('new','existing','/existing/'),('update','existing','/missing/'),('update','existing','/existing/#duplicate'),('append','existing','/existing/#absent'),('update','other-id','/existing/#strecke')]:
   ct=j(actual['data']['02_CONTENT.json']);ct['fields'].update(operation=op,id=ident,target=target,targetDetail='Synthetic change');dd=dict(actual['data']);dd['02_CONTENT.json']=encoded(ct);assert makeplan(s,dd)['status']=='BLOCKED',(op,ident,target)
  ct=j(actual['data']['02_CONTENT.json']);ct['fields'].update(operation='update',id='existing',target='/existing/#strecke',targetDetail='Synthetic change');dd=dict(actual['data']);dd['02_CONTENT.json']=encoded(ct);p=makeplan(s,dd);assert p['status']=='READY_FOR_PRIVATE_REVIEW' and not p['photoStagingAvailable'];return 'Existing ID, route, missing/duplicate anchor and mismatched ID rejected; valid update only proposal.'
 check('Routen-, ID- und Sprungzielkonflikte',conflicts)
 def collision():
  m=j(actual['data']['03_MEDIA_MANIFEST.json'])[0];x=dict(db);x['media']={'existing-image':{'id':'existing-image','sha256':m['sha256'],'rights':'restricted','usages':[{'sha256':m['sha256'],'rights':'restricted'}],'sizes':[{'sha256':'a'*64}]}};put(catalog,encoded(x));ss=snapshot(root,catalog,site);p=makeplan(ss);assert p['status']=='BLOCKED' and any('eingeschränkte' in b for b in p['blockers']);x=dict(db);x['variants']=[{'id':'font-fixture','sha256':'b'*64,'outputSha256':m['sha256'],'rights':'restricted'}];put(catalog,encoded(x));p=makeplan(snapshot(root,catalog,site));assert any('eingeschränkte' in b for b in p['blockers']);put(catalog,encoded(db));return 'Restricted original and registered font derivative collision detected; no implicit rights transfer.'
 check('Medienregister / Einschränkungen',collision)
 def negative():
  reject(lambda:load_package(actual['file'],'0'*64));reject(lambda:photo_entries(actual['plan'],actual['data'],{}));reject(lambda:photo_entries(actual['plan'],actual['data'],{'M01':'','extra':'x'}));reject(lambda:output_dir(root/'bad',s,{'a':b'x'}));reject(lambda:output_dir(site/'bad',s,{'a':b'x'}));reject(lambda:output_dir(t/'bad',s,{'../outside':b'x'}));assert not (t/'bad').exists();old=(root/'AGENTS.md').read_bytes();put(root/'AGENTS.md',b'dirty');reject(lambda:snapshot(root,catalog,site));put(root/'AGENTS.md',old);return 'Missing/mismatched hashes or rights, path traversal, protected output and dirty checkout refused.'
 check('Fail-closed und keine Schreibzugriffe',negative)
 def corrupt():
  d=dict(actual['data']);m=j(d['03_MEDIA_MANIFEST.json']);bad=b'\x89PNG\r\n\x1a\n'+b'broken';m[0].update(bytes=len(bad),sha256=digest(bad));raw,h=repack(d,{'media/M01.png':bad,'03_MEDIA_MANIFEST.json':encoded(m)});file=t/'bad.zip';put(file,raw);_,data,receipt=load_package(file,h);p=plan(s,data,receipt,digest(raw));assert p['photoStagingAvailable'];reject(lambda:photo_entries(p,data,{'M01':'Synthetic evidence'}));return 'Header-valid corrupt image fails full decoder in photo staging.'
 check('Defekte Bildbytes bei Foto-Staging',corrupt)
 def escaping():
  p=dict(actual['plan']);p['fields']=dict(p['fields'],title='<script>alert(1)</script>');html=report(p);assert b'<script>' not in html and b'&lt;script&gt;' in html and b"default-src 'none'" in html;return 'Untrusted content escaped; CSP denies script/network.'
 check('Private Vorschau: HTML-escaping und CSP',escaping)
 def final():
  assert not g(root,'status','--porcelain');assert (catalog).read_bytes()==encoded(db);assert snapshot(root,catalog,site)['snapshotSha256']==s['snapshotSha256'];return 'Input fixture unchanged after all tests.'
 check('Abschlussrevision / unveränderte Eingaben',final)
(R/'evidence/foundation-bridge-results.json').write_bytes(encoded({'sha256':digest(H.read_bytes()),'bridgeSha256':digest((R/'foundation_bridge.py').read_bytes()),'scope':'synthetic local Git checkout and actual browser export; native Foundation not executed','results':results}));print(f'{sum(x["status"]=="PASS" for x in results)}/{len(results)} PASS');assert all(x['status']=='PASS' for x in results)
