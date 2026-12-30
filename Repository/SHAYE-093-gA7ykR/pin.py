import sys,json
sys.path.insert(0,"tests")
from test_public_release import fixture,select,PROFILE,render_pair,sha,ROOT,SCOPE
files,manifest=select(fixture(),PROFILE)
site,result=render_pair(files,manifest,public_profile=PROFILE)
grant=dict(scope=SCOPE,owner="fixture",evidence="test only",expires="2030-01-01",revoked=False,profile=PROFILE,snapshot=sha(manifest),approved=manifest["uses"],outputs=result["outputs"])
(ROOT/"tests/public-fixture.json").write_text(json.dumps(grant,sort_keys=True,indent=2)+"\n")
print(site)
