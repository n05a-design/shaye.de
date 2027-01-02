"""PA2: accept only three newly executed, byte-bound browser matrices."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from build import OUT, verify_generation
from matrix import sites, cases, key_pages, profiles, extra, validate_measurement


def require(ok, label):
    if not ok:
        raise ValueError(label)


def validate(receipt, engine, head, record, start):
    r = receipt
    end = datetime.now(timezone.utc)
    require(r['schema'] == 2 and r['engine'] == engine and r['browser_version'], 'engine')
    require(start <= datetime.fromisoformat(r['started_utc']) <=
            datetime.fromisoformat(r['ended_utc']) <= end, 'time')
    require(r['commit'] == head, 'commit')
    require(r['runner_sha256'] == sha256(Path(__file__).with_name('matrix.py').read_bytes()).hexdigest(), 'runner')
    manifest = sha256((OUT/'generation.json').read_bytes()).hexdigest()
    require(manifest == r['generation_manifest_before'] == r['generation_manifest_after'], 'build')
    expected = {(site,w,t,m,path) for site in sites
                for w,h,t,m in profiles+extra+[(390,844,'light','off')]
                for path in (key_pages if (w,h,t,m) in extra else cases[:-1])}
    require(len(expected) == r['expected'] == r['executed'] == len(r['measurements']) > 0, 'coverage')
    for row in r['measurements']:
        scenario = tuple(row['scenario'])
        require(scenario in expected, 'duplicate or unknown case')
        expected.remove(scenario)
        site,_,theme,_,path = scenario
        hashes = record['source']['dist'] if site == 'R' else record['outputs'][site]
        require(hashes[path.lstrip('/')+'index.html'] == row['html_sha256'], 'HTML')
        require(not row['errors'] and not validate_measurement(site,theme,row['data'],row['http_status']), 'measurement')
    require(not expected, 'missing cases')


def main():
    record = verify_generation(OUT)
    head = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    for engine in ('chromium','firefox','webkit'):
        start = datetime.now(timezone.utc)
        pattern = engine+'-matrix-*.receipt.json'
        old = set(OUT.glob(pattern))
        subprocess.run([sys.executable,'-B','variants/matrix.py',engine],check=True)
        path, = set(OUT.glob(pattern))-old
        r = json.loads(path.read_bytes())
        require(path.name == f"{engine}-matrix-{r['run_id']}.receipt.json", 'run id')
        validate(r,engine,head,record,start)
        print(engine,r['browser_version'],r['executed'],sha256(path.read_bytes()).hexdigest(),flush=True)


if __name__ == '__main__':
    main()
