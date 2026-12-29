from playwright.sync_api import sync_playwright
import json,os,hashlib
from pathlib import Path
from fontTools.ttLib import TTFont
w=Path(os.environ['R'])
fonts=[f for f in json.load(open('.local/catalog.json'))['variants'] if f['parent']=='rift']
with sync_playwright() as pw:
 for engine in ('chromium','firefox','webkit'):
  b=getattr(pw,engine).launch()
  p=b.new_page(viewport=dict(width=1440,height=900))
  p.goto('http://127.0.0.1:4330/rift/')
  p.evaluate("Promise.all(Array.from(document.fonts,f=>f.load()))")
  for f in fonts:
   t=TTFont('dist/media/'+f['id']+'.woff2')
   assert hashlib.sha256(Path('dist/media/'+f['id']+'.woff2').read_bytes()).hexdigest()==f['outputSha256']
   axes={a.axisTag:[a.minValue,a.defaultValue,a.maxValue] for a in t['fvar'].axes}
   assert axes==f['axes']
   print(engine,f['name'],p.evaluate("""id=>{
    let e=document.createElement('span');document.body.append(e);e.style.cssText='position:absolute;white-space:nowrap;font-size:100px;font-variation-settings:"wght" 815,"rift" 100,"wdth" 18';e.textContent='SHAYE';
    return [id,'sans-serif','Arial','Arial Bold','Helvetica Neue'].map(n=>{e.style.fontFamily=n;return [n,e.getBoundingClientRect().width]})
   }""",f['id']))
   if engine=='chromium':
    print('GSUB',[(x.FeatureTag,len(x.Feature.LookupListIndex)) for x in t['GSUB'].table.FeatureList.FeatureRecord])
  b.close()
