from pathlib import Path
import os,json,shutil,html
from PIL import Image,ImageOps,ImageDraw
w=Path(os.environ['R'])
o=Path.home()/'SHAYE-ODA-PL3EwL'
p=w/'Review'
for d in ['Bilder','Entscheidungen','Export','Film']:
 (p/d).mkdir(exist_ok=True)
(w/'Originalvergleich').mkdir(exist_ok=True)
def panel(paths,labels,dest,size):
 width,height=size
 out=Image.new('RGB',(width*len(paths),height+32),'#151518')
 draw=ImageDraw.Draw(out)
 for i,(path,title) in enumerate(zip(paths,labels)):
  im=ImageOps.contain(Image.open(path).convert('RGB'),size)
  out.paste(im,(i*width+(width-im.width)//2,32+(height-im.height)//2))
  draw.text((i*width+10,8),title,fill='white')
 out.save(dest,quality=88,optimize=True)
orig=next(o.glob('2026*Shaye'))/'images'
views=json.loads((w/'qa/after/1440-dark.json').read_text())
rows=[]
local=[]
for i,site,_ in views:
 name=f'{i:02}'
 for mode in ('1440-dark','390-light'):
  fname=f'{name}-{mode}.jpg'
  files=[w/'before'/fname,w/'qa/after'/fname]
  panel(files,['ODA-01 E','R02 E'],p/'Bilder'/fname,(800,540) if mode=='1440-dark' else (300,670))
 row=f'<h2>{name} · {html.escape(site)}</h2><a href="Bilder/{name}-390-light.jpg">Mobil · hell</a> <a href="Bilder/{name}-1440-dark.jpg">Desktop · dunkel</a><img loading="lazy" src="Bilder/{name}-1440-dark.jpg" alt="{name} · ODA-01 und R02">'
 rows.append(row)
 if i<=17:
  sources=[orig/f'image{i}.png',o/('baseline-extra' if i in (8,14,24,31) else 'before')/f'{name}-1440-dark.jpg',w/'before'/f'{name}-1440-dark.jpg',w/'qa/after'/f'{name}-1440-dark.jpg']
  panel(sources,['Audit '+name,'PA2 E','ODA-01 E','R02 E'],w/'Originalvergleich'/f'{name}.jpg',(830,545))
  row=f'<h2>{name} · {html.escape(site)}</h2><a href="Originalvergleich/{name}.jpg"><img loading="lazy" src="Originalvergleich/{name}.jpg" alt="{name} · Audit, PA2, ODA-01, R02"></a>'
 else:row=row.replace('Bilder/','Review/Bilder/')
 local.append(row)
for v in sorted((w/'interaction').glob('chromium-*.jpg')):
 im=ImageOps.contain(Image.open(v),(1024,760))
 im.save(p/'Entscheidungen'/v.name,quality=88,optimize=True)
for v in (w/'release-images').glob('*.png'):
 ImageOps.contain(Image.open(v).convert('RGB'),(960,800)).save(p/'Export'/(v.stem+'.jpg'),quality=90,optimize=True)
for path in [w/'film-preview.jpg',w/'film3/events.json',*list((w/'film3').glob('*.webm'))]:
 shutil.copyfile(path,p/'Film'/path.name)
def page(dest,body,prefix):
 links=''.join(f'<a href="{prefix}{q.relative_to(p)}">{q.stem}</a> ' for q in sorted((p/'Entscheidungen').glob('*.jpg')))
 films=next((p/'Film').glob('*.webm')).name
 dest.write_text(f"""<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SHAYE · E · R02</title><style>body{{margin:4vw auto;max-width:92vw;background:#131316;color:white;font:1rem/1.6 system-ui}}a{{color:#ffdc44;display:inline-block;margin-right:1em}}img,video{{display:block;max-width:100%;margin:1rem auto}}h2{{margin:2em 0 .4em}}</style><h1>SHAYE · E · R02</h1><a href="#wahl">Satz und Header</a><a href="#film">Ladeverhalten</a>"""+''.join(body)+f'<h2 id="wahl">Satz und Header</h2>{links}<h2 id="film">Ladeverhalten</h2><video controls preload="none" src="{prefix}Film/{films}"></video></html>')
page(p/'Vergleich.html',rows,'')
page(w/'Vergleich.html',local,'Review/')
print(len(rows),len(list((p/'Entscheidungen').glob('*.jpg'))),len(list((w/'Originalvergleich').glob('*.jpg'))))
