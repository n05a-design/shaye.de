import os,sys,json
from pathlib import Path
from bs4 import BeautifulSoup
sys.path.insert(0,'variants')
from check import parity, require
from verify import verify_targets
from build import OUT,asset_id
parity()
pages={}
for p in (OUT/'E').rglob('index.html'):
 route='/'+p.relative_to(OUT/'E').as_posix().removesuffix('index.html')
 pages[route]=BeautifulSoup(p.read_bytes(),'html.parser')
verify_targets(pages)
total=0
for route,d in pages.items():
 if d.body['data-page']!='case':continue
 raw=BeautifulSoup((OUT/'R'/route[1:] / 'index.html').read_bytes(),'html.parser')
 for mod,other in zip(raw.select('.project-story section'),d.select('.project-story section'),strict=True):
  require([x.get_text(strip=True) for x in mod.select('p,figcaption')]==[x.get_text(strip=True) for x in other.select('p,figcaption')],route,'text')
  require([asset_id(x) for x in mod.select('img')]==[asset_id(x) for x in other.select('img')],route,'image')
 for fig in raw.select('#strecke figure[data-asset]'):
  target=d.find(id=fig['id'])
  require(target,route,fig['id'])
  img=target.img or target.find_next('img')
  require(asset_id(img)==fig['data-asset'],route,fig['id'])
  total+=1
  pages['/work/'].main.append(d.new_tag('a',href=route+'#'+fig['id']))
verify_targets(pages)
print('PASS',len(pages),'pages',total,'case fragments + crosspage targets')
