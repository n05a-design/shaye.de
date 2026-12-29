from pathlib import Path
import os,json,hashlib
from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageDraw,ImageFont,features
from io import BytesIO
w=Path(os.environ['R'])
out=w/'shape'
out.mkdir(exist_ok=True)
fonts=[f for f in json.load(open('.local/catalog.json'))['variants'] if f['parent']=='rift']
assert features.check('raqm')
records=[]
with sync_playwright() as pw:
 for engine in ('chromium','firefox','webkit'):
  b=getattr(pw,engine).launch()
  p=b.new_page(viewport=dict(width=1480,height=1000),color_scheme='light')
  p.goto('http://127.0.0.1:4330/rift/')
  p.evaluate("Promise.all(Array.from(document.fonts,f=>f.load()))")
  for f in fonts:
   file=Path('dist/media')/(f['id']+'.woff2')
   assert hashlib.sha256(file.read_bytes()).hexdigest()==f['outputSha256']
   t=TTFont(file)
   axes={a.axisTag:[a.minValue,a.defaultValue,a.maxValue] for a in t['fvar'].axes}
   assert axes==f['axes']
   liga=set()
   for feat in t['GSUB'].table.FeatureList.FeatureRecord:
    if feat.FeatureTag!='liga':continue
    for i in feat.Feature.LookupListIndex:
     for sub in t['GSUB'].table.LookupList.Lookup[i].SubTable:
      for first,combinations in getattr(sub,'ligatures',{}).items():
       for lig in combinations:liga.add((first,*lig.Component,lig.LigGlyph))
   print(engine,f['name'],'liga',sorted(liga)[:12],flush=True)
   t.flavor=None
   buf=BytesIO()
   t.save(buf)
   face=ImageFont.truetype(BytesIO(buf.getvalue()),100,layout_engine=ImageFont.Layout.RAQM)
   settings=[{},dict(wght=900,wdth=100),dict(wght=900,wdth=0),{k:v[2] for k,v in axes.items()}]
   if 'rift' in axes:
    settings.extend([dict(wght=500,wdth=20),dict(wght=800,wdth=34,rift=84),dict(wght=800,wdth=62,rift=84),dict(wght=815,wdth=18,rift=100),dict(wght=340,wdth=70,rift=100),dict(wght=780,wdth=56,rift=85)])
   for idx,setting in enumerate(settings):
    face.set_variation_by_axes([setting.get(k,v[1]) for k,v in axes.items()])
    strings=['Frontend Magazin','SHAYE · N05A','Kontakt · 0123456789','ÄÖÜ äöü ß AV WA','fi fl ffi ffl','Ausgewählte Arbeiten','Farbwelt Typografie']
    css=','.join('"'+k+'" '+str(v) for k,v in setting.items()) or 'normal'
    for spacing in (0,.2):
     result=p.evaluate("""([id,css,ls,strings])=>{
      let box=document.getElementById('sample')??document.body.appendChild(document.createElement('div'));
      box.id='sample';box.style.cssText='position:fixed;inset:0;z-index:500;overflow:auto;background:white;color:black;padding:15px';
      box.replaceChildren();
      return strings.map(text=>{
       let e=document.createElement('div');box.append(e);
       e.style.cssText='font-size:76px;line-height:1.28;white-space:pre;width:max-content;letter-spacing:'+ls+'em;font-family:'+id+';font-variation-settings:'+css;
       e.textContent=text;let w=e.getBoundingClientRect().width;
       e.style.fontVariantLigatures='none';let no=e.getBoundingClientRect().width;e.style.fontVariantLigatures='normal';
       return [text,w,no,document.fonts.check('76px '+id)]
      })}""",[f['id'],css,spacing,strings])
     assert all(x[-1] for x in result)
     hits=[]
     for text in strings:
      for a,c in zip(text,text[1:]):
       if ' ' in (a,c):continue
       if ord(a) not in f['codes'] or ord(c) not in f['codes']:continue
       pair=a+c
       if face.getlength(pair)!=face.getlength(pair,features=['-liga']):kind='liga'
       else:kind='pair'
       def raster(char):
        im=Image.new('L',(400,250))
        ImageDraw.Draw(im).text((100,160),char,font=face,anchor='ls',fill=255)
        return im.point(lambda v:255 if v>100 else 0)
       shift=round(face.getlength(pair,features=['-liga'])-face.getlength(c)+spacing*100)
       if ImageChops.multiply(raster(a),ImageChops.offset(raster(c),shift,0)).getbbox():hits.append([pair,kind])
     records.append(dict(engine=engine,face=f['name'],axes=setting,spacing=spacing,metrics=result,hits=hits))
     if engine=='chromium':
      p.screenshot(path=out/f"{f['name']}-{idx}-{spacing}.png")
  b.close()
(out/'results.json').write_text(json.dumps(records,ensure_ascii=False))
