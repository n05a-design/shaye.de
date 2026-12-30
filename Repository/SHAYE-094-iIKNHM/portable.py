import os,json,shutil,hashlib,zipfile,subprocess
from pathlib import Path
w=Path(os.environ['R'])
p=Path(os.environ['P'])
dst=w/'Review/Fixture'
dst.mkdir(parents=True,exist_ok=True)
allow={k:h for h,k in [x.split('  ',1) for x in (p/'REVIEW-ALLOWLIST.sha256').read_text().splitlines()]}
sources=set(subprocess.check_output(['git','ls-files'],text=True).splitlines())
exclude={'grants.py','release_views.py','tests/living.py','tests/private_static.py','tests/receipt10.py','tests/projection-oda03.json','tests/owner_distribution.py','tests/synthetic10.py'}
new={'scripts/release_manifest.py','tests/release_atomic.py','tests/indexing_policy.py','tests/deploy_fixture.py'}
files={name[8:] for name in allow if name.startswith('Fixture/')} - exclude | new
for name in sorted(files):
 out=dst/name
 out.parent.mkdir(parents=True,exist_ok=True)
 if name.startswith('fixture/'):
  src=p/'Review/Fixture'/name
  assert hashlib.sha256(src.read_bytes()).hexdigest()==allow['Fixture/'+name]
 else:
  assert name in sources,name
  src=Path(name)
 shutil.copyfile(src,out)
pkg=json.load(open('package.json'))
pkg['scripts']={'release':'node scripts/release.mjs','test':'node scripts/python.mjs -B tests/test_public_release.py','test:atomic':'node scripts/python.mjs -B tests/release_atomic.py','test:index':'node scripts/python.mjs -B tests/indexing_policy.py','test:gallery':'node scripts/python.mjs -B variants/test_owner.py'}
(dst/'package.json').write_text(json.dumps(pkg,indent=2)+'\n')
print('files',len(files))
(w/'selection.txt').write_text('\n'.join(sorted('Fixture/'+x for x in files))+'\n')
