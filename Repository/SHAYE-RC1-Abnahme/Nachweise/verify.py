from pathlib import Path
import hashlib,json
from urllib.request import urlopen
from urllib.error import HTTPError
F=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def get(port,route):
 with urlopen(f'http://127.0.0.1:{port}'+route,timeout=8) as r:
  assert r.status==200
  return r.read()
m=json.loads((F/'private-manifest.json').read_bytes())
site=F/'site-private'
actual={p.relative_to(site).as_posix():sha(p.read_bytes()) for p in site.rglob('*') if p.is_file()}
assert actual==m['outputs']
for path,h in actual.items():
 if path!='404.html':
  assert sha(get(4364,'/'+path.removesuffix('index.html')))==h,path
for path in ('/system/','/proof/reference.json','/fehlende-seite/'):
 try:get(4364,path)
 except HTTPError as e:
  assert e.code==404 and sha(e.read())==actual['404.html']
 else:raise ValueError(path)
for p in ['system/index.html','rift/index.html','index.html']:
 assert get(4365,'/'+p.removesuffix('index.html'))==(F/'preview/E'/p).read_bytes()
ref=json.loads(get(4365,'/proof/reference.json'))
assert len(ref['belege'])==23
for row in ref['belege'].values():
 assert len(row)>=2
 for file in row.values():assert get(4365,'/proof/'+file)==(F/'proof'/file).read_bytes()
print('PASS',len(actual),'manifest entries, HTTP bytes, three HTTP 404 responses, E preview and 23 reference pairs',ref['commit'])
