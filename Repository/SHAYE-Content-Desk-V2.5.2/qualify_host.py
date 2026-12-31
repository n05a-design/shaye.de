#!/usr/bin/env python3
"""Run native synthetic host checks without modifying shipped evidence or user browser profiles.
Exit 0 = all requested checks PASS; 2 = BLOCKED/PARTIAL; 1 = FAIL. No release authorization.
"""
from pathlib import Path
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone
from importlib.metadata import version, PackageNotFoundError
R=Path(__file__).resolve().parent
H=R/'SHAYE-Content-Desk-V2.5.2.html'
ENGINES={'chromium','firefox','webkit'}
PROBES={'native':'native-results.json','platform_matrix':'platform-results.json','native_recovery':'native-recovery-results.json','native_restart':'native-restart-results.json'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def status_report(probe,data,digest):
    if data.get('sha256')!=digest:raise ValueError('HTML digest mismatch')
    res=data['results'];allowed={'PASS','FAIL','BLOCKED'}
    if probe=='native':
        if set(res)!={'file','http'}:raise ValueError('Incomplete origin coverage')
        flat=res
    elif probe=='platform_matrix':
        if set(res)!=ENGINES:raise ValueError('Incomplete engine coverage')
        flat=res
    else:
        if set(res)!=ENGINES or any(set(x)!={'file','http'} for x in res.values()):raise ValueError('Incomplete engine/origin coverage')
        flat={f'{e}/{origin}':v for e,rs in res.items() for origin,v in rs.items()}
    if any(v.get('status') not in allowed for v in flat.values()):raise ValueError('Unknown probe status')
    return {k:v['status'] for k,v in flat.items()}

def main():
    if not __debug__:raise SystemExit('Do not use python -O')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',required=True,type=Path,help='New private directory, not inside application/FTP tree');a=ap.parse_args();out=a.output.resolve()
    if out==R or R in out.parents:ap.error('Output must be outside application directory')
    if out.exists():ap.error('Output already exists; choose a fresh directory')
    out.mkdir(parents=True,exist_ok=False)
    digest=sha(H);rows={};env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8');packages={}
    for p in ('playwright','Pillow','fonttools'):
        try:packages[p]=version(p)
        except PackageNotFoundError:packages[p]=None
    with tempfile.TemporaryDirectory(prefix='shaye-host-') as tmp:
        t=Path(tmp);(t/'tests').mkdir();(t/'evidence').mkdir()
        for p in (H,R/'verify_intake.py',R/'intake_contract.json'):shutil.copyfile(p,t/p.name)
        for n in [*PROBES,'browser_support']:shutil.copyfile(R/'tests'/f'{n}.py',t/'tests'/f'{n}.py')
        for probe,report in PROBES.items():
            log=out/f'{probe}.log';print('RUN',probe,flush=True)
            with log.open('wb') as f:
                try:code=subprocess.run([sys.executable,str(t/'tests'/f'{probe}.py')],cwd=t,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=240).returncode
                except subprocess.TimeoutExpired:code=124
            try:
                p=t/'evidence'/report;data=json.loads(p.read_text(encoding='utf-8'));states=status_report(probe,data,digest);shutil.copyfile(p,out/report)
                if code and not (code==1 and 'FAIL' in states.values()):raise ValueError(f'Unexpected exit code {code}')
                rows[probe]={'status':'FAIL' if 'FAIL' in states.values() else 'BLOCKED' if 'BLOCKED' in states.values() else 'PASS','checks':states,'exitCode':code,'reportSha256':sha(out/report),'logSha256':sha(log)}
            except Exception as e:rows[probe]={'status':'FAIL','detail':f'Missing or invalid probe evidence: {e}','exitCode':code}
    statuses=[x['status'] for x in rows.values()];overall='FAIL' if 'FAIL' in statuses else 'PARTIAL' if 'BLOCKED' in statuses else 'PASS'
    result={'schema':'shaye-host-qualification/2','htmlSha256':digest,'utc':datetime.now(timezone.utc).isoformat(),'host':{'os':platform.system(),'release':platform.release(),'architecture':platform.machine(),'python':platform.python_version(),'packages':packages},'status':overall,'scope':'Isolated synthetic host probes only. No real data, real product acceptance, Foundation integration or deployment.','publication':'HOLD','probeSha256':{n:sha(R/'tests'/f'{n}.py') for n in PROBES},'runnerSha256':sha(Path(__file__)),'supportSha256':{n:sha(R/n) for n in ('tests/browser_support.py','verify_intake.py','intake_contract.json')},'results':rows}
    (out/'HOST-QUALIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    files=sorted(p for p in out.iterdir() if p.is_file());(out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files),encoding='utf-8')
    print(overall,'—',out,flush=True);return 1 if overall=='FAIL' else 2 if overall=='PARTIAL' else 0
if __name__=='__main__':raise SystemExit(main())
