from pathlib import Path
import os,json,statistics,hashlib
r=Path(os.environ['R'])
f=r/'final'
def load(path):return json.loads(path.read_bytes())
def write(name,obj):(r/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2))
b=load(f/'binding.json')
s=load(f/'lighthouse/summary.json')
for k,d in s.items():
 raw=load(f/'lighthouse'/f'{k}.json')
 d['failedSeoAudits']=[a['id'] for a in raw['categories']['seo']['auditRefs'] if raw['audits'][a['id']]['score']==0]
 d['finalUrl']=raw['finalDisplayedUrl']
 d['metrics']={k:raw['audits'][k].get('numericValue') for k in ('largest-contentful-paint','total-blocking-time','cumulative-layout-shift')}
print('lh',[(k,v['scores']['performance']) for k,v in s.items() if v['scores']['performance']<.95],set(str(v['failedSeoAudits']) for v in s.values()))
print('access',min(v['scores']['accessibility'] for v in s.values()))
write('lighthouse-analysis.json',dict(binding=b,runs=s))
out={}
for version in ('search','search-previous'):
 data=load(r/(version+'.json'))
 rows={}
 for label in ('freeze','current'):
  for period in ('early','settled'):
   samples=[x[period] for x in data['runs'] if x['version']==label]
   rows[label+'-'+period]=dict(n=len(samples),lcpMedian=statistics.median(s['lcps'][-1][0] for s in samples),
     elements=sorted(set(s['lcps'][-1][3] for s in samples)),
     encodedBodySizeMedian=statistics.median(sum(x['encoded'] for x in s['resources']) for s in samples),
     transferSizeMedian=statistics.median(sum(x['transfer'] for x in s['resources']) for s in samples))
 out[version]=rows
print(out['search'])
write('search-summary.json',out)
for v in load(f/'build-repro-scale.json')['q31_scalability']['benchmarks']:
 print(v['factor'],v['routes'],v['uses'],v['build_seconds'],v['output_bytes'])
for k,v in load(f/'browser-a11y-responsive.json').items():
 print(k,v.get('status'),v.get('runs'))
