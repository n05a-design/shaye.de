"""Run on extracted V0.9.0; only synthetic fixtures, no real approvals."""
import argparse, json, sys, collections
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);a=p.parse_args();root=a.root.resolve()
sys.path.insert(0,str(root/'scripts'));sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from projection09 import inventory, project
from group_owner_register import group
c={p.stem:json.loads(p.read_bytes()) for p in (root/'fixture/content').glob('*.json')};d=json.loads((root/'fixture/catalog.json').read_bytes());u=inventory(d,c)
rows=[dict(useId=k,**{a:b for a,b in v.items() if a!='value'}) for k,v in u.items()]; grouped=group(rows)
results=[]
for route in ['/','/work/','/fotografie/','/suche/']:
    picked={k:dict(v,rights='cleared') for k,v in u.items() if v['route']==route}
    ds=[dict({k:v[k] for k in ('route','subjectId','role','assetId','sourceHash','contentHash')},decisionId=i,useId=i,scope='local-rc1',decision='APPROVED',decidedBy='fixture',decidedAt='2020-01-01',rightsholder='fixture',conditions='fixture',revocation='fixture',evidenceRef='fixture') for i,v in picked.items()]
    try:project(picked,ds,dict(routes=[route],uses=list(picked)))
    except ValueError as e: results.append({'route':route,'roles':sorted(v['role'] for v in picked.values()),'result':'REJECTED','reason':str(e)})
    else: results.append({'route':route,'result':'ACCEPTED'})
print(json.dumps({'scope':'SYNTHETIC_FIXTURE_ONLY','records':len(u),'groups':grouped['groupCount'],'approvals':grouped['approvals'],'index_routes':results,'lab_roles':sorted(v['role'] for v in u.values() if v['route']=='/lab/variable-font/')},indent=2))
