from pathlib import Path
from playwright.sync_api import sync_playwright
import time,os,json,sys
out=Path(os.environ['R'])/sys.argv[1]
out.mkdir(exist_ok=True)
data=[]
base="http://127.0.0.1:4340/"
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width in (390,1440):
  for theme in ('light','dark'):
   for mode in ('cold','warm','slow','missing'):
    ctx=b.new_context(viewport=dict(width=width,height=900),color_scheme=theme,reduced_motion='reduce')
    p=ctx.new_page()
    p.on('pageerror',lambda e: print('error',e,flush=True))
    p.add_init_script("""window.trace={shifts:[],frames:[]};
    new PerformanceObserver(l=>{for(let e of l.getEntries())if(!e.hadRecentInput) trace.shifts.push([e.startTime,e.value])}).observe({type:'layout-shift',buffered:true});
    function tick(t){
      let e=document.querySelector('.word'),h=document.querySelector('.manifest h2');
      if(e&&h){
        let s=getComputedStyle(e),r=document.createRange();r.selectNodeContents(e);
        let box=r.getBoundingClientRect(),r2=document.createRange();r2.selectNodeContents(h);
        trace.frames.push([Math.round(t),document.fonts.check(s.fontSize+' '+s.fontFamily),box.width,box.height,r2.getBoundingClientRect().width,h.offsetHeight,document.documentElement.scrollWidth,innerWidth])
      }
      requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)""")
    if mode=='warm':
     p.goto(base)
     p.evaluate('document.fonts.ready')
    if mode=='slow':
     c=ctx.new_cdp_session(p)
     c.send('Network.enable')
     c.send('Network.emulateNetworkConditions',dict(offline=False,latency=100,downloadThroughput=500000,uploadThroughput=500000))
    if mode=='missing':p.route('**/*.woff2',lambda route:route.abort())
    prefix=f'{width}-{theme}-{mode}'
    p.goto(base,wait_until='commit')
    p.wait_for_selector('.word',state='attached')
    p.wait_for_timeout(120)
    p.screenshot(path=out/(prefix+'-first.png'))
    p.evaluate('document.fonts.ready')
    p.wait_for_timeout(300)
    p.screenshot(path=out/(prefix+'-ready.png'))
    p.locator('.manifest').evaluate('e=>e.scrollIntoView()')
    p.wait_for_timeout(150)
    p.screenshot(path=out/(prefix+'-manifest.png'))
    p.locator('#theme').evaluate('e=>e.click()')
    p.wait_for_timeout(150)
    d=p.evaluate("""()=>({trace,paint:performance.getEntriesByType('paint').map(e=>[e.name,e.startTime]),fonts:performance.getEntriesByType('resource').filter(e=>e.name.endsWith('woff2')).map(e=>[e.name.split('/').pop(),e.startTime,e.responseEnd,e.transferSize]),status:[...document.fonts].map(f=>[f.family,f.status]),theme:document.documentElement.dataset.theme})""")
    d.update(width=width,mode=mode,scheme=theme,cls=sum(x[1] for x in d['trace']['shifts']))
    print('state',d['theme'],len(d['trace']['frames']),flush=True)
    assert d['trace']['frames'] and d['theme']!=theme
    assert (mode=='missing')==any(x[1]=='error' for x in d['status'])
    data.append(d)
    f=d['trace']['frames']
    print(prefix,'CLS',round(d['cls'],5),'FCP',d['paint'],'word widths',round(f[0][2]),round(f[-1][2]),'overflow',max(x[6]-x[7] for x in f),'font',d['fonts'],flush=True)
    ctx.close()
 b.close()
(out/'timing.json').write_text(json.dumps(data))
