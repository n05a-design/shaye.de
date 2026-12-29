import os,json,hashlib,subprocess
from pathlib import Path
b=Path(os.environ['B'])
t=json.load(open(b/'public.json'))
blobs={i['path'][11:]:i['sha'] for i in t['tree'] if i['type']=='blob' and i['path'].startswith('foundation/')}
def oid(v):return hashlib.sha256(b'blob '+str(len(v)).encode()+b'\0'+v).hexdigest()
print('remote',len(blobs))
for k,h in blobs.items():
 p=Path(k)
 if not p.exists():print('missing',k)
 elif oid(p.read_bytes())!=h:print('eol' if oid(p.read_bytes().replace(b'\r\n',b'\n'))==h else 'diff',k)
print('local only',set(subprocess.check_output(['git','ls-files','--others','--exclude-standard','--cached'],env=dict(os.environ,GIT_INDEX_FILE=str(b/'tmpindex'))).decode().splitlines())-blobs.keys())
