#!/usr/bin/env python3
"""Rebuild, execute synthetic regression and refresh the separate host evidence. No deployment."""
from pathlib import Path
import sys,subprocess,os,tempfile,shutil
if not __debug__: raise SystemExit('Do not use python -O; the tests use assertions.')
r=Path(__file__).resolve().parent
env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
subprocess.run(['node',str(r/'generate_contract.js'),'--check'],check=True,cwd=r,env=env)
subprocess.run([sys.executable,str(r/'build.py')],check=True,cwd=r,env=env)
for test in ('qualify','revision','projects','media','composition','agent_delivery','product','hardening','foundation_bridge_test','lifecycle','editorial','creative','creative_delivery','daily_driver','daily_rollback','real_hardening'):
    print('RUN',test,flush=True)
    name='foundation-bridge' if test=='foundation_bridge_test' else test.replace('_','-') if test in {'daily_driver','daily_rollback','real_hardening'} else test
    with (r/'evidence'/f'{name}.log').open('w',encoding='utf-8') as log:
        subprocess.run([sys.executable,str(r/'tests'/f'{test}.py')],cwd=r,stdout=log,stderr=subprocess.STDOUT,check=True,env=env)
# Run each host probe only once, then retain matching report/log bytes and aggregate.
with tempfile.TemporaryDirectory(prefix='shaye-qualification-') as tmp:
    out=Path(tmp)/'host'
    code=subprocess.run([sys.executable,str(r/'qualify_host.py'),'--output',str(out)],cwd=r,env=env).returncode
    if code not in (0,2):raise SystemExit('Host qualification FAIL; run qualify_host.py with a fresh private output to inspect results.')
    verification=subprocess.run([sys.executable,str(r/'verify_host.py'),str(out)],cwd=r,env=env).returncode
    if verification!=code:raise SystemExit('Host receiver verification mismatch')
    for probe,name in [('native','native'),('platform_matrix','platform'),('native_recovery','native-recovery'),('native_restart','native-restart')]:
        shutil.copyfile(out/f'{probe}.log',r/'evidence'/f'{name}.log')
        shutil.copyfile(out/f'{name}-results.json',r/'evidence'/f'{name}-results.json')
    shutil.copyfile(out/'HOST-QUALIFICATION.json',r/'evidence/host-qualification-results.json')
with (r/'evidence/host-evidence.log').open('w',encoding='utf-8') as log:
    subprocess.run([sys.executable,str(r/'tests/host_evidence_test.py')],cwd=r,stdout=log,stderr=subprocess.STDOUT,check=True,env=env)
print('Synthetic regression complete. Host qualification '+('PASS' if code==0 else 'PARTIAL; inspect evidence/host-qualification-results.json')+'. No real-device or release approval implied.')
