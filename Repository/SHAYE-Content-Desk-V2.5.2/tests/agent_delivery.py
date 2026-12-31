#!/usr/bin/env python3
"""Synthetic browser deliveries, independently inspect ZIP/manifest/CRC/bytes in Python."""
from pathlib import Path
import hashlib,json,io,zipfile,os,traceback,sys
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
from media import raster,fixture
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; results=[]; errors=[]; foreign=[]
sha=lambda b:hashlib.sha256(b).hexdigest()
sys.path.insert(0,str(R))
from verify_intake import verify
def check(name,fn):
 try: detail=fn();results.append({'name':name,'status':'PASS','detail':detail});print('PASS',name,detail or '',flush=True)
 except Exception as e:results.append({'name':name,'status':'FAIL','detail':str(e)});print('FAIL',name,str(e),flush=True);traceback.print_exc()
def panel(p,id):p.evaluate('(id)=>showPanel(id)',id)
def click(p,id):p.locator('#'+id).click()
def choose(p,*keys):
 for k in keys:p.locator(f'[data-agent-key="{k}"]').check()
def download(p,id):
 with p.expect_download(timeout=10000) as d:click(p,id)
 return d.value.suggested_filename,Path(d.value.path()).read_bytes()
def prepare(p):
 click(p,'agentPrepare');expect(p.locator('#agentPrepared')).to_be_visible(timeout=15000)
def setup(p,with_media=False):
 p.evaluate('''()=>{Object.assign(state.fields,{title:'Synthetic case',id:'synthetic-case',summary:'A public description',role:'Design',idea:'Concept',rights:'own',rightsBasis:'PRIVATE_RIGHTS_PROOF',aiPermission:'allowed',aiService:'Codex',factEvidence:'PRIVATE_FACT_PROOF',storagePermission:'local',openQuestions:'PRIVATE_QUESTION',career:'INACTIVE_PROFILE',context:'UNSELECTED_CONTEXT'});renderAll()}''')
 if with_media:
  panel(p,'medien');p.locator('#mediaFiles').set_input_files([fixture('private-name.png',raster(0),'image/png'),fixture('excluded.png',raster(1),'image/png')]);click(p,'mediaHash');expect(p.locator('#mediaHash')).to_be_enabled(timeout=20000)
  p.evaluate('''()=>{Object.assign(state.media[0],{aiShare:'allowed',rights:'own',rightsBasis:'PRIVATE_MEDIA_RIGHTS',alt:'Synthetic image',caption:'Caption',notes:'PRIVATE_MEDIA_NOTE'});Object.assign(state.media[1],{aiShare:'denied',rights:'restricted',role:'evidence',notes:'EXCLUDED_MEDIA'});state.modules.push({type:'cover',title:'Cover',refs:'private-name.png',fit:'cover',notes:'Approved composition note'});renderAll()}''')
 panel(p,'export')
