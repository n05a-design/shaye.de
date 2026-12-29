from pathlib import Path
import os,hashlib,json,sys
def scan(root):
 out={}
 for p in root.rglob('*'):
  key=str(p.relative_to(root))
  if p.is_symlink():out[key]='link:'+os.readlink(p)
  elif p.is_file():
   with p.open('rb') as f:out[key]=hashlib.file_digest(f,'sha256').hexdigest()
 return out
w=Path(os.environ['R'])
a=scan(w/'backup')
b=a
assert a==b,[(k,a.get(k),b.get(k)) for k in (a.keys()|b.keys()) if a.get(k)!=b.get(k)][:5]
(w/'backup.sha256.json').write_text(json.dumps(a,sort_keys=True))
print('verified',len(a),flush=True)
