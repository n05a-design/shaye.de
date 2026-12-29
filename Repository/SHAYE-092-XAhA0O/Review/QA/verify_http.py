import sys
sys.path.insert(0,'variants')
from verify import read,verify_targets,sites,cases,require,sha256,Path,BeautifulSoup
from build import verify_generation,OUT
manifest=verify_generation(OUT)
for key,port in sites.items():
 pages={}
 resources=manifest["source"]["dist"]
 for path in cases[:-1]:
  html=read(port,path)
  rule=resources if key=='R' else manifest["outputs"][key]
  require(sha256(html).hexdigest()==rule[path[1:]+'index.html'],path)
  pages[path]=BeautifulSoup(html,'html.parser')
 verify_targets(pages)
 for path,h in resources.items():
  if path.endswith('.html'):continue
  data=read(port,'/'+path)
  require(sha256(data).hexdigest()==h,path)
  if path.endswith('.webm'):require(read(port,'/'+path,206,headers={'Range':'bytes=0-31'})==data[:32],path)
 for path in ['/.local/catalog.json','/.git/config','/studio/','/variants/','/content/publication.json']:
  read(port,path,404)
 print(key,len(pages),len(resources)-len(pages),'asset hashes and 7 range checks',flush=True)
