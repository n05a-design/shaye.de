#!/usr/bin/env python3
"""Verify a returned V2.5.2 host report directory, against the exact local release. No network or execution of received code.
Integrity and consistency only, not authentication or proof of a real device/person. Exit 0 PASS, 2 PARTIAL, 1 FAIL/invalid.
"""
from pathlib import Path
import argparse, json, re, sys, stat
from qualify_host import R,H,PROBES,sha,status_report

LIMIT=8*1024*1024
EXPECTED={'HOST-QUALIFICATION.json','SHA256SUMS.txt',*PROBES.values(),*(f'{p}.log' for p in PROBES)}
SUPPORT=('tests/browser_support.py','verify_intake.py','intake_contract.json')

def unique(pairs):
    out={}
    for key,value in pairs:
        if key in out:raise ValueError('Duplicate JSON key: '+key)
        out[key]=value
    return out

def load(p):
    return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=lambda v:(_ for _ in ()).throw(ValueError('Non-finite JSON value')))

def require(ok,message):
    if not ok:raise ValueError(message)

def verify(folder,expected_os=None):
    folder=Path(folder)
    require(folder.is_dir() and not folder.is_symlink(),'Not a regular report directory')
    files={p.name:p for p in folder.iterdir()}
    require(set(files)==EXPECTED,'Unexpected/missing evidence entries')
    for p in files.values():
        s=p.lstat();require(stat.S_ISREG(s.st_mode) and s.st_size<=LIMIT,'Unsafe or oversized evidence: '+p.name)
    manifest={}
    for line in files['SHA256SUMS.txt'].read_text(encoding='utf-8').splitlines():
        m=re.fullmatch(r'([0-9a-f]{64})  ([A-Za-z0-9_.-]+)',line);require(m is not None,'Malformed manifest line')
        digest,name=m.groups();require(name not in manifest,'Duplicate manifest entry');manifest[name]=digest
    require(set(manifest)==EXPECTED-{'SHA256SUMS.txt'},'Manifest coverage mismatch')
    for n,d in manifest.items():require(sha(files[n])==d,'File SHA-256 mismatch: '+n)
    report=load(files['HOST-QUALIFICATION.json']);digest=sha(H)
    require(report['schema']=='shaye-host-qualification/2' and report['publication']=='HOLD','Wrong schema or publication state')
    require(report['htmlSha256']==digest and report['runnerSha256']==sha(R/'qualify_host.py'),'Wrong application or runner revision')
    require(report['probeSha256']=={p:sha(R/'tests'/f'{p}.py') for p in PROBES},'Wrong probe revisions')
    require(report['supportSha256']=={n:sha(R/n) for n in SUPPORT},'Wrong supporting revisions')
    host=report['host'];require(all(isinstance(host.get(k),str) and host[k].strip() for k in ('os','release','architecture','python')),'Incomplete host metadata')
    if expected_os:require(host['os']==expected_os,'Unexpected operating system (self-reported)')
    require(set(report['results'])==set(PROBES),'Wrong probe coverage')
    states={}
    for p,name in PROBES.items():
        row=report['results'][p];raw=load(files[name]);actual=status_report(p,raw,digest)
        require(row['checks']==actual,'Aggregate disagrees with raw probe: '+p)
        overall='FAIL' if 'FAIL' in actual.values() else 'BLOCKED' if 'BLOCKED' in actual.values() else 'PASS'
        require(row['status']==overall and row['reportSha256']==manifest[name] and row['logSha256']==manifest[f'{p}.log'],'Probe binding mismatch: '+p)
        require(type(row['exitCode']) is int and (row['exitCode']==0 or row['exitCode']==1 and overall=='FAIL'),'Unexpected exit code: '+p)
        states.update({f'{p}/{k}':v for k,v in actual.items()})
    overall='FAIL' if 'FAIL' in states.values() else 'PARTIAL' if 'BLOCKED' in states.values() else 'PASS'
    require(report['status']==overall,'Aggregate status mismatch')
    return {'status':overall,'htmlSha256':digest,'reportedOS':host['os'],'counts':{k:list(states.values()).count(k) for k in ('PASS','BLOCKED','FAIL')},'publication':'HOLD','scope':'Integrity and consistency only; host identity and actual execution are not authenticated.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('folder',type=Path);p.add_argument('--expected-os',choices=['Darwin','Windows','Linux']);a=p.parse_args()
    try:r=verify(a.folder,a.expected_os)
    except (ValueError,TypeError,KeyError,OSError) as e:print('INVALID:',e,file=sys.stderr);return 1
    print(json.dumps(r,ensure_ascii=False,indent=2));return {'PASS':0,'PARTIAL':2,'FAIL':1}[r['status']]
if __name__=='__main__':raise SystemExit(main())
