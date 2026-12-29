import os,sys,hashlib,tarfile,concurrent.futures as cf,pathlib
b=pathlib.Path(__file__).parent
files=[]
for d,ds,fs in os.walk('.'):
 for f in fs:files.append(os.path.join(d,f)[2:])
def read(p):
 try:
  with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
 except Exception as e:print(p,e,flush=True)
files=[p for p in files if not p.startswith(("node_modules/",".astro/")) and (not p.startswith(".local/") or p.count("/")==1 or p.startswith((".local/public/",".local/register/",".local/studio", ".local/generation", ".local/delta-old/")))]
files.sort(key=lambda p:(p.startswith(('node_modules/','dist/','.local/')),not p.startswith('.local/studio-private/'),p))
with cf.ThreadPoolExecutor(32) as ex,open(b/'critical','w') as log:
 h=dict(zip(files,ex.map(read,files)))
 for p,v in h.items():print(v,p,file=log)
print(len(h),sum(not v for v in h.values()),flush=True)
for label,priv in [('private',True),('source',False)]:
 with tarfile.open(b/(label+'-critical.tar.gz'),'w:gz',compresslevel=1) as t:
  for p,v in h.items():
   if v and p.startswith('.local/')==priv:t.add(p)
 with tarfile.open(b/(label+'-critical.tar.gz')) as t:
  for m in t:
   assert hashlib.file_digest(t.extractfile(m),'sha256').hexdigest()==h[m.name]==read(m.name)
 print(label,'verified',flush=True)
