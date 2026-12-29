import os,sys,json
from pathlib import Path
sys.path.insert(0,'scripts')
import synthetic10 as s
files=s.inputs()
uses=s.claims(files)
for run in ('x','y'):
 site=s.render(files,Path('.local')/('r03B-verify-'+run))
 result=s.graph(site)
 if run=='x': first=result
 else: assert first==result
print(len(files),len(uses),len(first['outputs']),sum(map(len,first['edges'].values())))
assert len(uses)==366 and len(first['outputs'])==27
assert all(v['route'] in s.ROUTES for v in uses.values())
assert len([v for v in uses.values() if v['role'].startswith('hero.asset.')])==2
assert not any('lab/' in k for k in first['edges'])
hashes={k:s.digest(v) for k,v in files.items()}
inventory=s.sha(uses)
authority=dict(expires='2030-01-01',holder='fixture',inputs=s.sha(hashes),inventory=inventory,profile='SYNTHETIC_ONLY',revoked=False,approvedUses=sorted(uses))
pin=dict(inputs=hashes,inventory=inventory,authority=authority,**first)
Path(os.environ['R'],'candidate.json').write_text(json.dumps(pin,sort_keys=True,indent=2)+'\n')
