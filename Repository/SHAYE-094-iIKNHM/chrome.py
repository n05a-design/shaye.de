from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,sys,hashlib
w=Path(os.environ['R'])
manifest=json.load(open(w/'PRIVATE-Manifest.json'))
root='http://127.0.0.1:4354'
results=[]
with sync_playwright() as pw:
 for engine in ("chromium",):
  b=pw.chromium.launch(channel="chrome",headless=True)
  print("Chrome",b.version)
  if len(sys.argv)>1 and engine!=sys.argv[1]:
   b.close()
   continue
  for width,theme,js,motion in [(390,'dark',True,'reduce'),(1440,'light',True,'no-preference'),(390,'light',False,'reduce')]:
   ctx=b.new_context(viewport=dict(width=width,height=890),color_scheme=theme,java_script_enabled=js,reduced_motion=motion,service_workers='block',device_scale_factor=2 if width==390 else 1)
   errors=[]
   def route(req):
    if engine=='webkit' and req.request.url.startswith('blob:'+root+'/') and req.request.resource_type=='image':
     print('local blob image',flush=True)
     req.continue_()
    elif req.request.url.startswith(root+'/'):req.continue_()
    else:
     errors.append('network '+req.request.resource_type+' '+req.request.url)
     req.abort()
   ctx.route('**/*',route)
   p=ctx.new_page()
   p.set_default_timeout(10000)
   p.on('pageerror',lambda err:errors.append(str(err)))
   p.on('response',lambda res:errors.append(res.url) if res.status>=400 else None)
   for path in manifest['snapshot']['routes']:
    print("visit",engine,width,js,path,flush=True)
    resp=p.goto(root+path,wait_until='domcontentloaded')
    assert resp.status==200 and hashlib.sha256(resp.body()).hexdigest()==manifest['outputs'][path[1:]+'index.html']
    if not js:p.wait_for_timeout(300)
    if js:p.evaluate("Promise.race([document.fonts.ready,new Promise((_,fail)=>setTimeout(()=>fail(Error('fonts timeout')),7000))])")
    if js:data=p.evaluate('''async()=>{let images=[...document.images].filter(x=>x.offsetWidth);
      await Promise.race([Promise.all(images.map(i=>{i.loading="eager";return i.decode()})),new Promise((_,fail)=>setTimeout(()=>fail(Error("decode timeout")),8000))]);
      return {images:images.length,fonts:[...document.fonts].filter(f=>f.status==="loaded").length,
        overflow:document.documentElement.scrollWidth-innerWidth,heading:document.querySelector("main h1")?.innerText,
        nav:document.querySelectorAll("#primary a").length,visible:document.querySelector("main").innerText.length,
        ready:document.fonts.status,broken:images.filter(i=>!i.naturalWidth).length}}''')
    else:
     data=p.evaluate('''()=>({images:document.images.length,fonts:[...document.fonts].filter(f=>f.status==="loaded").length,
        overflow:document.documentElement.scrollWidth-innerWidth,heading:document.querySelector("main h1")?.innerText,
        nav:document.querySelectorAll("#primary a").length,visible:document.querySelector("main").innerText.length,
        ready:document.fonts.status,broken:[...document.images].filter(i=>i.offsetWidth&&i.complete&&!i.naturalWidth).length})''')
    assert data['nav']==8 and data['heading'] and data['visible'] and not data['broken'] and data['overflow']<=0 and not errors,(path,errors,data)
    if not js:assert p.locator('#primary a:visible').count()==8
    if js and path in ('/','/type/','/about/','/work/','/rift/','/suche/','/digitale-skulptur/','/architektur/','/oase/'):
     if path=='/type/':
      p.locator('#menu').press('Enter')
      assert p.locator('#primary a:visible').count()==8
     if path=='/architektur/':
      p.locator('.gallery figure a').first.click()
      assert p.locator('dialog').is_visible()
     p.add_script_tag(path='node_modules/axe-core/axe.min.js')
     issues=p.evaluate('''async()=> (await axe.run()).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])''')
     assert not issues,(path,issues)
    results.append(dict(engine=engine,width=width,theme=theme,js=js,motion=motion,route=path,**data))
   print(engine,width,theme,js,len(results),flush=True)
   if js:
    p.goto(root+'/')
    print('theme',flush=True)
    p.locator('#theme').click()
    assert p.evaluate('document.documentElement.dataset.theme')!=theme
    for i in range(4):
     assert p.locator('[data-slide-count]').inner_text()==f'{i+1} / 4'
     p.locator('[data-slide="1"]').click()
    p.locator('#menu').press('Enter')
    p.locator('#primary a[href="/fotografie/"]').click()
    p.wait_for_url(root+'/fotografie/')
    p.locator('[data-filter="architektur"]').click()
    assert p.locator('.card:visible').count()==1
    p.locator('[data-filter="all"]').click()
    assert p.locator('.card:visible').count()==5
    p.goto(root+'/suche/')
    p.locator('.finder input').fill('Rift')
    assert p.locator('.finder a:visible').count()>0
    p.locator('.finder select').select_option(label='Schrift')
    assert p.locator('.finder a:visible').count()>0
    p.locator('.finder button').click()
    assert p.locator('.finder a:visible').count()>5
    p.goto(root+'/rift/')
    p.locator('.tester textarea').fill('ÄÖÜ äöü ß 25 fl fi')
    p.locator('[name=tracking]').press('End')
    assert p.locator('[name=tracking]').input_value()=='0.2'
    p.locator('.tester button[type=reset]').click()
    p.wait_for_timeout(120)
    assert p.locator('[name=tracking]').input_value()=='0'
    print('gallery',flush=True)
    p.goto(root+'/architektur/')
    for mode in range(6):
     p.locator('[data-mode]').nth(mode).click()
     p.locator('.gallery figure:visible a').first.click()
     p.locator('dialog img').evaluate("e=>Promise.race([e.decode(),new Promise((_,fail)=>setTimeout(()=>fail(Error('dialog timeout')),7000))])")
     p.locator('dialog [data-step="1"]').click()
     p.keyboard.press('Escape')
     assert not p.locator('dialog').is_visible()
    print('videos',flush=True)
    p.goto(root+'/digitale-skulptur/')
    assert p.locator('video').count()==7
    for v in p.locator('video').all():
     v.scroll_into_view_if_needed()
     v.evaluate('v=>v.addEventListener("click",()=>v.play(),{once:true})')
     v.click(position={'x':90,'y':40})
     p.wait_for_function('v=>v.currentTime>0',arg=v.element_handle(),timeout=5000)
     state=v.evaluate('''async v=>{v.pause();await new Promise((ok,fail)=>{v.addEventListener('seeked',ok,{once:true});v.currentTime=Math.min(1.5,v.duration/2);setTimeout(()=>fail(Error('seek timeout')),5000)});return [v.currentTime,v.paused,v.muted,v.controls]}''')
     assert state[0]>0 and all(state[1:]),state
    p.goto(root+'/frontend-magazin/')
    if not js:p.wait_for_timeout(300)
    if js:p.evaluate("Promise.race([document.fonts.ready,new Promise((_,fail)=>setTimeout(()=>fail(Error('fonts timeout')),7000))])")
    h=p.locator('.lead h1')
    h.scroll_into_view_if_needed()
    before=h.evaluate('e=>getComputedStyle(e).fontVariationSettings')
    h.hover()
    p.wait_for_timeout(450)
    after=h.evaluate('e=>getComputedStyle(e).fontVariationSettings')
    assert (before==after)==(motion=='reduce'),(before,after)
   else:
    print('gallery',flush=True)
    p.goto(root+'/architektur/')
    assert p.locator('.gallery figure a').first.get_attribute('href').endswith('.webp')
   assert not errors,errors
   ctx.close()
  b.close()
assert len(results)==(132 if len(sys.argv)>1 else 396)
(w/('webqa-'+sys.argv[1]+'.json' if len(sys.argv)>1 else 'webqa.json')).write_text(json.dumps(results,ensure_ascii=False))
print('PASS',len(results))
