from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,os
root=Path(os.environ['R'])
out=root/sys.argv[1]
out.mkdir(exist_ok=True)
base='http://127.0.0.1:4330'
def require(ok,desc):
 if not ok: raise ValueError(desc)
def check(p,name):
 p.add_script_tag(path='node_modules/axe-core/axe.min.js')
 result=p.evaluate('''async()=> (await axe.run()).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])''')
 require(not result,(name,result))
 print(name, result,flush=True)
 return result
def inspect(p,s):
 return p.locator(s).evaluate('''e=>{let s=getComputedStyle(e),b=e.getBoundingClientRect();return [e.innerText,s.fontVariationSettings,s.letterSpacing,s.fontSize,s.lineHeight,s.backgroundColor,b.width,b.height,e.scrollWidth,s.objectFit,e.currentSrc,e.naturalWidth]}''')
with sync_playwright() as pw:
 for engine in ('chromium','firefox','webkit'):
  b=getattr(pw,engine).launch()
  print(engine,b.version,flush=True)
  for width in (390,1440):
   for theme in ('light','dark'):
    p=b.new_page(viewport=dict(width=width,height=900),color_scheme=theme,device_scale_factor=2 if width==390 else 1)
    p.set_default_timeout(10000)
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    prefix=f'{engine}-{width}-{theme}'
    rows={}
    def snap(name):
     if engine=='chromium':p.screenshot(path=out/f'{prefix}-{name}.jpg',quality=86)
    p.goto(base+'/type/')
    p.locator('#menu').press('Enter')
    if out.name=='negative-axe':
     p.locator('#menu').evaluate("e=>{e.textContent='';e.removeAttribute('aria-label')}")
    if out.name=='negative-pageerror':
     p.evaluate("()=>setTimeout(()=>{throw Error('QA pageerror')},0)")
     p.wait_for_timeout(100)
     require(not errors,errors)
    rows['index']=check(p,'index')
    p.locator('#primary a').last.focus()
    require(p.locator('#primary a').last.evaluate('e=>e.matches(":focus-visible")'),'focus')
    p.keyboard.press('Escape')
    require(p.locator('#menu').evaluate('e=>e===document.activeElement'),'menu focus')
    p.goto(base+'/')
    p.evaluate('document.fonts.ready')
    slides=p.locator('.slide')
    require(slides.count()==4,'slide count')
    for num in range(1,5):
     require(p.locator('[data-slide-count]').inner_text()==f'{num} / 4','counter')
     require(p.locator('.slide:visible a').get_attribute('href')==['/streetart/','/architektur/','/landschaft/','/oase/'][num-1],'target')
     if num==4:
      for trial in range(100):
       if p.locator('.slide:visible img').evaluate('e=>e.complete && e.naturalWidth>0'): break
       p.wait_for_timeout(50)
      else: raise ValueError('Slide image did not load')
      p.locator('.slide:visible img').evaluate('e=>e.decode()')
      snap('oase-slide')
      rows['slider']=check(p,'slider')
     p.locator('[data-slide="1"]').press('Enter')
    p.locator('[data-slide="-1"]').click()
    p.locator('.slide:visible a').click()
    require(p.url==base+'/oase/','destination')
    p.locator('[href="#strecke"]').click()
    require(p.locator('#strecke').is_visible(),'fragment')
    p.goto(base+'/about/')
    img=p.locator('.profile-intro img')
    img.evaluate('e=>e.decode()')
    rows['portrait']=inspect(p,'.profile-intro img')
    p.goto(base+'/opaque/')
    for mode in range(6):
     p.locator('[data-mode]').nth(mode).click()
     link=p.locator('.gallery figure:visible a').first
     link.click()
     img=p.locator('dialog img')
     img.evaluate('e=>e.decode()')
     require(img.get_attribute('data-canvas')=='dark','canvas')
     if mode==0:
      rows['dialog']=check(p,'dialog')
      snap('opaque-dialog')
     p.keyboard.press('Escape')
    rows['gallery']=check(p,'gallery')
    p.goto(base+'/system/#vergleich')
    p.evaluate('document.fonts.ready')
    for i,el in enumerate(p.locator('.owner-comparison .intro').all()):
     el.evaluate('e=>e.scrollIntoView({block:"center"})')
     el.locator('img').evaluate('e=>e.decode()')
     snap(f'header-{i}')
    for name in ('mixed','caps'):
     sel='.display-example.'+name
     el=p.locator(sel)
     el.evaluate('e=>e.scrollIntoView({block:"center"})')
     p.mouse.move(0,0)
     p.wait_for_timeout(200)
     rows[name]=[inspect(p,sel)]
     snap(name+'-rest')
     el.hover()
     p.wait_for_timeout(200)
     snap(name+'-hover')
     rows[name].append(inspect(p,sel))
     p.mouse.move(1,1)
     el.focus()
     p.keyboard.press('Shift+Tab')
     p.keyboard.press('Tab')
     p.wait_for_timeout(200)
     rows[name].append(inspect(p,sel))
     snap(name+'-focus')
     p.emulate_media(reduced_motion='reduce')
     require(not el.evaluate('e=>e.getAnimations().length'),'reduced')
     p.emulate_media(reduced_motion='no-preference')
    p.goto(base+'/digitale-skulptur/')
    rows['videos']=p.locator('video').evaluate_all('''async videos=>Promise.all(videos.map(async v=>{
      const img=new Image();img.src=v.poster;await img.decode();
      return [v.controls,v.muted,v.playsInline,img.width,v.currentSrc]}))''')
    require(len(rows['videos'])==7,'video count')
    rows['play']=[]
    for v in p.locator('video').all():
     v.scroll_into_view_if_needed()
     v.evaluate('''v=>{v.addEventListener("click",()=>v.play(),{once:true})}''')
     v.click(position={'x':90,'y':40})
     for trial in range(60):
      if v.evaluate('v=>v.currentTime>0 && v.readyState>=2'): break
      p.wait_for_timeout(50)
     else:raise ValueError('video action failed')
     state=v.evaluate('''async v=>{
       v.pause();const target=Math.min(1.5,v.duration/2);
       await new Promise((ok,fail)=>{v.addEventListener('seeked',ok,{once:true});v.currentTime=target;setTimeout(()=>fail(Error('seek timeout')),5000)});
       return [v.currentTime,v.paused,v.duration,v.hasAttribute('playsinline'),v.muted,v.controls]
     }''')
     require(state[0]>0 and state[1] and state[2]>0 and all(state[3:]),state)
     rows['play'].append(state)
    print(prefix,'videos',len(rows['play']),flush=True)
    for path in ('rift','opaque','ulmer-fraktur','frontend'):
     p.goto(base+'/'+path+'/')
     sel=p.locator('.tester select')
     t=p.locator('[name=tracking]')
     for i in range(sel.locator('option').count()):
      sel.select_option(index=i)
      t.press('Home')
      low=t.input_value()
      t.press('End')
      require(t.input_value()=='0.2','tracking max')
      t.evaluate("e=>{e.value=-2;e.dispatchEvent(new Event('input',{bubbles:true}))}")
      require(t.input_value()==low,'tracking min')
      p.locator('.tester textarea').fill('ÄÖÜ äöü ß 25 fl fi')
      p.locator('.tester button[type=reset]').click()
      p.wait_for_timeout(80)
      require(t.input_value()==low and sel.evaluate('e=>e.selectedIndex')==0,'reset')
     if path=='rift':rows['tester']=check(p,'tester')
    for path in ('lab','system','lab/c03-fullpage','lab/variable-font'):
     require(p.goto(base+'/'+path+'/').status==200,path)
    require(not errors,errors)
    rows['errors']=errors
    (out/f'{prefix}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    p.close()
  b.close()
