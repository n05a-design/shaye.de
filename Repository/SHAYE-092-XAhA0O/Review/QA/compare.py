from pathlib import Path
from bs4 import BeautifulSoup
import os,json,hashlib
w=Path(os.environ['R'])
m=json.load(open(w/'private2-manifest.json'))
total=0
for route in m['snapshot']['routes']:
 name=route[1:]+'index.html'
 a=BeautifulSoup((w/'preview2/E'/name).read_bytes(),'html.parser')
 b=BeautifulSoup((w/'static2'/name).read_bytes(),'html.parser')
 if route=='/':
  assert b.title.text=='Home — SHAYE'
  a.select_one('.section-note').decompose()
 else:assert a.title.text==b.title.text,route
 if route=='/downloads/':
  assert not b.select('details')
  for li in a.select('main li'):li.decompose()
 if route=='/suche/':
  for x in a.select('[data-kind="Lab"],option[value="Lab"]'):x.decompose()
 if route in ('/rift/','/ulmer-fraktur/','/frontend/','/opaque/'):
  a.select_one('#probe > p:last-of-type').clear()
 assert a.select_one('.composition').text==b.select_one('.composition').text,route
 assert a.select_one('style').text==b.select_one('style').text,route
 assert a.main==b.main,route
 for x in a.select('header a[href="/lab/"],footer a[href="/system/"]'):x.decompose()
 assert a.header==b.header,route
 assert a.footer.nav==b.footer.nav,route
 total+=1
print('PASS',total,'main, header, footer nav, styles, titles')
