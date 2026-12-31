import os,tempfile,subprocess,tarfile,io,json,zipfile,sys,hashlib
from pathlib import Path
out=Path(os.environ['R'])
arc=next(Path(os.environ['REPO']).glob('*Performance*zip'))
checksum=hashlib.sha256(arc.read_bytes()).hexdigest()
assert checksum==Path(str(arc)+'.sha256').read_text().split()[0]
with zipfile.ZipFile(arc) as z:
 raw=z.read('reference/SHAYE-Perf-RC1-manifest.json')
 (out/'baseline.json').write_bytes(raw)
 base=json.loads(raw)
 prior={key:json.loads(z.read('evidence/'+key+'.json'))['hostingDesktopCold']['/suche/'] for key in ('baseline','optimized')}
with tempfile.TemporaryDirectory(dir='.local') as tmp:
 old=Path(tmp).resolve()
 (old/"node_modules").symlink_to(Path("node_modules").resolve(),target_is_directory=True)
 with tarfile.open(fileobj=io.BytesIO(subprocess.check_output(['git','archive','9094177']))) as tar:
  tar.extractall(old,filter='data')
 sys.path.insert(0,str(old/'scripts'))
 from snapshot import plan
 import synthetic10 as s
 from perf_qualify import brotli
 db=json.loads(Path('.local/catalog.json').read_bytes())
 content={p.stem:json.loads(p.read_bytes()) for p in Path('content').glob('*.json')}
 assets={'/'+k:v for k,v in s.read_tree(Path('.local/public')).items()}
 files,m=plan(db,content,base['snapshot']['routes'],assets,private_static=True)
 print(s.sha(m),base['source']['snapshot'])
 assert m==base['snapshot']
 target=s.render({k:v for k,v in files.items() if not k.startswith('public/')},old/'historical',private_static=True)
 outputs=s.read_tree(target)
 assert {k:s.digest(v) for k,v in outputs.items()}=={k:v for k,v in base['outputs'].items() if not k.startswith('media/')}
 body=outputs['suche/index.html']
 delta=len(brotli.compress(body,quality=5))
 results=json.loads((out/'search-previous.json').read_bytes())['runs']
 sample=min((r['early']['resources'] for r in results if r['version']=='current'),key=len)
 import urllib.parse
 parts={}
 for entry in sample:
  name=urllib.parse.urlsplit(entry['name']).path[1:]
  if name=='suche/':name+='index.html'
  if name.startswith('media/'):
   assert s.digest(assets['/'+name])==base['outputs'][name]
   parts[name]=len(assets['/'+name])
  else: parts[name]=len(brotli.compress(outputs[name],quality=5))
 (out/'history.json').write_text(json.dumps(dict(archiveHash=checksum,snapshot=s.sha(m),nonmedia=len(outputs),historical=prior,
   reconstructedCandidate=parts,total=sum(parts.values()),historicalResourceSelectionIsInference=True),indent=2))
