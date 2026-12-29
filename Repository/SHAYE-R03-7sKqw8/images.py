from pathlib import Path
import json,os,shutil,html
from PIL import Image,ImageOps,ImageDraw
w=Path(os.environ['R'])
d=w/'Review'
p=d/'Bilder'
p.mkdir(exist_ok=True)
def join(sources,labels,path,size):
 width,height=size
 img=Image.new('RGB',(width*len(sources),height+32),'#151518')
 draw=ImageDraw.Draw(img)
 for i,(src,label) in enumerate(zip(sources,labels)):
  sample=ImageOps.contain(Image.open(src).convert('RGB'),size)
  img.paste(sample,(i*width+(width-sample.width)//2,32+(height-sample.height)//2))
  draw.text((i*width+10,8),label,fill='white')
 img.save(path,optimize=True)
rows=[]
for width in (390,1440):
 for theme in ('light','dark'):
  for step in ('missing-first','slow-first','slow-ready'):
   name=f'{width}-{theme}-{step}.png'
   join([w/'before'/name,w/'adjusted'/name],['R02','R03'],p/name,(width if width==390 else 760,730 if width==390 else 475))
   rows.append((name,step))
for n,key in enumerate(['se-rift-variable-0-0','se-rift-variable-3-0','rift-3-0.2','se-rift-variable-5-0','se-rift-variable-6-0','rift-animation-2-0']):
 name=key+'.png'
 img=ImageOps.contain(Image.open(w/'shape'/name).convert('RGB'),(840,600))
 img.save(p/name,optimize=True)
 rows.append((name,key))
for i in [1,2,5,7,8,13,14,15,17,18,20,21,24,26,32]:
 name=f'{i:02}-1440-dark.jpg'
 join([Path('/Users/shaye/SHAYE-R02-ckTckD/qa/after')/name,w/'qa/shots'/name],['R02','R03'],p/name,(640,410))
 rows.append((name,'E '+str(i)))
for path in sorted((w/'interaction').glob('chromium-390-dark-*.jpg')):
 img=ImageOps.contain(Image.open(path).convert('RGB'),(450,840))
 img.save(p/path.name,quality=88)
 rows.append((path.name,'Vergleich'))
for path in sorted((w/'release-images').glob('*.png')):
 shutil.copyfile(path,p/('Export'+path.name))
 rows.append(('Export'+path.name,'Synthetische E-Ausgabe'))
film=sorted((w/'film4').glob('*.jpg'))
join([film[i] for i in [0,14,23,41,52,70,89,105]],[str(i) for i in [0,14,23,41,52,70,89,105]],p/'Film.jpg',(320,200))
rows.append(('Film.jpg','Ladephase'))
for prefix,dest in [('',d),('Review/',w)]:
 data=''.join(f'<h2>{html.escape(label)} · {html.escape(name)}</h2><a href="{prefix}Bilder/{name}"><img alt="{html.escape(name)}" loading="lazy" src="{prefix}Bilder/{name}"></a>' for name,label in rows)
 (dest/'Vergleich.html').write_text('<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SHAYE E · R03</title><style>body{background:#121214;color:#eee;font:1rem/1.5 system-ui;margin:4vw}img{max-width:100%;display:block}h2{font-size:1rem;margin-top:3rem}</style><h1>SHAYE · E · R03</h1>'+data+'</html>')
print(len(rows),'images')
