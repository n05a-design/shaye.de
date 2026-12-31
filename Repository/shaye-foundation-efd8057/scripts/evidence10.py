#!/usr/bin/env python3
"""Offline consistency check for R10's *fixed synthetic* profile, not a release approval.
Does not execute browser tests or verify output bytes absent from the review ZIP.
"""
import uuid
import argparse, copy, hashlib, itertools, json, re
from pathlib import Path

ROUTES = {'/'} | {'/'+x+'/' for x in ('work blog type fotografie projects about kontakt suche downloads recht oase architektur rift opaque blog/farbenlehre tim projects/glide-to-do').split()}
CONFIGS = ((360,2,True),(1440,1,True),(768,1,False))
ENGINES = ('chromium','firefox','webkit')
EXPECTED = set(itertools.product(ENGINES, CONFIGS, ROUTES))
CASE_KEYS = {'engine','width','dpr','js','route','requests','completed','internalBlobs'}

def need(v, msg):
    if not v: raise ValueError(msg)

def digest(b): return hashlib.sha256(b).hexdigest()
def sha(x): return digest(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def urls(xs):
    need(type(xs) is list and all(type(x) is str for x in xs), 'invalid URL list')
    need(len(xs)==len(set(xs)), 'duplicate URL')
    return set(xs)

def check(pin, report, pinhash):
    need(set(pin['edges'])==ROUTES,'route contract')
    need(report['profile']=='SYNTHETIC_ONLY' and report['release']=='HOLD','release scope')
    need(report['pin']==pinhash,'pin digest')
    need(pin['authority']['profile']=='SYNTHETIC_ONLY' and pin['authority']['revoked'] is False,'fixture authority')
    need(pin['authority']['inputs']==sha(pin['inputs']) and pin['authority']['inventory']==pin['inventory'],'input/inventory binding')
    need(len(pin['outputs'])==28 and all(re.fullmatch('[a-f0-9]{64}',v) for v in pin['outputs'].values()),'output manifest')
    need(set(k for k in pin['outputs'] if k.endswith('.html'))=={r[1:]+'index.html' for r in ROUTES},'HTML coverage')
    outputs={'/'+k.removesuffix('index.html') for k in pin['outputs']}
    for r,targets in pin['edges'].items():
        need(urls(targets)<=outputs,'unknown graph target '+r)
    need(report['files']==len(outputs) and report['edges']==sum(map(len,pin['edges'].values()))==316,'graph counts')
    # The current live script mutates each input, seven authority fields,
    # each usage (371 including two slides and five search preview placements), one foreign input and each output. Count is not proof of execution.
    need(report['negatives']==len(pin['inputs'])+7+371+1+len(pin['outputs'])==460,'negative count')
    seen=set(); observed=set(); unconfirmed=[]
    for c in report['cases']:
        need(set(c)==CASE_KEYS and type(c['js']) is bool and type(c['width']) is int and type(c['dpr']) is int,'case schema')
        identity=(c['engine'],(c['width'],c['dpr'],c['js']),c['route'])
        need(identity in EXPECTED and identity not in seen,'unexpected or duplicate case')
        seen.add(identity)
        route=c['route']; allowed={route}|set(pin['edges'][route])
        requests=urls(c['requests']); completed=urls(c['completed'])
        need(completed<=requests<=allowed,'request/completion scope')
        required={route}|{x for x in allowed if x.endswith('.css') or (c['js'] and x.endswith('.js'))}
        required|={x for x in requests if x.endswith('.webp') or (c['js'] and x.endswith('.woff2'))}
        late={x for x in requests-completed if x.endswith('.woff2')}
        if late: unconfirmed.append({'engine':c['engine'],'route':route,'width':c['width'],'js':c['js'],'fonts':sorted(late)})
        if c['js']: required|={x for x in allowed if x.endswith('.woff2')}
        need(required<=completed,'missing required completed resource '+route)
        blobs=c['internalBlobs'];need(type(blobs) is list,'blob schema')
        need(not blobs or (c['engine']=='webkit' and route=='/oase/' and all(x=='image' for x in blobs)),'unexpected blob')
        observed|=requests
    need(seen==EXPECTED,'incomplete matrix')
    return {'cases':len(seen),'output_manifest_entries':len(outputs),'edges':report['edges'],'negative_count_reported':report['negatives'],'observed_output_urls':len(observed),'not_observed_in_browser_matrix':sorted(outputs-observed),'unconfirmed_font_completions':unconfirmed,'status':'PARTIAL_RECORDED_EVIDENCE_ONLY' if unconfirmed else 'CONSISTENT_RECORDED_EVIDENCE_ONLY','release':'HOLD'}

def verify_inputs(root,pin):
    files={'src/'+p.relative_to(root/'src').as_posix():p.read_bytes() for p in (root/'src').rglob('*') if p.is_file() and p.relative_to(root/'src').as_posix()!='render.ts'}
    files.update({p.relative_to(root/'fixture').as_posix():p.read_bytes() for p in (root/'fixture').rglob('*') if p.is_file()})
    site=json.loads(files['content/site.json'])
    site['heroSlides']=json.loads((root/'tests/oda02-slides.json').read_bytes())
    files['content/site.json']=json.dumps(site,ensure_ascii=False).encode()
    for name in ('build.py','base.css','E.css'):
        files['variants/'+name]=(root/'variants'/name).read_bytes()
    files['astro.config.mjs']=(root/'scripts/profile08/config.mjs').read_bytes()
    profile=dict(distribution=True,origin='https://portfolio.invalid',legal=dict(imprint='Synthetisches Testimpressum',privacy='Synthetischer Datenschutzhinweis'))
    files['src/render.ts']=('export const projection = '+json.dumps(profile)+';').encode()
    files['package.json']=b'{"type":"module","version":"0.9.2","private":true}'
    need({k:digest(v) for k,v in files.items()}==pin['inputs'],'input hashes')
    return len(files)

def negative_ids(pin,uses):
    return ({'input:'+k for k in pin['inputs']} | {'output:'+k for k in pin['outputs']} |
            {'use:'+k for k in uses} | {'authority:'+k for k in ('holder','revoked','profile','inventory','expires','approved','real')} | {'foreign'})

def qualify(root,report,receipt,uses):
    need(set(report)=={"run","http","resources","denied","profile","release","negatives","cases","pin","files","edges"},"report schema")
    need(set(receipt)=={"run","report","runner"},"receipt schema")
    raw=(root/'tests/projection-oda04.json').read_bytes()
    pin=json.loads(raw)
    result=check(pin,report,digest(raw))
    verify_inputs(root,pin)
    need(uuid.UUID(receipt['run']).version==4 and receipt['run']==report['run'],'run')
    need(receipt['report']==sha(report) and receipt['runner']==digest((root/'tests/synthetic10.py').read_bytes()),'receipt')
    need(sha(uses)==pin['inventory'],'usage binding')
    need(set(pin['authority']['approvedUses'])==set(uses)
         and len(pin['authority']['approvedUses'])==len(uses),'use grant scope')
    ids=negative_ids(pin,uses)
    need(len(ids)==report['negatives'] and set(report['denied'])==ids and len(report['denied'])==len(ids),'negative identities')
    need(report['http']==pin['outputs'],'HTTP bodies')
    need(set(report['resources'])=={case_id(c) for c in report['cases']},'resource coverage')
    for c in report['cases']:
        record=report['resources'][case_id(c)]
        need(set(record)=={"required","optional","failed"},"resource schema")
        need(record['failed']==[] and urls(c['requests'])==urls(c['completed']),'unfinished request')
        need(record['required']==sorted(x for x in c['requests'] if x.endswith(('.css','.js','.webp','.woff2')) or x==c['route']),'required scope')
        need(record['optional']==sorted(set(c['requests'])-set(record['required'])),'optional scope')
    need(not result['unconfirmed_font_completions'],'late font')
    return result

def case_id(c):
    return f"{c['engine']}:{c['width']}:{c['dpr']}:{int(c['js'])}:{c['route']}"

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('review_root',type=Path);ap.add_argument('--selftest',action='store_true');a=ap.parse_args()
    raw=(a.review_root/'tests/projection-oda04.json').read_bytes();pin=json.loads(raw);report=json.loads((a.review_root/'review/synthetic10.json').read_bytes());h=digest(raw)
    out=check(pin,report,h);out['verified_input_hashes']=verify_inputs(a.review_root,pin)
    if a.selftest:
        def dup(d): d['cases']=[copy.deepcopy(d['cases'][0]) for _ in range(180)]
        def font(d):
            c=next(c for c in d['cases'] if c['js'] and any(x.endswith('.woff2') for x in c['requests']));f=next(x for x in c['requests'] if x.endswith('.woff2'));c['requests'].remove(f);c['completed'].remove(f)
        def css(d):
            c=d['cases'][0];f=next(x for x in c['completed'] if x.endswith('.css'));c['completed'].remove(f)
        def unknown(d): d['cases'][0]['requests'].append('/studio/')
        def blob(d): d['cases'][0]['internalBlobs']=['script']
        mutations={'duplicate matrix':dup,'missing font':font,'missing CSS completion':css,'unapproved request':unknown,'wrong blob':blob,'wrong pin':lambda d:d.update(pin='0'*64),'wrong negative count':lambda d:d.update(negatives=478),'wrong release':lambda d:d.update(release='PASS')}
        denied=[]
        for name,mutate in mutations.items():
            d=copy.deepcopy(report);mutate(d)
            # Original review10 export's three report checks, reproduced verbatim in scope.
            old_accepts=(d['pin']==h and len(d['cases'])==180 and d['release']=='HOLD')
            try: check(pin,d,h)
            except ValueError as exc: denied.append({'case':name,'original_export_report_check_accepts':old_accepts,'candidate_rejects':True,'reason':str(exc)})
            else: raise RuntimeError('accepted '+name)
        out['selftests']=denied
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
