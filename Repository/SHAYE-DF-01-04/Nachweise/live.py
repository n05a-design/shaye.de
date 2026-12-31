from playwright.sync_api import sync_playwright
import json,os
from pathlib import Path
out={}
with sync_playwright() as pw:
 for engine in ("chromium","firefox","webkit"):
  b=getattr(pw,engine).launch(**({'ignore_default_args':['--hide-scrollbars']} if engine=='chromium' else {}))
  for w in [320,768,1366]:
   p=b.new_page(viewport={'width':w,'height':820})
   p.goto("http://127.0.0.1:4396/kontakt/")
   p.evaluate('document.fonts.ready')
   p.evaluate("""() => {
    window.framesDF=[];
    const b=document.querySelector('.brand'),r=document.createRange();r.selectNodeContents(b);
    const measure=()=>{
      let rect=r.getBoundingClientRect();
      framesDF.push([rect.width,rect.right,...[...document.querySelectorAll('header :is(.brand,.direct,.channel,#menu,#theme)')].flatMap(e=>{let a=e.getBoundingClientRect();return [a.x,a.y]})]);
      window.nextDF=requestAnimationFrame(measure)
    };measure()
   }""")
   p.locator('#menu').click()
   p.locator('.brand').hover()
   p.wait_for_timeout(480)
   p.locator('#theme').click()
   p.wait_for_timeout(480)
   assert p.locator('#primary').is_visible()
   p.locator('#menu').click()
   p.wait_for_timeout(80)
   frames=p.evaluate('()=>{cancelAnimationFrame(nextDF);return framesDF}')
   shift=max(abs(a-b) for frame in frames for a,b in zip(frame[2:],frames[0][2:]))
   edge=max(abs(frame[1]-frames[0][1]) for frame in frames)
   print(engine,w,len(frames),shift,edge,p.evaluate('innerWidth-document.documentElement.getBoundingClientRect().width'),flush=True)
   assert shift<.02 and edge<.2 and min(f[0] for f in frames)<frames[0][0]-20 and frames[-1][0]==frames[0][0]
   assert any(min(v[0] for v in frames)+1<f[0]<frames[0][0]-1 for f in frames)
   out[f'{engine}-{w}']=frames
   p.close()
  b.close()
Path(os.environ['Q'],'frames.json').write_text(json.dumps(out))
