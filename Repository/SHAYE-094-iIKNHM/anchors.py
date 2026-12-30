from pathlib import Path
import os,json,sys
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
sys.path.insert(0,"variants")
from build import asset_id
from references import verify_targets
w=Path(os.environ['R'])
m=json.loads((w/'PRIVATE-Manifest.json').read_bytes())
pages={r:BeautifulSoup((w/'site-private'/(r[1:]+'index.html')).read_bytes(),'html.parser') for r in m['snapshot']['routes']}
refs={}
for route,page in pages.items():
 if page.body['data-page']!='case':continue
 source=BeautifulSoup((Path(os.environ['P'])/'preview2/R'/(route[1:]+'index.html')).read_bytes(),'html.parser')
 for fig in source.select('#strecke figure[data-asset]'):
  dest=page.find(id=fig['id'])
  assert asset_id(dest.img or dest.find_next('img'))==fig['data-asset']
  refs[route+'#'+fig['id']]=fig['data-asset']
  pages['/work/'].main.append(page.new_tag('a',href=route+'#'+fig['id']))
assert len(refs)==109
verify_targets(pages,'https://preview.invalid')
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for js in (True,False):
  p=b.new_page(java_script_enabled=js,viewport={'width':390,'height':890},reduced_motion='reduce')
  for url in refs:
   p.goto('http://127.0.0.1:4354'+url)
   assert p.locator(':target').count()==1 and p.locator(':target').get_attribute('id')==url.split('#')[1]
  print('PASS',len(refs),'JS',js)
  p.close()
 b.close()
