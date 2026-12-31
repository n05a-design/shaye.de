#!/usr/bin/env python3
"""V2.3 real Chromium document UI; synthetic content, no release authorization."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
import hashlib,json,os,traceback,io,zipfile,sys
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence';sys.path.insert(0,str(R))
from verify_intake import verify
sha=lambda b:hashlib.sha256(b).hexdigest();results=[];errors=[];foreign=[]
def check(name,fn):
 try: detail=fn();results.append(dict(name=name,status='PASS',detail=detail));print('PASS',name,detail or '',flush=True)
 except Exception as e:results.append(dict(name=name,status='FAIL',detail=str(e)));print('FAIL',name,str(e),flush=True);traceback.print_exc()
def panel(p,id):p.evaluate('(id)=>showPanel(id,false)',id)
def click(p,id):p.locator('#'+id).click()
def fill(p,id,v):p.locator('#'+id).fill(v)
def select(p,id,v):p.locator('#'+id).select_option(v)
def expand(p,id):p.evaluate('(id)=>document.getElementById(id).open=true',id)
def dl(p,id):
 with p.expect_download(timeout=15000) as d:click(p,id)
 return Path(d.value.path()).read_bytes()
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,color_scheme='dark')
 def fresh(reference=False):
  p=c.new_page();p.set_default_timeout(8000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content((R/'reference/SHAYE-Content-Desk-V2.2.html' if reference else H).read_text());return p
 def seed(p,values):p.evaluate('(d)=>{Object.assign(state.fields,d);renderAll();syncProject()}',values)
 def delta(p,op='update'):
  seed(p,dict(type='post',title='Synthetic Journal',id='synthetic-journal',operation=op,target='/blog/balance/',summary='Synthetic summary',intro='Existing draft',targetDetail='Preserve navigation',rights='own',aiPermission='allowed',aiService='Codex',storagePermission='allowed'));panel(p,'inhalt');expand(p,'edDeltaBox');select(p,'edDeltaField','intro');fill(p,'edDeltaSource','Private snapshot 01');fill(p,'edDeltaOld','Old published wording');fill(p,'edDeltaNew','New editorial wording')
 def templates():
  p=fresh();seed(p,dict(title='Protected original',summary='Do not copy'));p.evaluate("state.modules=[{type:'overview',title:'Private title',refs:'',fit:'auto',notes:'private note'},{type:'grid',title:'Private grid',refs:'M01',fit:'cover',notes:'private note'}];syncProject();showPanel('projects',false)");p.locator('#edTemplateType').locator('..').locator('..').evaluate('(e)=>e.open=true');select(p,'edTemplateType','case');select(p,'edTemplateStructure','P0001');click(p,'edTemplateNew');assert p.evaluate('state.modules.map(m=>[m.type,m.title,m.refs,m.notes,m.fit])')==[['overview','','','','auto'],['grid','','','','auto']];assert p.evaluate('state.fields.summary||""')=='';assert p.evaluate('library.projects[0].draft.modules[0].title')=='Private title'
  for typ in ['professional','series','family','software','post','profile','experiment','download','other']:
   panel(p,'projects');select(p,'edTemplateType',typ);click(p,'edTemplateNew');assert p.evaluate('state.fields.type')==typ;assert p.locator('#edTasks .editorial-row').count()>=3;assert p.evaluate('!state.fields.summary&&state.fields.aiPermission==="unknown"')
  assert p.evaluate('library.projects.length')==11;p.close();return '10 profiles, new draft only, safe module skeleton, original intact.'
 check('Profile templates and reusable composition skeleton',templates)
 def tasks():
  p=fresh();seed(p,dict(type='case',title='Case',id='case',summary='Summary',role='Own role',idea='Concept'));panel(p,'inhalt');expect(p.locator('#edGuideStatus')).to_contain_text('5/5');p.get_by_role('button',name='Angabe bearbeiten: Eigene Rolle / Beitrag',exact=False).count();p.locator('#edGuide details').evaluate('(e)=>e.open=true');click(p,'edUseComposition');assert 'Gestaltungsvorschlag' in p.evaluate('state.fields.sequenceNotes');expect(p.locator('#edUseComposition')).to_be_disabled();assert p.evaluate('state.fields.idea')=='Concept';p.close();return 'Existing alternative minimum groups and optional composition hint; no placeholder facts.'
 check('Profile completeness, optional composition and overwrite protection',tasks)
 def dashboard():
  p=fresh();seed(p,dict(type='case',title='Complete',id='complete',summary='Summary',role='Own role',idea='Concept'));p.evaluate("recordDelivery('a'.repeat(64));newProject();state.fields.title='Open';makeMedia('missing.png');renderAll();showPanel('projects',false)");select(p,'edDashboardFilter','open');assert p.locator('#edDashboardRows .editorial-row').count()==1;expect(p.locator('#edDashboardRows')).to_contain_text('Open');select(p,'edDashboardFilter','media');assert p.locator('#edDashboardRows .editorial-row').count()==1;select(p,'edDashboardFilter','delivery');assert p.locator('#edDashboardRows .editorial-row').count()==1;p.get_by_role('button',name='Redaktionelle Aufgaben P0002').click();assert p.evaluate('activePanel')=='inhalt';p.close();return 'Active projects only, filters and actual project navigation.'
 check('Dashboard counts and direct task navigation',dashboard)
 def reuse():
  p=fresh();seed(p,dict(title='Source',idea='Reusable text',rights='own',aiPermission='allowed'));p.evaluate("newProject();Object.assign(state.fields,{title:'Destination',idea:'Protected text',rights:'own',aiPermission:'allowed',aiService:'Codex',storagePermission:'allowed'});renderAll();showPanel('inhalt',false)");expand(p,'edReuseBox');select(p,'edSource','P0001');select(p,'edSourceField','idea');select(p,'edDestField','idea');expect(p.locator('#edReusePreview')).to_have_value('Reusable text');assert p.evaluate('state.fields.idea')=='Protected text';click(p,'edReuseApply');assert p.evaluate('state.fields.idea')=='Reusable text';assert p.evaluate('state.fields.rights')=='unknown' and p.evaluate('state.fields.aiPermission')=='unknown' and p.evaluate('state.fields.storagePermission')=='unknown';assert p.evaluate('library.projects[0].draft.fields.idea')=='Reusable text';p.close()
 check('Text reuse preview, confirmed overwrite, re-attestation and source protection',reuse)
 def restricted():
  p=fresh();seed(p,dict(title='Restricted',idea='Private content',rights='restricted'));p.evaluate("newProject();showPanel('inhalt',false)");expand(p,'edReuseBox');assert p.locator('#edSource option').count()==1;p.evaluate("library.projects[0].draft.fields.rights='own';library.projects[0].draft.fields.sensitive='PRIVATE';renderEditorial(validate())");assert p.locator('#edSource option').count()==1;p.evaluate("library.projects[0].draft.fields.sensitive='';library.projects[0].draft.fields.aiPermission='local';renderEditorial(validate())");assert p.locator('#edSource option').count()==1;assert 'Private content' not in p.locator('#edReusePreview').input_value();p.close()
 check('Restricted, local-only and sensitive source exclusion',restricted)
 def applydelta():
  p=fresh();delta(p);before=p.evaluate('snapshot()');click(p,'edDeltaPreview');assert p.evaluate('snapshot()')==before;expect(p.locator('#edDeltaResult')).to_contain_text('Old published wording');expect(p.locator('#edDeltaResult')).to_contain_text('Existing draft');click(p,'edDeltaApply');assert p.evaluate('state.fields.intro')=='New editorial wording';detail=p.evaluate('state.fields.targetDetail');assert all(x in detail for x in ['Preserve navigation','Old published wording','New editorial wording','Private snapshot 01','nicht verifiziert']);assert p.evaluate('state.fields.aiPermission')=='unknown';panel(p,'export');raw=dl(p,'downloadDraftReport');assert b'New editorial wording' in raw and b'Old published wording' in raw and b'**Release:** HOLD' in raw;p.close()
 check('Delta preview, actual local Markdown download and preservation of existing order',applydelta)
 def intake():
  p=fresh();delta(p);click(p,'edDeltaPreview');click(p,'edDeltaApply');panel(p,'export');expect(p.locator('#agentPrepare')).to_be_disabled();seed(p,dict(rights='own',rightsBasis='Synthetic rights evidence',aiPermission='allowed',aiService='Codex'));panel(p,'export');assert not p.evaluate('agentGate()'),p.evaluate('agentGate()')
  for key in ['type','operation','title','summary','target','targetDetail','intro']:p.locator(f'[data-agent-key="f:{key}"]').check()
  click(p,'agentPrepare');expect(p.locator('#agentPrepared')).to_be_visible(timeout=20000);p.locator('#agentConfirm').check();raw=dl(p,'agentDownload');h=p.locator('#agentLastHash').inner_text();assert verify(io.BytesIO(raw),h)['externalManifestMatch'];z=zipfile.ZipFile(io.BytesIO(raw));content=json.loads(z.read('02_CONTENT.json'));assert content['fields']['intro']=='New editorial wording' and 'Old published wording' in content['fields']['targetDetail'];assert content['fields']['operation']=='update';p.close();return 'Actual ZIP /2, independently verified manifest and selected delta fields, explicit renewed permission.'
 check('Delta to actual agent intake /2 with independent verifier',intake)
 def stale():
  p=fresh();delta(p);click(p,'edDeltaPreview');fill(p,'edDeltaNew','Changed after preview');expect(p.locator('#edDeltaApply')).to_be_disabled();click(p,'edDeltaPreview');p.evaluate("state.fields.targetDetail='Changed in parallel';refresh()");expect(p.locator('#edDeltaApply')).to_be_disabled();click(p,'edDeltaPreview');panel(p,'auftrag');fill(p,'f-target','/not-in-inventory/');panel(p,'inhalt');expect(p.locator('#edDeltaPreview')).to_be_disabled();expect(p.locator('#edDeltaApply')).to_be_disabled();assert p.evaluate('state.fields.intro')=='Existing draft';p.close()
 check('Changed draft, changed input and unknown route invalidate delta',stale)
 def append():
  p=fresh();delta(p,'append');click(p,'edDeltaPreview');click(p,'edDeltaApply');assert 'Operation: Ergänzen' in p.evaluate('state.fields.targetDetail');fill(p,'edDeltaSource','Source 2');fill(p,'edDeltaOld','Prior');fill(p,'edDeltaNew','Another');click(p,'edDeltaPreview');expect(p.locator('#edDeltaStatus')).to_contain_text('bereits ein Delta-Auftrag');expect(p.locator('#edDeltaApply')).to_be_disabled();p.close()
 check('Append semantics and duplicate field order blocked',append)
 def recovery():
  p=fresh();delta(p);click(p,'edDeltaPreview');click(p,'edDeltaApply');panel(p,'projects');raw=dl(p,'recDownload');q=fresh();q.locator('#recFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':raw});expect(q.locator('#recStatus')).to_contain_text('Integrität bestätigt',timeout=20000);assert q.evaluate('state.fields.intro')=='New editorial wording';assert 'Private snapshot 01' in q.evaluate('state.fields.targetDetail');q.close();old=fresh(reference=True);old.locator('#recFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':raw});expect(old.locator('#recStatus')).to_contain_text('Integrität bestätigt',timeout=20000);assert old.evaluate('state.fields.intro')=='New editorial wording' and 'Private snapshot 01' in old.evaluate('state.fields.targetDetail');back=dl(old,'recDownload');old.close();latest=fresh();latest.locator('#recFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':back});expect(latest.locator('#recStatus')).to_contain_text('Integrität bestätigt',timeout=20000);assert latest.evaluate('state.fields.intro')=='New editorial wording' and 'Private snapshot 01' in latest.evaluate('state.fields.targetDetail');latest.close();p.close();return 'Actual V2.3 → V2.2 → V2.3 recovery with preserved editorial fields.'
 check('Portable recovery roundtrip with applied delta and unchanged contract',recovery)
 def ui():
  p=fresh();seed(p,dict(type='series',title='Photo series',summary='Sample'));panel(p,'inhalt');expand(p,'edReuseBox');expand(p,'edDeltaBox');n=0
  for w in [320,390,768,1024,1440]:
   for theme in ['dark','light']:
    p.set_viewport_size({'width':w,'height':950});p.evaluate('t=>document.documentElement.dataset.theme=t',theme)
    for id in ['inhalt','projects']:
     panel(p,id);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,theme,id);n+=1
  panel(p,'inhalt');p.screenshot(path=str(E/'editorial-desktop.png'),full_page=True);assert p.evaluate('()=>{const a=[...document.querySelectorAll("[id]")].map(x=>x.id);return a.length===new Set(a).size}');p.close();assert not foreign and not errors,(foreign,errors);return f'{n} combinations, unique IDs, no foreign requests or runtime errors.'
 check('Responsive and runtime checks',ui)
 b.close()
(E/'editorial-results.json').write_text(json.dumps({'sha256':sha(H.read_bytes()),'results':results},ensure_ascii=False,indent=2)+'\n');print(f'{sum(r["status"]=="PASS" for r in results)}/{len(results)} PASS',flush=True);assert all(r['status']=='PASS' for r in results)
