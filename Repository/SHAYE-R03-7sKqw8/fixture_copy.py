import os,shutil,subprocess
from pathlib import Path
w=Path(os.environ['R'])
d=w/'Review/Fixture'
d.mkdir(parents=True,exist_ok=True)
files=['package.json','package-lock.json','requirements.txt','scripts/synthetic10.py','scripts/projection09.py','scripts/evidence10.py','scripts/inventory.mjs','scripts/profile08/config.mjs','scripts/snapshot.mjs','scripts/snapshot.py','scripts/python.mjs','scripts/public-policy.mjs','scripts/release.mjs','scripts/release_e.py','tests/owner_distribution.py','tests/oda02-slides.json','tests/projection-oda03.json','tests/receipt10.py','tests/synthetic10.py','tests/living.py','tests/release_graph.py','variants/build.py','variants/base.css','variants/E.css','variants/test_owner.py','variants/references.py']
files+=subprocess.check_output(['git','ls-files','src']).decode().splitlines()
for name in files:
 p=d/name
 p.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(name,p)
shutil.copytree('fixture',d/'fixture')
for name in ['grants.py','release_views.py']:shutil.copyfile(w/name,d/name)
shutil.copytree(d,w/'trial')
