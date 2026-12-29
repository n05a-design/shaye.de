from pathlib import Path
import json
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
db=json.load(open('.local/catalog.json'))
fonts=json.load(open(root/'fonts.json'))
with sync_playwright() as pw:
 b=pw.chromium.launch()
 p=b.new_page(viewport=dict(width=1700,height=900))
 for v in db['variants']:
  id=v['id']
  f=fonts[id+'.woff2']
  assert f['axes']==v['axes'] and f['sha256']==v['outputSha256']
  f.update(rights=v['rights'],release=v['release'],family=v['parent'])
  p.goto('http://127.0.0.1:4330/'+v['parent']+'/')
  p.evaluate('''([id,axes,title])=>{
   const samples=document.createElement('div')
   samples.style='position:absolute;inset:0 auto auto 0;background:#fff;color:#111;z-index:100;width:1700px;padding:24px'
   document.body.replaceChildren(samples)
   for(let axis of axes.wdth?[0,50,100]:[0]){
    for(let tracking of [-.08,0,({opaque:.02,frontend:.01,"ulmer-fraktur":.02,rift:0})[title],.2]){
     let el=document.createElement('div')
     el.style='font:48px/1.35 '+id+';letter-spacing:'+tracking+'em;white-space:normal;overflow-wrap:normal'
     el.style.fontVariationSettings=Object.entries(axes).map(([k,a])=>'"'+k+'" '+(k=='wdth'?axis:a[1])).join(',')||'normal'
     el.textContent=title+' ABCDEF abcdef ÄÖÜäöüß 25 fi fl Kontakt Farbwelt Typografie'
     samples.append(el)
    }
   }
   if(axes.wdth){
    for(let width of [0,50,100]){
     let el=document.createElement('div')
     el.style='font:50px/1.3 '+id+';letter-spacing:0;font-variation-settings:"wdth" '+width+',"wght" 650'
     el.textContent='Frontend Magazin · Ausgewählte Arbeiten · N05A Type Foundry'
     samples.append(el)
    }
   }
  }''',[id,v['axes'],v['parent']])
  p.evaluate('document.fonts.ready')
  p.screenshot(path=root/(id+'.jpg'),full_page=True)
  f['widths']=p.evaluate('''()=>Array.from(document.querySelectorAll('body>div>div'),el=>{let range=new Range();range.selectNodeContents(el);return [el.style.fontVariationSettings,el.style.letterSpacing,range.getBoundingClientRect().width]})''')
 b.close()
(root/'FONT_QUALIFICATION.json').write_text(json.dumps(fonts,indent=2))
