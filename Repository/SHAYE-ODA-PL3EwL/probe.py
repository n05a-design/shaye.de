from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json
out=Path(__file__).parent/sys.argv[1]
out.mkdir(exist_ok=True)
base='http://127.0.0.1:4330'
with sync_playwright() as pw:
 for engine in sys.argv[2:]:
  b=getattr(pw,engine).launch()
  print(engine,b.version,flush=True)
  data=[]
  for width in [320,390,768,1024,1440,1920]:
   for scheme in ['dark','light']:
    motion='reduce' if scheme=='light' else 'no-preference'
    p=b.new_page(viewport=dict(width=width,height=870),color_scheme=scheme,reduced_motion=motion)
    p.set_default_timeout(5000)
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    for path in ['','type/','oase/','about/','blog/','frontend-magazin/','work/','opaque/','rift/','architektur/','shaye-design/','digitale-skulptur/','system/']:
     p.goto(base+'/'+path)
     if path=='type/':p.locator('#menu').click()
     p.evaluate('document.fonts.ready')
     result=p.evaluate('''()=>{let q=s=>[...document.querySelectorAll(s)],data={overflow:document.documentElement.scrollWidth-innerWidth,labels:[],wrap:[],img:[],motion:[]}
       for(let e of q('h1,h2,h3,#primary a,.word,.signoff')){
        let s=getComputedStyle(e),r=new Range()
        r.selectNodeContents(e)
        if(!e.offsetWidth)continue
        let box=e.getBoundingClientRect(),lines=Math.round(r.getBoundingClientRect().height/parseFloat(s.lineHeight))
        if(e.matches('#primary a'))data.labels.push([e.innerText,lines,Math.round(box.width),Math.round(r.getBoundingClientRect().width)])
        if(e.scrollWidth>e.clientWidth+1 || (e.matches('.palette h2,.module.type h2,.card h3')&&lines>1))data.wrap.push([e.textContent,lines,e.clientWidth,e.scrollWidth])
       }
       for(let e of q('.frames img,.profile-intro img')){let r=e.getBoundingClientRect();data.img.push([r.y,r.width,r.height,e.currentSrc,e.naturalWidth])}
       return data}''')
     if result['overflow']>0 or result['wrap'] or any(x[1]!=1 or x[2]<x[3] for x in result['labels']):print(width,scheme,path,result['overflow'],result['wrap'],[x for x in result['labels'] if x[1]!=1 or x[2]<x[3]],flush=True)
     if path in ('','frontend-magazin/','work/'):
      el=p.locator({'':'.signoff','work/':'.card h3','frontend-magazin/':'h1'}[path]).first
      el.scroll_into_view_if_needed()
      for action in ('rest','hover','leave'):
       if action=='hover':el.hover()
       if action=='leave':p.mouse.move(1,1)
       p.wait_for_timeout(175)
       result['motion'].append(el.evaluate('e=>[getComputedStyle(e).fontVariationSettings,e.offsetWidth,e.scrollWidth,e.offsetHeight]'))
     if path in ('rift/','opaque/'):
      t=p.locator('[name=tracking]')
      t.press('Home')
      result['tracking']=t.input_value()
      t.evaluate("e=>{e.value=-1;e.dispatchEvent(new Event('input',{bubbles:true}))}")
      result['applied']=p.locator('.tester textarea').evaluate('e=>e.style.letterSpacing')
     data.append([width,scheme,path,result,errors[:]])
     errors.clear()
    p.close()
  (out/(engine+'.json')).write_text(json.dumps(data,ensure_ascii=False))
  b.close()