def defaults(p):choose(p,'f:type','f:operation','f:title','f:id','f:summary','f:role','f:idea')
def archive(data):
 assert verify(io.BytesIO(data))['release']=='HOLD'
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert z.testzip() is None; entries={n:z.read(n) for n in z.namelist()};assert len(entries)==len(z.namelist());assert set(entries)=={'00_README.md','01_AGENT_TASK.md','02_CONTENT.json','03_MEDIA_MANIFEST.json','04_COMPOSITION.json','05_REVIEW.json','MANIFEST.json','SHA256SUMS.txt'}|{n for n in entries if n.startswith('media/')}
  m=json.loads(entries['MANIFEST.json']);assert m['release']=='HOLD';assert {x['path'] for x in m['files']}==set(entries)-{'MANIFEST.json','SHA256SUMS.txt'}
  for x in m['files']:assert len(entries[x['path']])==x['bytes'] and sha(entries[x['path']])==x['sha256']
  sums=dict((n,h) for h,n in (l.split('  ',1) for l in entries['SHA256SUMS.txt'].decode().splitlines()));assert set(sums)==set(entries)-{'SHA256SUMS.txt'};assert all(sha(entries[n])==h for n,h in sums.items());return entries
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},color_scheme='dark',accept_downloads=True)
 def fresh(old=False):
  p=c.new_page();p.set_default_timeout(6000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content((R/'reference/SHAYE-Content-Desk-V1.5.html' if old else H).read_text());panel(p,'export');return p
 def blocked():
  p=fresh();assert p.locator('#agentPrepare').is_disabled();setup(p);assert p.locator('#agentPrepare').is_enabled();assert p.locator('[data-agent-key]:checked').count()==0;click(p,'agentPrepare');expect(p.locator('#agentStatus')).to_contain_text('Pflichtfeld');assert p.locator('#agentDownload').is_disabled();p.close();return 'Default deny and no preselection.'
 check('Fail-closed Grundzustand und Pflichtauswahl',blocked)
 def gate():
  p=fresh();setup(p)
  for key,val in [('aiPermission','denied'),('rights','restricted'),('sensitive','Confidential'),('redaction','Remove name'),('target','/oase/')]:
   old=p.evaluate('(k)=>state.fields[k]||""',key);p.evaluate('([k,v])=>{state.fields[k]=v;renderAll();showPanel("export")}',[key,val]);assert p.locator('#agentPrepare').is_disabled(),key;p.evaluate('([k,v])=>{state.fields[k]=v;renderAll();showPanel("export")}',[key,old])
  p.locator('#agentProfile').select_option('antigravity');assert p.locator('#agentPrepare').is_disabled();p.close();return 'Denied, restricted, confidentiality, redaction, route collision, recipient mismatch.'
 check('Unabhängige Sperren',gate)
 def text_only():
  p=fresh();setup(p);defaults(p);prepare(p);assert p.locator('#agentDownload').is_disabled();p.locator('#agentConfirm').check();name,data=download(p,'agentDownload');z=archive(data);content=json.loads(z['02_CONTENT.json']);assert content['fields']['title']=='Synthetic case' and set(content['fields'])=={'type','operation','title','id','summary','role','idea'};assert all(x not in b'\n'.join(z.values()) for x in [b'PRIVATE_',b'INACTIVE_PROFILE',b'UNSELECTED_CONTEXT']);assert not p.locator('#agentPrepared').is_visible();assert name.endswith('.zip');p.close();return 'Python CRC, exact manifest hashes, allowlist, no private text.'
 check('Tatsächlicher Textpaket-Download und Datenschutz',text_only)
 def media_zip():
  p=fresh();setup(p,True);assert p.locator('[data-agent-key="m:M02"]').is_disabled();defaults(p);choose(p,'m:M01','s:0');prepare(p);p.locator('#agentConfirm').check();p.screenshot(path=str(E/'delivery-dark.png'));name,data=download(p,'agentDownload');z=archive(data);assert z['media/M01.png']==raster(0);assert b'private-name.png' not in b'\n'.join(z.values()) and b'PRIVATE_MEDIA' not in b'\n'.join(z.values()) and b'excluded.png' not in b'\n'.join(z.values());assert json.loads(z['04_COMPOSITION.json'])[0]['refs']==['M01'];assert json.loads(z['03_MEDIA_MANIFEST.json'])[0]['sha256']==sha(raster(0));p.close();return 'Actual PNG bytes, neutral name, reference normalization, excluded evidence.'
 check('Medien- und Kompositionspaket mit Hashprüfung',media_zip)
 def ref_gate():
  p=fresh();setup(p,True);defaults(p);choose(p,'s:0');click(p,'agentPrepare');expect(p.locator('#agentStatus')).to_contain_text('nicht ausgewähltes Medium');assert p.locator('#agentDownload').is_disabled();p.close()
 check('Referenzabschluss ohne nicht ausgewählte Medien',ref_gate)
 def stale():
  p=fresh();setup(p);defaults(p);prepare(p);p.locator('#agentConfirm').check();p.evaluate('state.fields.summary="Changed after confirmation"');p.evaluate('downloadAgent()');assert p.locator('#agentPrepared').is_hidden();expect(p.locator('#agentStatus')).to_contain_text('Keine gültige Bestätigung');p.close()
 check('Bestätigung an exakten Entwurfsstand gebunden',stale)
 def changed():
  p=fresh();setup(p);defaults(p);prepare(p);p.locator('#agentConfirm').check();p.locator('[data-agent-key="f:idea"]').uncheck();assert p.locator('#agentDownload').is_disabled();assert p.locator('#agentPrepared').is_hidden();p.close()
 check('Auswahländerung invalidiert Bestätigung',changed)
 def legacy():
  p=fresh();setup(p);_,data=download(p,'downloadReport');assert b'PRIVATER MASTERBERICHT' in data and b'PRIVATE_RIGHTS_PROOF' in data;assert b'NUR LOKAL' in data;_,data=download(p,'saveDraft');assert json.loads(data)['fields']['factEvidence']=='PRIVATE_FACT_PROOF';p.close()
 check('Privater Master bleibt vollständig und separat',legacy)
 def receipt():
  p=fresh();setup(p);defaults(p);prepare(p);p.locator('#agentConfirm').check();_,data=download(p,'agentDownload');z=archive(data);p.evaluate('document.querySelector("#agentReceiptTemplate").closest("details").open=true');_,data=download(p,'agentReceiptTemplate');r=json.loads(data);assert r['manifestSha256']==sha(z['MANIFEST.json']);r['status']='PASS';r['findings']=['<img src=x onerror=alert(1)>'];before=p.evaluate('snapshot()');p.locator('#agentReceiptFile').set_input_files(fixture('report.json',json.dumps(r).encode(),'application/json'));expect(p.locator('#agentReceipt')).to_contain_text('nicht unabhängig geprüft');assert p.locator('#agentReceipt img').count()==0;assert p.evaluate('snapshot()')==before;r['manifestSha256']='0'*64;p.locator('#agentReceiptFile').set_input_files(fixture('report.json',json.dumps(r).encode(),'application/json'));expect(p.locator('#agentStatus')).to_contain_text('nicht zum letzten Paket');p.close()
 check('Manifestgebundener Abnahmebericht, keine Zustandsänderung',receipt)
 def migration():
  old=fresh(True);old.evaluate('state.fields.title="Actual 1.5";renderAll()');_,raw=download(old,'saveDraft');old.close();p=fresh();p.locator('#draftFile').set_input_files(fixture('old.json',raw,'application/json'));expect(p.locator('#status')).to_contain_text('Entwurf geöffnet');assert p.evaluate('state.fields.title')=='Actual 1.5';assert p.evaluate('snapshot().version')=='1.6';p.close()
 check('Tatsächlicher V1.5-Entwurfsimport',migration)
 def responsive():
  p=fresh();setup(p);defaults(p);prepare(p);for_width=[320,390,768,1024,1440]
  for width in for_width:
   p.set_viewport_size({'width':width,'height':950});assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),width
  p.set_viewport_size({'width':390,'height':844});p.locator('#agentPrepared').scroll_into_view_if_needed();p.screenshot(path=str(E/'delivery-mobile.png'));p.close();return '5 viewport widths.'
 check('Responsive Delivery',responsive)
 def file_signature():
  p=fresh();setup(p,True);p.evaluate('''async()=>{const m=state.media[0],file=new File(['not a PNG'],'private-name.png',{type:'image/png'});linkFile(m,file,true);m.sha256=await hashFile(file);showPanel('export')}''');defaults(p);choose(p,'m:M01');click(p,'agentPrepare');expect(p.locator('#agentStatus')).to_contain_text('Dateisignatur');assert p.locator('#agentDownload').is_disabled();p.close()
 check('Dateisignatur trotz gültigem Bytehash',file_signature)
 def thirdparty():
  p=fresh();setup(p);p.evaluate('state.fields.rights="third";showPanel("export")');defaults(p);click(p,'agentPrepare');expect(p.locator('#agentStatus')).to_contain_text('Drittmaterial');p.locator('#agentConditions').fill('Private integration only; no reuse.');prepare(p);p.locator('#agentConfirm').check();_,data=download(p,'agentDownload');z=archive(data);assert json.loads(z['05_REVIEW.json'])['conditions']=='Private integration only; no reuse.';p.close()
 check('Drittmaterial mit ausdrücklich formulierten Nutzungsgrenzen',thirdparty)
 def isolation():
  p=fresh();setup(p);defaults(p);prepare(p);p.locator('#agentConfirm').check();p.evaluate('newProject();showPanel("export")');assert not p.locator('#agentPrepared').is_visible();assert p.locator('[data-agent-key]:checked').count()==0;assert p.locator('#agentDownload').is_disabled();p.close()
 check('Projektwechsel löscht Ausgabebestätigung',isolation)
 def tamper():
  p=fresh();setup(p);defaults(p);prepare(p);p.locator('#agentConfirm').check();_,data=download(p,'agentDownload');z=archive(data);p.close()
  for extra in ['../private.txt','extra.json',None]:
   buf=io.BytesIO()
   with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_STORED) as out:
    for name,val in z.items():out.writestr(name,(val+b'tamper') if extra is None and name=='02_CONTENT.json' else val)
    if extra:out.writestr(extra,b'private')
   try:verify(io.BytesIO(buf.getvalue()))
   except ValueError:pass
   else:raise AssertionError('Modified package accepted: '+str(extra))
  return 'Independent recipient verifier rejects traversal, extra file and changed payload.'
 check('Empfängerverifikation: manipulierte Pakete abweisen',tamper)
 b.close()
assert not errors,errors;assert not foreign,foreign
results.append({'name':'Keine externen Requests / JS-Fehler','status':'PASS','detail':'0 / 0'})
(E/'agent-results.json').write_text(json.dumps({'sha256':sha(H.read_bytes()),'results':results,'errors':errors,'externalRequests':foreign},indent=2));assert all(x['status']=='PASS' for x in results)
