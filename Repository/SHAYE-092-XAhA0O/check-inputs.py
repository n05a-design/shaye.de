import os,json,sys,hashlib
from pathlib import Path
w=Path(os.environ['R'])
sys.path.insert(0,'scripts')
import synthetic10 as s
files=s.inputs()
old=json.loads(s.PIN.read_text())
print('drift', [k for k in files if old['inputs'].get(k)!=s.digest(files[k])])
print('excess',set(old['inputs'])-set(files))
print('orig',len(files))
print('pin',s.digest(s.PIN.read_bytes()))
print('media',len(list(Path('.local/public/media').glob('*'))))
print('version',json.load(open('package.json'))['version'])
print('policy',json.load(open('content/publication.json')))
