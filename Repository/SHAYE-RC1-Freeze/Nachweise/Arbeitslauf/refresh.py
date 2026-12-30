import os,tempfile,subprocess,sys,json,shutil
from pathlib import Path
F=Path(os.environ['F'])
old=F/'preview'
with tempfile.TemporaryDirectory(dir=F) as t:
 new=Path(t)/'preview'
 subprocess.run([sys.executable,'variants/build.py'],env=dict(os.environ,SHAYE_STUDIES=str(new)),check=True)
 a,b=[json.loads((x/'generation.json').read_text()) for x in [old,new]]
 assert a['source']['dist']==b['source']['dist']
 delta=[(v,k) for v in b['outputs'] for k,h in b['outputs'][v].items() if a['outputs'][v][k]!=h]
 print(delta)
 assert delta==[('E','system/index.html')]
 for n in ['E/system/index.html','generation.json']:
  (new/n).replace(old/n)
 subprocess.run([sys.executable,'variants/build.py','--verify'],env=dict(os.environ,SHAYE_STUDIES=str(old)),check=True)
