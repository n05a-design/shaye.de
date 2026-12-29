from pathlib import Path
import json,os,hashlib,sys,shutil,tempfile
from collections import Counter
w=Path(os.environ['R'])
sys.path.insert(0,'scripts')
from synthetic10 import graph,read_tree,need,digest
from private_static import read_snapshot
from snapshot import plan
root=w/'static2'
m=json.load(open(w/'private2-manifest.json'))
actual={k:digest(v) for k,v in read_tree(root).items()}
need(actual==m['outputs'],'static bytes')
for f in ('private3','rebuild2','synthetic-release2','rebuild-synthetic2'):
 site=Path((w/(f+'.log')).read_text().splitlines()[-1])
 manifest=json.load(open(site.parent/'manifest.json'))
 if f in ('private3','rebuild2'):need(manifest==m,'rebuild manifest')
 else:
  if f=='synthetic-release2':synthetic=manifest
  else:need(synthetic==manifest,'synthetic rebuild manifest')
 need({k:digest(v) for k,v in read_tree(site).items()}==manifest['outputs'],'rebuilt artifacts')
 print(f,len(manifest['outputs']),manifest['profile'])
files,binding,evidence=read_snapshot()
need(binding==m['snapshot'] and evidence==m['source'],'private source')
routes=set(binding['routes'])
with tempfile.TemporaryDirectory(dir=w) as temp:
 base=Path(temp)
 copy=base/'dist'
 shutil.copytree(root,copy)
 shutil.copyfile(Path((w/'private3.log').read_text().splitlines()[-1]).parent/'chunks.json',base/'chunks.json')
 def verify():
  report=graph(copy,routes,private_static=True)
  need(report['outputs']==m['outputs'],'manifest drift')
 def reject(name,fn):
  try:fn()
  except ValueError as err:print('REJECT',name,str(err)[:110])
  else:raise ValueError(name)
 verify()
 page=copy/'index.html'
 text=page.read_text()
 for name,markup in [('local','<a href="#missing">X</a>'),('duplicate','<i id="menu"></i>'),('cross','<a href="/work/#not-here">X</a>'),('encoded','<a href="#%61bsent">X</a>'),('external','<img src="https://example.invalid/a.png">'),('lab','<a href="/lab/">Lab</a>'),('unapproved','<img src="/media/extra.webp">')]:
  page.write_text(text.replace('</main>',markup+'</main>'))
  reject(name,verify)
 page.write_text(text)
 for name,markup in [('wrong design',text.replace('data-design="E"','data-design="D"')),('scope',text.replace('data-scope="private-static"','')),('missing noindex',text.replace('noindex,nofollow','index,follow'))]:
  page.write_text(markup)
  reject(name,verify)
 page.write_text(text)
 verify()
 (copy/'extra.txt').write_text('extra')
 reject('unexpected file',verify)
 (copy/'extra.txt').unlink()
 (copy/'media/extra.webp').write_bytes(b'test')
 reject('unexpected media',verify)
 (copy/'media/extra.webp').unlink()
 (copy/'work/index.html').unlink()
 reject('missing route',verify)
db=json.load(open('.local/catalog.json'))
content={f.stem:json.load(open(f)) for f in Path('content').glob('*.json')}
assets={'/'+k:v for k,v in read_tree(Path('.local/public')).items()}
reject('private subset',lambda:plan(db,content,routes-{'/work/'},assets,private_static=True))
reject('private protected route',lambda:plan(db,content,routes|{'/system/'},assets,private_static=True))
reject('downloads',lambda:plan(db,content,routes,assets,[{}],private_static=True))
key=next(iter(assets))
reject('asset hash',lambda:plan(db,content,routes,dict(assets,**{key:b'wrong'}),private_static=True))
db['pages'][0]['rights']='restricted'
reject('restricted page',lambda:plan(db,content,routes,assets,private_static=True))
print('PASS',len(actual),'files,',len(routes),'routes,',len(binding['uses']),'snapshot fields')
