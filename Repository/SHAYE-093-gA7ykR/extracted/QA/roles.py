from pathlib import Path
import os,json,hashlib
from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright
w=Path(os.environ['R'])
root=w/'static2'
db=json.load(open('.local/catalog.json'))
fonts={}
for f in db['variants']:
 file=root/'media'/(f['id']+'.woff2')
 assert hashlib.sha256(file.read_bytes()).hexdigest()==f['outputSha256']
 font=TTFont(file)
 axes={a.axisTag:[a.minValue,a.defaultValue,a.maxValue] for a in font['fvar'].axes} if 'fvar' in font else {}
 assert axes==f['axes']
 fonts[f['id']]=axes
roles=[]
manifest=json.load(open(w/'private2-manifest.json'))
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width,theme in [(390,'dark'),(1440,'light')]:
  p=b.new_page(viewport=dict(width=width,height=890),color_scheme=theme,reduced_motion='reduce')
  for path in manifest['snapshot']['routes']:
   p.goto('http://127.0.0.1:4353'+path)
   p.evaluate('document.fonts.ready')
   p.locator('#menu').click()
   result=p.evaluate('''()=>[...document.querySelectorAll('h1,h2,h3,.signoff,.word,#primary a,.reading p,.profile-intro p,.statement p')].filter(e=>e.offsetWidth).map(e=>{
     let s=getComputedStyle(e),r=document.createRange();r.selectNodeContents(e);
     return {tag:e.tagName,text:e.innerText.slice(0,70),font:s.fontFamily.split(',')[0].replaceAll('"',''),variation:s.fontVariationSettings,
      axes:Object.fromEntries([...s.fontVariationSettings.matchAll(/"([^"]+)" ([0-9.]+)/g)].map(x=>[x[1],Number(x[2])])),
      spacing:s.letterSpacing,size:s.fontSize,overflow:e.scrollWidth-e.clientWidth,lines:r.getClientRects().length}
   })''')
   for row in result:
    family=row['font']
    if family in fonts:
     for name,v in row['axes'].items():
      if name not in fonts[family]:
       raise ValueError((path,row,name))
       continue
      assert fonts[family][name][0]<=v<=fonts[family][name][2],(path,row)
    if row['tag']=='H1':assert row['overflow']<=1,(path,row)
    roles.append(dict(route=path,theme=theme,width=width,**row))
  p.close()
 b.close()
(w/'roles.json').write_text(json.dumps(roles,ensure_ascii=False))
print('ignored',[(r['route'],r['tag'],r['text'],r['ignored']) for r in roles if 'ignored' in r][:20])
print('PASS',len(fonts),'files',len(roles),'role checks')
print('Rift',sorted(set(r['variation'] for r in roles if r['font']==json.load(open('content/site.json'))['defaultDisplayFont']['id'])))
