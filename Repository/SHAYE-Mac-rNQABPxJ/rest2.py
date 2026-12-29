import os,sys,hashlib,tarfile,concurrent.futures as cf,pathlib
b=pathlib.Path(__file__).parent
files=[]
for d,ds,fs in os.walk('.'):
 for f in fs:files.append(os.path.join(d,f)[2:])
def read(p):
 try:
  if os.statvfs('.').f_bavail*os.statvfs('.').f_frsize < 650000000: raise RuntimeError("low space")
  with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
 except Exception as e:print(p,e,flush=True)
critical={l.split(' ',1)[1] for l in (b/'critical').read_text().splitlines()}
files=[p for p in files if p.startswith('.local/') and p not in critical and not p.startswith(('.local/windows-dist/','.local/public/'))]
files=[p for p in files if not os.path.islink(p) and os.stat(p).st_mtime < (b/'history.bundle').stat().st_mtime]
files.sort(key=lambda p:(p.startswith(('node_modules/','dist/','.local/')),not p.startswith('.local/studio-private/'),p))
with cf.ThreadPoolExecutor(64) as ex,open(b/'hashes','w') as log:
 h=dict(zip(files,ex.map(read,files)))
 for p,v in h.items():print(v,p,file=log)
print(len(h),sum(not v for v in h.values()),flush=True)
for label,priv in [('private',True)]:
 with tarfile.open(b/(label+'-rest.tar.gz'),'w:gz',compresslevel=1,dereference=True) as t:
  for p,v in h.items():
   if v and p.startswith('.local/')==priv:t.add(p)
 with tarfile.open(b/(label+'-rest.tar.gz')) as t:
  for m in t:
   assert hashlib.file_digest(t.extractfile(m),'sha256').hexdigest()==h[m.name]==read(m.name)
 print(label,'verified',flush=True)
