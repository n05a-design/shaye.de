from pathlib import Path
import tempfile,sys,json,os,zipfile,hashlib,stat,collections,csv,subprocess
from unittest.mock import patch
sys.path.insert(0,"scripts")
import public_release as pr
from synthetic10 import read_tree,digest
p=Path(os.environ['P'])
w=Path(os.environ['R'])
def verify(tree,files):
 assert {k:digest(v) for k,v in read_tree(tree).items()}==files
with zipfile.ZipFile(p/'SHAYE-V0.9.3-Review.zip') as z:
 allowed={key:h for h,key in [x.split('  ',1) for x in (p/'REVIEW-ALLOWLIST.sha256').read_text().splitlines()]}
 assert len(z.namelist())==len(allowed)==141
 assert len(set(z.namelist()))==141
 for entry in z.infolist():
  name=entry.filename
  assert not Path(name).is_absolute() and '..' not in Path(name).parts and '\\' not in name
  assert not stat.S_ISLNK(entry.external_attr>>16)
  data=z.read(name)
  assert digest(data)==allowed[name]
  assert not data.startswith((b'PK\x03\x04',b'\x1f\x8b',b'7z\xbc\xaf',b'# v2 git bundle',b'# v3 git bundle'))
 print('review 141 clean, no nested archives')
verify(p/'static2',json.loads((p/'PRIVATE-Manifest.json').read_bytes())['outputs'])
verify(w/'public',{k[1:]:v for k,v in json.loads((p/'PRIVATE-Manifest.json').read_bytes())['source']['media'].items()})
print('private + restored media verified')
with tempfile.TemporaryDirectory(dir=w) as temp:
 site=Path(temp)/'dist'
 site.mkdir()
 grant=json.load(open('tests/public-fixture.json'))
 pin=pr.sha(grant)
 with patch('public_release.select',return_value=({},{'uses':{}})),patch('public_release.render_pair',return_value=(site,{})),patch('public_release.validate_output'),patch('public_release.check_grant'):
  grant['snapshot']=pr.sha({'uses':{}})
  grant['approved']={}
  with patch('json.dump',side_effect=lambda r,f,**kw: (f.write('{"release":"HOLD"'),exec('raise OSError("interrupt")'))):
   try:pr.export(lambda:None,lambda:(grant,pin),'SYNTHETIC_PUBLIC_TEST')
   except OSError:print('interruption manifest exists:',(site.parent/'manifest.json').exists())
