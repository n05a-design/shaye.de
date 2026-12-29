from pathlib import Path
import shutil,subprocess,os
w=Path(os.environ['R'])
d=w/'Review/Fixture'
d.mkdir(parents=True,exist_ok=True)
files=['package.json','package-lock.json','requirements.txt','scripts/synthetic10.py','scripts/projection09.py','scripts/evidence10.py','scripts/inventory.mjs','scripts/profile08/config.mjs','scripts/snapshot.mjs','scripts/snapshot.py','tests/owner_distribution.py','tests/oda02-slides.json','tests/projection-oda02.json','tests/receipt10.py','tests/synthetic10.py','tests/living.py','variants/build.py','variants/base.css','variants/E.css','variants/test_owner.py']
files+=subprocess.check_output(['git','ls-files','src','fixture']).decode().splitlines()
for name in files:
 p=d/name
 p.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(name,p)
shutil.copyfile(w/'qa/grants.py',d/'grants.py')
shutil.copyfile(w/'qa/release_views.py',d/'release_views.py')
shutil.copytree(d,w/'repro-build')
