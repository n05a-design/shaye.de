from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image,ImageFont,ImageChops,ImageDraw
from io import BytesIO
import os,json,hashlib
from itertools import product
root=Path(os.environ['R'])
db=json.load(open('.local/catalog.json'))
floors={'rift':0,'frontend':.01,'opaque':.02,'ulmer-fraktur':.02}
proof=[]
for f in db['variants']:
 file=Path('dist/media')/(f['id']+'.woff2')
 assert hashlib.sha256(file.read_bytes()).hexdigest()==f['outputSha256']
 font=TTFont(file)
 axes={a.axisTag:[a.minValue,a.defaultValue,a.maxValue] for a in font['fvar'].axes} if 'fvar' in font else {}
 assert axes==f['axes']
 family=f['parent']
 text='Kontakt Farbwelt Typografie Frontend Magazin Ausgewählte Arbeiten N05A Type Foundry ÄÖÜäöüß AV WA fi fl 25'
 chars=set(text)-{' '}
 font.flavor=None
 buf=BytesIO()
 font.save(buf)
 face=ImageFont.truetype(BytesIO(buf.getvalue()),100)
 values=[{}]+[{tag:v} for tag,vals in axes.items() for v in (vals[0],vals[2])]
 if axes:values.extend([{tag:vals[choice] for tag,vals in axes.items()} for choice in [0,2]])
 if 'wdth' in axes:values.extend([{'wdth':wd,'wght':weight} for wd,weight in product([0,100],[100,900])])
 for settings in values:
  if axes:face.set_variation_by_axes([settings.get(tag,vals[1]) for tag,vals in axes.items()])
  masks={}
  for char in chars:
   if ord(char) not in f['codes']:continue
   img=Image.new('L',(400,300))
   ImageDraw.Draw(img).text((100,180),char,font=face,anchor='ls',fill=255)
   masks[char]=img.point(lambda n:255 if n>100 else 0)
  for track in [floors[family],0.2]:
   hits=[]
   for a,b in zip(text,text[1:]):
    if a not in masks or b not in masks:continue
    shift=round(face.getlength(a+b)-face.getlength(b)+track*100)
    box=ImageChops.multiply(masks[a],ImageChops.offset(masks[b],shift,0)).getbbox()
    if box:hits.append(a+b)
   proof.append(dict(font=f['id'],family=family,axes=settings,tracking=track,pairs=sorted(set(hits)),missing=sorted(chars-masks.keys())))
 print(family,f['id'],len(values),sorted({pair for x in proof if x['font']==f['id'] for pair in x['pairs']}))
(root/'collisions.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
