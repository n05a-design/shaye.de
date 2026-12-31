import os,json,time
from pathlib import Path
from qa_product import identity,validate_metrics
r=Path(os.environ['R'])
site=Path(os.environ['S'])
routes={}
for screen in ('desktop','mobile'):
 for state in ('cold','warm'):
  profile=screen+'-'+state
  for group in ('core','rest'):
   f=r/f'current-{profile}-{group}.json'
   while not f.exists():time.sleep(2)
   for route,metrics in json.loads(f.read_bytes()).items():
    routes.setdefault(route,{})[profile]=metrics
report=dict(identity=identity(site),routes=routes)
validate_metrics(site,report)
(r/'measured-manifest.json').write_bytes((site.parent/'manifest.json').read_bytes())
(r/'metrics.json').write_text(json.dumps(report))
