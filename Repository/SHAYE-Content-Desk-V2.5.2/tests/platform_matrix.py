#!/usr/bin/env python3
"""Document-context browser compatibility smoke + synthetic timings (not native device tests)."""
from pathlib import Path
import hashlib,json,os,time,sys,io
from playwright.sync_api import sync_playwright,expect
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html';sys.path.insert(0,str(R))
from verify_intake import verify
out={};panels=['projects','auftrag','inhalt','praesentation','medien','module','rechte','review','export']
with sync_playwright() as pw:
 for engine in ('chromium','firefox','webkit'):
  bt=getattr(pw,engine);explicit=os.environ.get({'chromium':'CHROMIUM','firefox':'SHAYE_FIREFOX','webkit':'SHAYE_WEBKIT'}[engine]);path=explicit or ('/usr/bin/chromium' if engine=='chromium' and Path('/usr/bin/chromium').exists() else bt.executable_path)
  if not Path(path).exists():out[engine]={'status':'BLOCKED','detail':'Executable not installed; no browser test claimed.'};continue
  b=None
  try:
   options={'executable_path':path} if explicit or path!=bt.executable_path else {};options.update({'args':['--no-sandbox']} if engine=='chromium' else {});b=bt.launch(**options);c=b.new_context(viewport={'width':1440,'height':1000},accept_downloads=True);p=c.new_page();p.set_default_timeout(10000);errors=[];requests=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content(H.read_text());assert p.evaluate('VERSION')=='2.5.2';p.evaluate("showPanel('auftrag')");p.locator('#f-title').fill('Synthetic platform');p.locator('#f-summary').fill('Description');p.locator('#f-type').select_option('post');p.evaluate("setDepth('expert');showPanel('inhalt')");p.locator('#f-intro').fill('Intro');p.evaluate("showPanel('rechte')");p.locator('#f-aiService').fill('Codex');p.locator('#f-rights').select_option('own');p.locator('#f-rightsBasis').fill('Synthetic proof');p.locator('#f-aiPermission').select_option('allowed');p.evaluate("showPanel('export')");
   for k in ('type','operation','title','id','summary','intro'):p.locator(f'[data-agent-key="f:{k}"]').check()
   p.locator('#agentPrepare').click();expect(p.locator('#agentPrepared')).to_be_visible(timeout=15000);p.locator('#agentConfirm').check()
   with p.expect_download(timeout=15000) as d:p.locator('#agentDownload').click()
   raw=Path(d.value.path()).read_bytes();assert verify(io.BytesIO(raw),p.locator('#agentLastHash').inner_text())['externalManifestMatch'];p.evaluate("showPanel('auftrag')");p.locator('#f-title').focus();p.keyboard.press('Tab');assert p.evaluate('document.activeElement.id')=='f-id';p.emulate_media(reduced_motion='reduce');assert p.evaluate('getComputedStyle(document.documentElement).scrollBehavior')=='auto'
   n=0
   for w in (320,768,1440):
    p.set_viewport_size({'width':w,'height':900})
    for theme in ('dark','light'):
     p.evaluate("t=>document.documentElement.dataset.theme=t",theme)
     for panel in panels:
      p.evaluate('id=>showPanel(id,false)',panel);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,theme,panel);n+=1
   p.set_viewport_size({'width':1440,'height':1000});start=time.perf_counter();p.evaluate("()=>{for(let i=0;i<1000;i++)makeMedia('synthetic-'+i+'.png');renderMedia();refresh()}");elapsed=round((time.perf_counter()-start)*1000);assert p.evaluate('state.media.length')==1000;assert p.locator('.media-card').count()==60
   assert not errors and not requests,(errors,requests);out[engine]={'status':'PASS','version':b.version,'context':'document only','responsiveCombinations':n,'synthetic1000ReferenceBuildMs':elapsed,'detail':'UI form, actual ZIP + independent verifier, keyboard order, reduced motion, responsive geometry, 1000 references, no network/errors. Timing is single synthetic observation, not an SLA.'}
  except Exception as e:out[engine]={'status':'FAIL' if b is not None else 'BLOCKED','detail':str(e)[:1200]}
  finally:
   if b:b.close()
(R/'evidence/platform-results.json').write_text(json.dumps({'sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'results':out},indent=2)+'\n');print(json.dumps(out,indent=2));assert not any(x['status']=='FAIL' for x in out.values())
