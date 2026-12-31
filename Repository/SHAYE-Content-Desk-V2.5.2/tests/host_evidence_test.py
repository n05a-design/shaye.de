#!/usr/bin/env python3
"""Receiver verification and negative evidence tests. Test fixtures never authorize release."""
from pathlib import Path
import hashlib,json,shutil,tempfile,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from verify_host import verify,EXPECTED,PROBES,sha
E=R/'evidence';results=[]
NAMES={'native':'native','platform_matrix':'platform','native_recovery':'native-recovery','native_restart':'native-restart'}
def record(name):results.append({'name':name,'status':'PASS'});print('PASS',name)
def manifest(d):
 (d/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(d.iterdir()) if p.is_file() and p.name!='SHA256SUMS.txt'),encoding='utf-8')
def edit(d,n,fn):
 p=d/n;j=json.loads(p.read_text());fn(j);p.write_text(json.dumps(j),encoding='utf-8');manifest(d)
def reject(d):
 try:verify(d)
 except (ValueError,TypeError,KeyError,OSError):return
 raise AssertionError('Invalid evidence accepted')
with tempfile.TemporaryDirectory() as t:
 t=Path(t);base=t/'base';base.mkdir();shutil.copyfile(E/'host-qualification-results.json',base/'HOST-QUALIFICATION.json')
 for probe,name in NAMES.items():
  shutil.copyfile(E/f'{name}-results.json',base/PROBES[probe]);shutil.copyfile(E/f'{name}.log',base/f'{probe}.log')
 manifest(base);actual=verify(base);assert actual['status'] in {'PASS','PARTIAL'};assert sum(actual['counts'].values())==17;record('Actual host evidence: exact integrity and consistent status')
 def case():
  p=t/'case';shutil.rmtree(p,ignore_errors=True);shutil.copytree(base,p);return p
 d=case();(d/'native.log').write_text('tampered');reject(d);record('Altered report/log bytes rejected')
 d=case();(d/'extra.txt').write_text('private');manifest(d);reject(d);d=case();(d/'native.log').unlink();manifest(d);reject(d);record('Extra and missing evidence rejected')
 d=case();edit(d,'HOST-QUALIFICATION.json',lambda j:j.update(htmlSha256='0'*64));reject(d);d=case();edit(d,'HOST-QUALIFICATION.json',lambda j:j['supportSha256'].update({'tests/browser_support.py':'0'*64}));reject(d);record('Wrong release and support revision rejected even with recomputed manifest')
 d=case();edit(d,'HOST-QUALIFICATION.json',lambda j:j.update(status='PASS' if j['status']!='PASS' else 'PARTIAL'));reject(d);d=case();edit(d,'HOST-QUALIFICATION.json',lambda j:j['results']['native']['checks'].update(file='FAIL'));reject(d);record('Contradictory status and per-probe checks rejected')
 d=case();p=d/'SHA256SUMS.txt';p.write_text(p.read_text()+p.read_text().splitlines()[0]+'\n');reject(d);d=case();p=d/'HOST-QUALIFICATION.json';s=p.read_text();p.write_text(s.replace('{','{"schema":"forged",',1));manifest(d);reject(d);record('Duplicate manifest and JSON keys rejected')
 try:verify(base,'Windows' if actual['reportedOS']!='Windows' else 'Darwin')
 except ValueError:pass
 else:raise AssertionError('Wrong OS accepted')
 record('Expected OS mismatch rejected (self-reported, not authenticated)')
 # Construct internally consistent synthetic fixtures, deliberately not real host runs.
 for desired in ('PASS','FAIL'):
  d=case();h=json.loads((d/'HOST-QUALIFICATION.json').read_text());
  for probe,name in PROBES.items():
   p=d/name;raw=json.loads(p.read_text());r=raw['results'];flat=r if probe in ('native','platform_matrix') else {f'{e}/{o}':v for e,rs in r.items() for o,v in rs.items()}
   for v in flat.values():v['status']='PASS'
   if desired=='FAIL' and probe=='native':flat['file']['status']='FAIL'
   p.write_text(json.dumps(raw));checks={k:v['status'] for k,v in flat.items()};h['results'][probe].update(checks=checks,status='FAIL' if 'FAIL' in checks.values() else 'PASS',exitCode=1 if 'FAIL' in checks.values() else 0,reportSha256=sha(p))
  h['status']=desired;(d/'HOST-QUALIFICATION.json').write_text(json.dumps(h));manifest(d);assert verify(d)['status']==desired
 record('Synthetic PASS/FAIL aggregation is consistent and remains HOLD')
(E/'host-evidence-results.json').write_text(json.dumps({'sha256':sha(R/'SHAYE-Content-Desk-V2.5.2.html'),'verifierSha256':sha(R/'verify_host.py'),'results':results},indent=2)+'\n')
