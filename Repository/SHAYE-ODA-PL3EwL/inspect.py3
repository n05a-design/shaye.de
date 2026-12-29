import os,csv,zipfile,json,hashlib
from pathlib import Path
from PIL import Image,ImageOps
from bs4 import BeautifulSoup
from fontTools.ttLib import TTFont
root=Path(os.environ['ODA'])
z=zipfile.ZipFile(next(root.glob('2026*zip')))
assert not z.testzip()
src=next(p for p in root.glob('2026*') if p.is_dir())
for n in z.namelist():
 if not n.startswith('__') and n.endswith(('html','png')):
  assert (src/n.split('/',1)[1]).read_bytes()==z.read(n)
doc=BeautifulSoup((src/'AuditWebseiteShaye.html').read_bytes(),'html.parser')
li=[i.get_text(strip=True) for i in doc.select('li')]
print(len(li),li[:21]==li[21:],len(doc.select('img')))
rows=list(csv.DictReader(next(root.glob('SH*/02*')).open(encoding='utf-8-sig'),delimiter=';'))
assert len(set(i['id'] for i in rows))==21
print([i['id'] for i in rows if i['originaltext'].replace(' ','') not in ''.join(li).replace(' ','')])
for files,name,n,size in [(sorted(root.glob('page*tiff')),'pdf',3,(300,410)),([src/f'images/image{i}.png' for i in range(1,18)]+sorted(src.glob('images/*/*.png')),'refs',4,(315,172))]:
 out=Image.new('RGB',(size[0]*n,size[1]*((len(files)+n-1)//n)))
 for i,p in enumerate(files):
  im=Image.open(p)
  if i<17:print(p.name,im.size)
  out.paste(ImageOps.contain(im,size),(i%n*size[0],i//n*size[1]))
 out.save(root/(name+'.jpg'),quality=92)
fonts={}
for p in Path('dist/media').glob('*.woff*'):
 f=TTFont(p)
 axes={a.axisTag:[a.minValue,a.defaultValue,a.maxValue] for a in f['fvar'].axes} if 'fvar' in f else {}
 fonts[p.name]=dict(name=f['name'].getDebugName(4),axes=axes,stat=[a.AxisTag for a in f['STAT'].table.DesignAxisRecord.Axis] if 'STAT' in f and f['STAT'].table.DesignAxisRecord else [],sha256=hashlib.sha256(p.read_bytes()).hexdigest())
print(fonts)
(root/'fonts.json').write_text(json.dumps(fonts,indent=2))
db=json.load(open('.local/catalog.json'))
print(db.keys(),db['variants'][0])
for x in db['pages']:
 if x['id'] in ['about','opaque','digitale-skulptur','shaye-design']:print(x['id'],x['images'][:8],db['media'][x['images'][0]])
