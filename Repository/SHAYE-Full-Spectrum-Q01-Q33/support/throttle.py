from perf_qualify import CWV_ROUTES, measure_interactions,measure_cwv_suite,system_info
from qa_product import identity
from qa_checks_runtime import StaticServer
from pathlib import Path
import os,json
r=Path(os.environ['R'])
site=Path((r/'final/private-2.log').read_text().splitlines()[-1])
report=dict(identity=identity(site),system=system_info(),interactionMethod="targeted requestAnimationFrame probes, not INP")
with StaticServer(site) as url:
 report['interactions']=measure_interactions(url)
 for mobile in (False,True):
  for warm in (False,True):
   name=('mobile' if mobile else 'desktop')+('-warm' if warm else '-cold')
   print(name,flush=True)
   report[name]=measure_cwv_suite(url,CWV_ROUTES,mobile=mobile,warm=warm,throttle=True,runs=5)
   (r/'throttled.json').write_text(json.dumps(report))
assert report['identity']==identity(site)
