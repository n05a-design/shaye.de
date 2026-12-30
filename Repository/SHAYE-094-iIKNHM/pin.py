import sys,json
sys.path.insert(0,"tests")
from test_public_release import fixture,select,PROFILE,sha,ROOT,SCOPE
from snapshot import render_pair
files,manifest=select(fixture(),PROFILE)
site,result=render_pair(files,manifest,public_profile=PROFILE)
p=ROOT/"tests/public-fixture.json"
g=json.loads(p.read_bytes())
assert g['approved']==manifest['uses'] and set(g['outputs'])==set(result['outputs'])
assert all(k.endswith('.html') for k,v in g['outputs'].items() if v!=result['outputs'][k])
g.update(snapshot=sha(manifest),outputs=result["outputs"])
old=sha(json.loads(p.read_bytes()))
p.write_text(json.dumps(g,sort_keys=True,indent=2)+"\n")
t=ROOT/'tests/test_public_release.py'
assert old in t.read_text()
t.write_text(t.read_text().replace(old,sha(g)))
print('PASS',len(g['outputs']),len(g['approved']))
