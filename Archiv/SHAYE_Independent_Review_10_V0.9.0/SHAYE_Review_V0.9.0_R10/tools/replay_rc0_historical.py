#!/usr/bin/env python3
"""Read-only diagnostic replay of the exact R10 baseline. Not a release gate.
The archived producer used Python 3.12.16 on macOS; its gzip OS byte is
inferred as 19 from exact hashes. Never select a header by matching arbitrary
hashes in a new run. New producer/verifier must use an explicit codec contract.
"""
import argparse, gzip, hashlib, json, os, runpy, sys
from pathlib import Path

EXPECTED_REVIEW = '7a1076fa320f676bae5d078759ee4e98d3115c46da6238211c612fc85a657b94'
EXPECTED_DIST = 'b37b63793d476c5eec92d99970698a552e8ace779faa9e950c754421ba1057b1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def need(ok, msg):
    if not ok: raise ValueError(msg)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review_zip', type=Path)
    parser.add_argument('distribution_zip', type=Path)
    parser.add_argument('extracted_review', type=Path)
    a = parser.parse_args()
    root = a.extracted_review.resolve()
    dist = a.distribution_zip.resolve()
    need(sha(a.review_zip)==EXPECTED_REVIEW and sha(dist)==EXPECTED_DIST, 'exact historical ZIPs only')
    # Verify the trusted, exact original ZIP bytes against the extracted tree.
    import zipfile
    with zipfile.ZipFile(a.review_zip) as z:
        for name in z.namelist():
            p=root/name
            need(p.is_file() and not p.is_symlink() and p.read_bytes()==z.read(name), 'different extracted file: '+name)
    v=json.loads((root/'review/versions.json').read_text())
    need(v['python']=='3.12.16' and v['os'].startswith('macOS-'), 'historical environment mismatch')
    d=json.loads((root/'review/distribution08.json').read_text())
    original=gzip.compress
    records=[t for k in ('browser','responsive') for b in d[k] for t in b['transfers'] if t['encoding']=='gzip']
    need(records, 'no compressed records')
    different=0
    for t in records:
        path=t['path']; key=path[1:]+('index.html' if path.endswith('/') else '')
        data=(root/'synthetic'/key).read_bytes()
        if key.endswith('.html'): data=data.replace(b'https://portfolio.invalid',b'https://stage.invalid')
        enc=original(data,compresslevel=9,mtime=0)
        different+=hashlib.sha256(enc).hexdigest()!=t['responseHash']
        historic=enc[:9]+bytes([19])+enc[10:]
        need(len(historic)==t['size'] and hashlib.sha256(historic).hexdigest()==t['responseHash'] and gzip.decompress(historic)==data, 'not solely historical OS-byte mismatch: '+key)
    print(json.dumps({'profile':'HISTORICAL_ONLY','gzip_records':len(records),'native_hash_mismatches':different,'historical_hash_matches':len(records),'inferred_os_byte':19},indent=2))
    def historic_compress(data, compresslevel=9, *, mtime=None):
        need(mtime==0,'unexpected gzip mode')
        x=original(data,compresslevel=compresslevel,mtime=mtime)
        return x[:9]+bytes([19])+x[10:]
    os.chdir(root)
    sys.path.insert(0,str(root/'tests'))
    sys.dont_write_bytecode=True
    gzip.compress=historic_compress
    try:
        for name,args in [('release09.py',['.',str(dist)]),('negative09.py',['review']),('receipt08.py',['review'])]:
            sys.argv=[name,*args]
            runpy.run_path(str(root/'tests'/name),run_name='__main__')
    finally: gzip.compress=original
    print('PASS historical exact-byte replay; NOT a new build or release authorization')

if __name__=='__main__': main()
