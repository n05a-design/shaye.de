import os
from bs4 import BeautifulSoup
from pathlib import Path
w=Path(os.environ['SHAYE_STUDIES'])
def page(path):return BeautifulSoup(path.read_bytes(),'html.parser')
def compare(path):
 r=page(path)
 e=page(w/'E'/path.relative_to(w/'R'))
 assert r.h1.get_text(strip=True)==e.h1.get_text(strip=True)
 assert [x.get_text(strip=True) for x in r.select('.reading p')]==[x.get_text(strip=True) for x in e.select('.reading p')]
 print(path.parent.name,len(e.select('.reading p')),e.h1.get_text(strip=True))
for path in (w/'R/blog').glob('*/index.html'):compare(path)
for path in (w/'E').glob('*/index.html'):
 e=page(path)
 if e.body['data-page']=='case':
  print(path.parent.name,'case',len(e.select('.project-story section')),len(e.select('#strecke figure')),len(e.select('video')))
for path in (w/'E/blog').glob('index.html'):
 d=page(path)
 assert len(d.select('.grid h3'))==7
 for h in d.select('.grid h3'):
  a=h.find_parent('a')
  print(h.get_text(strip=True),a['href'])
