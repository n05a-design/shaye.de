#!/usr/bin/env python3
"""Read-only grouping of private uses09.json. Generates a private review aid.
No approvals, no calls to the renderer, no edits to source data or publication.
Group identity is NOT a rights identity; per-use facts remain authoritative.
"""
from pathlib import Path
import argparse, collections, hashlib, json, re

HEX=re.compile(r'[0-9a-f]{64}\Z')
ID=re.compile(r'(use|preview|origin)-[0-9a-f]{24}\Z')
FIELDS={'useId','route','subjectId','role','assetId','contentHash','sourceHash','rights'}

def check(ok,msg):
    if not ok: raise ValueError(msg)

def encode(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

def group(rows):
    check(isinstance(rows,list) and bool(rows),'register must be a nonempty list')
    seen=set(); buckets=collections.defaultdict(list)
    for r in rows:
        check(isinstance(r,dict) and set(r)==FIELDS and all(isinstance(v,str) for v in r.values()),'record schema')
        match=ID.fullmatch(r['useId']); check(match is not None and r['useId'] not in seen,'unknown or duplicate use ID')
        seen.add(r['useId']); kind=match[1]
        check(bool(HEX.fullmatch(r['contentHash'])) and (not r['sourceHash'] or HEX.fullmatch(r['sourceHash'])),'hash')
        check(r['rights'] in {'HOLD','OPEN','unknown','restricted','cleared'},'rights vocabulary')
        check(bool(r['role'] and r['subjectId']),'subject/role')
        if kind=='origin': check(r['route'].startswith('source:') and bool(r['assetId']),'origin identity')
        else: check(r['route'].startswith('/') and r['route'].endswith('/'),'route identity')
        if r['assetId']:
            check(bool(r['sourceHash']),'asset provenance')
            key=('asset',r['assetId'])
        else:
            check(kind=='use','non-asset observations are unsupported')
            key=('editorial',r['route'],r['subjectId'])
        buckets[key].append(dict(r,recordType={'use':'CANDIDATE','preview':'OBSERVATION','origin':'ORIGIN'}[kind]))
    groups=[]
    for key, raw_members in sorted(buckets.items()):
        members = sorted(raw_members, key=lambda r: r['useId'])
        groups.append({'groupId':'group-'+hashlib.sha256(encode(key)).hexdigest()[:24], 'key':list(key),
            'status':'REVIEW_ONLY','routes':sorted({r['route'] for r in members if r['recordType']!='ORIGIN'}),
            'rightsCounts':dict(sorted(collections.Counter(r['rights'] for r in members).items())),
            'typeCounts':dict(sorted(collections.Counter(r['recordType'] for r in members).items())),
            'candidateSourceHashes':sorted({r['sourceHash'] for r in members if r['recordType']=='CANDIDATE' and r['sourceHash']}),
            'evidenceDraft':{'rightsholder':'','evidenceRef':'','conditions':'','notes':''},'members':members})
    out={'status':'DRAFT','release':'HOLD','approvals':0,'registerDigest':hashlib.sha256(encode(sorted(rows,key=lambda r:r['useId']))).hexdigest(),
         'recordCount':len(rows),'groupCount':len(groups),'groups':groups}
    check(sum(len(g['members']) for g in groups)==len(rows),'loss of members')
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('register',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    check(not a.output.exists() and not a.output.is_symlink(),'output already exists')
    out=group(json.loads(a.register.read_bytes()))
    with a.output.open('x',encoding='utf-8') as f: json.dump(out,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in out.items() if k!='groups'},indent=2))

if __name__=='__main__': main()
