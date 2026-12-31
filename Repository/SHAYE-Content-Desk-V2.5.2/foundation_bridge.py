#!/usr/bin/env python3
"""Private Content Desk /2 -> Foundation preflight and photo inbox staging.
No code from intake archives is executed. No Foundation writes or build invocation.
Run locally with a trusted checkout, catalog and static PRIVATE preview. HOLD always.
"""
from pathlib import Path
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from urllib.parse import unquote
import argparse, io, json, os, re, stat, subprocess, sys, tempfile, zipfile
from verify_intake import verify, j, LIMIT, HEX, require

SCHEMA='shaye-foundation-plan/1'
SOURCE_PATHS=('AGENTS.md','scripts/intake.py','scripts/import.py','src/lib/routes.ts','src/lib/schema.ts','studio/domain.mjs','docs/FELDER.md','docs/STUDIO_ARCHITECTURE.md','content/software.json','content/studies.json','package.json')
MAX_HTML=8*1024*1024
MAX_CATALOG=32*1024*1024
SEGMENT=re.compile(r'[a-z0-9][a-z0-9-]*\Z')
PHOTO_EXT={'jpg','jpeg','png','webp'}

def digest(b):return sha256(b).hexdigest()
def encoded(o):return (json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
def safe(p,folder=False):
    p=Path(os.path.abspath(p))
    for q in (p,*p.parents):
        require(not q.is_symlink() and not getattr(q,'is_junction',lambda:False)() and not (getattr(q.lstat(),'st_file_attributes',0)&0x400), 'Symlink/junction: '+str(q))
    require(p.is_dir() if folder else p.is_file() and p.stat().st_nlink==1,'Not a regular unlinked input: '+str(p))
    return p

def read(p,limit):
    p=safe(p);require(p.stat().st_size<=limit,'Input exceeds limit: '+p.name)
    with p.open('rb') as f:b=f.read(limit+1)
    require(len(b)<=limit,'Input exceeds limit: '+p.name);return b

def git(root,*args):
    return subprocess.check_output(['git','--no-optional-locks','-c','core.fsmonitor=false','-C',str(root),*args],stderr=subprocess.PIPE,timeout=30).decode('utf-8').strip()

def within(p,root):return p==root or root in p.parents

def route_from_slug(slug):
    require(isinstance(slug,str),'Invalid slug')
    require(not slug or all(SEGMENT.fullmatch(s) for s in slug.split('/')),'Unsupported slug: '+slug)
    r='/'+slug+'/' if slug else '/'
    require(len(r)<=500,'Route length limit');return r

class Anchors(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.ids={}
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k=='id' and v:self.ids[v]=self.ids.get(v,0)+1

def snapshot(root,catalog,site):
    root=safe(root,True);catalog=safe(catalog);site=safe(site,True)
    require(not within(site,root/'.git') and not within(catalog,root/'.git'),'Git metadata not an input')
    gitroot=safe(git(root,'rev-parse','--show-toplevel'),True)
    require(within(root,gitroot),'Git root mismatch')
    head=git(root,'rev-parse','HEAD');branch=git(root,'rev-parse','--abbrev-ref','HEAD');require(re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}',head),'Invalid HEAD')
    require(not git(root,'status','--porcelain','--untracked-files=normal','--','.'),'Foundation worktree not clean; do not overwrite or reset')
    sources={}
    for n in SOURCE_PATHS:
        git(root,'ls-files','--error-unmatch','--',n)
        sources[n]=digest(read(root/n,2*1024*1024))
    raw=read(catalog,MAX_CATALOG);db=j(raw)
    require(isinstance(db,dict) and isinstance(db.get('pages'),list) and isinstance(db.get('media'),dict),'Unknown catalog shape; native Foundation validation needed')
    pages={};ids=set()
    for p in db['pages']:
        require(isinstance(p,dict) and isinstance(p.get('id'),str) and p['id'] and p['id'] not in ids,'Missing/duplicate catalog ID')
        r=route_from_slug(p.get('slug'));require(r not in pages and p.get('kind') in {'case','series','family','post','profile','experiment'},'Duplicate catalog route or unknown kind');pages[r]=p;ids.add(p['id'])
    # Historical Foundation schema: registered originals AND derived bytes for raster/font/video/download.
    # This is an identity/rights preflight, not a substitute for validateCatalog or asset-guard.
    byhash={};rights_values={'unknown','restricted','cleared'}
    def index_hash(k,value,rights):
        require(isinstance(k,str) and k and isinstance(value,str) and HEX.fullmatch(value) and rights in rights_values,'Invalid catalog asset identity/rights')
        byhash.setdefault(value,set()).add((k,rights))
    for k,m in db['media'].items():
        require(isinstance(m,dict) and m.get('id')==k and isinstance(m.get('usages'),list) and m['usages'] and isinstance(m.get('sizes'),list) and m['sizes'],'Unexpected raster registry shape')
        rights=m.get('rights');index_hash(k,m.get('sha256'),rights)
        for u in m['usages']:
            require(isinstance(u,dict) and u.get('sha256')==m['sha256'],'Invalid media usage identity')
            index_hash(k,u.get('sha256'),u.get('rights'))
        # Never accept a weaker aggregate when a particular use is restricted.
        derivative_rights='restricted' if rights=='restricted' or any(u['rights']=='restricted' for u in m['usages']) else rights
        for v in m['sizes']:
            require(isinstance(v,dict),'Invalid media derivative');index_hash(k,v.get('sha256'),derivative_rights)
    for group in ('variants','videos','downloads'):
        require(isinstance(db.get(group),list),'Missing registry: '+group)
        registered=set()
        for m in db[group]:
            require(isinstance(m,dict) and isinstance(m.get('id'),str) and m['id'] not in registered,'Invalid/duplicate registered asset');registered.add(m['id']);index_hash(m['id'],m.get('sha256'),m.get('rights'))
            if group!='downloads':index_hash(m['id'],m.get('outputSha256'),m.get('rights'))
    require(isinstance(db.get('shots'),dict),'Missing screenshot reference register')
    software=j(read(root/'content/software.json',MAX_CATALOG));studies=j(read(root/'content/studies.json',MAX_CATALOG))
    require(isinstance(software,dict) and isinstance(studies,dict),'Unknown software/studies source shape')
    routes={};anchors={}
    for base,dirs,files in os.walk(site,followlinks=False):
        base=Path(base)
        for d in dirs:safe(base/d,True)
        if 'index.html' not in files:continue
        rel=base.relative_to(site).as_posix();r=route_from_slug('' if rel=='.' else rel)
        require(len(routes)<5000,'Route limit')
        b=read(base/'index.html',MAX_HTML);routes[r]=digest(b);a=Anchors();a.feed(b.decode('utf-8'));a.close();anchors[r]=a.ids
    require('/' in routes,'Not a static website: root index.html missing')
    require(all(r in routes for r,p in pages.items() if p['kind']!='experiment'),'Catalog routes absent from supplied preview; choose matching private site')
    # Experiments are routed through /lab/ or archived, not through their raw catalog slug.
    target_pages={r:p for r,p in pages.items() if p['kind']!='experiment'}
    for r,p in pages.items():
        if p['kind']=='experiment' and '/lab'+r in routes:target_pages['/lab'+r]=p
    require(git(root,'rev-parse','HEAD')==head and git(root,'rev-parse','--abbrev-ref','HEAD')==branch and not git(root,'status','--porcelain','--untracked-files=normal','--','.'),'Foundation changed during inspection')
    fingerprint=digest(encoded({'head':head,'branch':branch,'catalogSha256':digest(raw),'sources':sources,'routes':dict(sorted(routes.items()))}))
    inv={'format':'shaye-route-inventory','version':1,'reference':'Foundation '+head+' / '+fingerprint,'routes':sorted(routes)}
    require(len(encoded(inv))<=2*1024*1024,'Inventory exceeds browser import limit')
    return {'root':root,'gitroot':gitroot,'catalog':catalog,'site':site,'head':head,'branch':branch,'sources':sources,'inventory':inv,'catalogSha256':digest(raw),'snapshotSha256':fingerprint,'pages':pages,'targetPages':target_pages,'ids':ids,'softwareIds':set(software),'anchors':anchors,'byhash':byhash}

def load_package(path,expected):
    require(isinstance(expected,str) and HEX.fullmatch(expected),'Independently supplied manifest hash required')
    raw=read(path,LIMIT);receipt=verify(io.BytesIO(raw),expected)
    require(receipt['schema']=='shaye-agent-intake/2','Re-export legacy package in Content Desk 2.1')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:data={n:z.read(n) for n in z.namelist()}
    return raw,data,receipt

def plan(s,data,receipt,archive_hash):
    ct=j(data['02_CONTENT.json']);f=ct['fields'];media=j(data['03_MEDIA_MANIFEST.json']);modules=j(data['04_COMPOSITION.json']);review=j(data['05_REVIEW.json']);blocks=[];notes=[]
    c=ct['contract'];inv=s['inventory'];invhash=digest(encoded(inv))
    if c['catalogSource']!='imported' or c['catalogReference']!=inv['reference'] or c['catalogSha256']!=invhash:blocks.append('Routeninventar fehlt, ist veraltet oder passt nicht zum aktuellen Snapshot. Neu importieren und Paket erneut bestätigen.')
    op=f['operation'];typ=f['type'];target=f.get('target','');expected_series='/' + f.get('id','')+'/'
    if op=='new':
        if f['id'] in s['ids'] or (typ=='software' and f['id'] in s['softwareIds']):blocks.append('Inhalts-ID bereits im Katalog bzw. Softwarebestand vorhanden.')
        if typ=='series':
            if target and target!=expected_series:blocks.append('Foto-Intake-Vertrag: Zielroute muss /<id>/ sein.')
            target=expected_series
        if not target:blocks.append('Konkrete neue Zielroute im Entwurf festlegen und exportieren.')
        else:
            if not re.fullmatch(r'/(?:[a-z0-9][a-z0-9-]*/)+',target):blocks.append('Neue Zielroute muss kanonisch und nicht die Startseite sein.')
            if target in s['anchors'] or target in s['pages']:blocks.append('Neue Zielroute bereits vorhanden.')
    else:
        base,sep,frag=target.partition('#')
        if base not in s['anchors']:blocks.append('Bestehende Zielroute nicht in privater Vorschau vorhanden.')
        elif sep and (not frag or s['anchors'][base].get(unquote(frag),0)!=1):blocks.append('Sprungziel fehlt oder ist nicht eindeutig.')
        if f.get('id'):
            matched=s['targetPages'].get(base,{}).get('id')==f['id'] or (typ=='software' and base=='/projects/'+f['id']+'/' and f['id'] in s['softwareIds'])
            if not matched:blocks.append('Angegebene ID passt nicht zur Zielroute.')
    mapping=[];seen=set()
    for m in media:
        matches=s['byhash'].get(m['sha256'],[]);duplicate=m['sha256'] in seen;seen.add(m['sha256'])
        if any(rights=='restricted' for _,rights in matches):blocks.append(m['id']+': bekannte eingeschränkte Datei im Katalog; kein automatischer Import.')
        if matches:notes.append(m['id']+': bestehende Medienidentität; Nutzung und Metadaten gesondert prüfen.')
        if duplicate:notes.append(m['id']+': Byte-Dublette innerhalb des Pakets; Auswahl vor Übernahme klären.')
        mapping.append({**m,'existingIds':sorted({k for k,_ in matches}),'duplicateInPackage':duplicate})
    photo=typ=='series' and op=='new' and bool(media) and all(m['kind']=='image' and m['path'].rsplit('.',1)[-1] in PHOTO_EXT and m['alt'].strip() and m['caption'].strip() for m in media) and not any(m['duplicateInPackage'] or m['existingIds'] for m in mapping)
    if typ=='series' and op=='new' and not photo:notes.append('Direkte Foto-Staging-Voraussetzungen nicht erfüllt; manuelle Prüfung erforderlich.')
    notes+=['RC1-Feldvertrag bleibt historisch. Native Schema- und Komponentenprüfung steht aus. Foto-Staging-Eignung ist eine Vorprüfung; Bilddecoder und private Rechtegrundlagen werden erst beim Staging geprüft.','Private Vorschau und Katalog wurden als lokale Eingaben geprüft, nicht aus diesem HEAD gebaut.','Keine Rechtsfreigabe. Kein Schreibzugriff auf Foundation, Studio oder Website.','Alle ausgewählten Inhalte, Module und Hinweise bleiben im Originalpaket; die Foto-Abbildung übernimmt nur die native series.json-Teilmenge.']
    return {'schema':SCHEMA,'release':'HOLD','status':'BLOCKED' if blocks else 'READY_FOR_PRIVATE_REVIEW','nativeContractStatus':'UNVERIFIED','nativePreviewStatus':'UNVERIFIED','manifestSha256':receipt['manifestSha256'],'archiveSha256':archive_hash,'foundationHead':s['head'],'foundationBranch':s['branch'],'intakeContract':c,'recipient':ct['recipient'],'snapshotSha256':s['snapshotSha256'],'catalogSha256':s['catalogSha256'],'inventorySha256':invhash,'sourceSha256':s['sources'],'type':typ,'operation':op,'target':target,'fields':f,'media':mapping,'modules':modules,'review':review,'conditions':review['conditions'],'photoStagingAvailable':photo and not blocks,'blockers':blocks,'notes':notes}

def report(p):
    rows=''.join('<li>'+escape(x)+'</li>' for x in p['blockers']+p['notes'])
    return ('<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'"><title>Privater Intake-Vorschlag · HOLD</title><style>body{font:16px/1.5 system-ui;background:#19191b;color:#eee;margin:clamp(16px,5vw,64px);max-width:960px}h1{font-size:clamp(24px,4vw,48px)}strong{color:#e6c94b}pre{white-space:pre-wrap;overflow-wrap:anywhere;border:1px solid #555;padding:16px}li{margin:8px 0}</style><main><p><strong>PRIVATE · HOLD · '+escape(p['status'])+'</strong></p><h1>'+escape(p['fields']['title'])+'</h1><p>Änderungsvorschlag – keine gerenderte SHAYE.DE-Seite.</p><p>Ziel: '+escape(p['target'] or 'offen')+'</p><ul>'+rows+'</ul><h2>Plan SHA-256</h2><pre>'+digest(encoded(p))+'</pre><h2>Vollständiger Plan</h2><pre>'+escape(encoded(p).decode())+'</pre></main></html>').encode()

def output_dir(dest,s,entries):
    dest=Path(os.path.abspath(dest));parent=safe(dest.parent,True)
    for r in (s['gitroot'],s['site']):require(not within(dest,r),'Output must be outside repository and preview')
    require(not dest.exists() and not dest.is_symlink(),'Output already exists; choose a fresh directory')
    with tempfile.TemporaryDirectory(prefix='.shaye-stage-',dir=parent) as tmp:
        stage=Path(tmp)/'candidate';stage.mkdir(mode=0o700)
        for name,b in entries.items():
            require(re.fullmatch(r'(?:[a-zA-Z0-9_.-]+/)*[a-zA-Z0-9_.-]+',name) and all(x not in {'.','..'} for x in name.split('/')),'Unsafe output path')
            p=stage/name;p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
            require(p.read_bytes()==b,'Output byte mismatch')
        require(not dest.exists() and not dest.is_symlink(),'Output already exists')
        stage.rename(dest)
    return dest

def photo_entries(p,data,rights):
    require(p['photoStagingAvailable'],'Photo staging not available; review blockers and notes')
    from PIL import Image
    import warnings
    f=p['fields'];media=j(data['03_MEDIA_MANIFEST.json'])
    require(isinstance(rights,dict) and set(rights)=={m['id'] for m in media} and all(isinstance(v,str) and v.strip() and len(v)<=4000 for v in rights.values()),'Explicit private rights basis for every selected photo required')
    entries={};photos=[]
    for m in media:
        name=m['path'].split('/')[-1];raw=data[m['path']];ext=name.rsplit('.',1)[-1]
        with warnings.catch_warnings():
            warnings.simplefilter('error',Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as im:
                require(im.format=={'jpg':'JPEG','jpeg':'JPEG','png':'PNG','webp':'WEBP'}[ext] and im.mode in ('RGB','RGBA','L') and not im.info.get('icc_profile') and not getattr(im,'is_animated',False) and im.width*im.height<=40_000_000,'Unsupported photo workcopy: '+name)
                im.verify()
            with Image.open(io.BytesIO(raw)) as im:im.load()
        entries['inbox/'+name]=raw;photos.append({'file':name,'alt':m['alt'],'caption':m['caption'],'rightsBasis':rights[m['id']],'selected':True})
    spec={'id':f['id'],'title':f['title'],'summary':f['summary'],'tags':[t.strip() for t in f.get('tags','').split(',') if t.strip()],'photos':photos}
    entries['inbox/series.json']=encoded(spec)
    return entries

def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    for name in ('inventory','plan','prepare-photo'):
        a=sub.add_parser(name);a.add_argument('--foundation',type=Path,required=True);a.add_argument('--catalog',type=Path,required=True);a.add_argument('--site',type=Path,required=True)
        if name!='inventory':
            a.add_argument('--package',type=Path,required=True);a.add_argument('--manifest-sha256',required=True);a.add_argument('--out',type=Path,required=True)
        if name=='prepare-photo':a.add_argument('--plan-sha256',required=True);a.add_argument('--rights',type=Path,required=True);a.add_argument('--rights-sha256',required=True);a.add_argument('--confirm-private-storage',action='store_true',required=True)
    a=parser.parse_args();s=snapshot(a.foundation,a.catalog,a.site)
    if a.command=='inventory':sys.stdout.buffer.write(encoded(s['inventory']));return 0
    raw,data,receipt=load_package(a.package,a.manifest_sha256);p=plan(s,data,receipt,digest(raw));entries={'PLAN.json':encoded(p),'PREVIEW.html':report(p)}
    if a.command=='prepare-photo':
        require(a.plan_sha256==digest(encoded(p)),'Plan changed; generate and review a new plan')
        rights_raw=read(a.rights,8*1024*1024);require(digest(rights_raw)==a.rights_sha256,'Private rights file changed; review and confirm again');rights=j(rights_raw);entries.update(photo_entries(p,data,rights));entries['STAGING-RECEIPT.json']=encoded({'schema':'shaye-photo-staging/1','release':'HOLD','planSha256':digest(encoded(p)),'rightsSha256':digest(rights_raw),'seriesSha256':digest(entries['inbox/series.json']),'nativeImport':'UNVERIFIED'});entries['HANDOVER.txt']=('PRIVATE / HOLD\nOnly inbox/ is intended as a proposed private photo batch. Review the current native intake contract and private storage permissions. Copy manually to a fresh .local/inbox/<batch>/ only after approval. Never copy PLAN or private rights to public paths. Native import/build/Studio validation not performed. Keep original intake ZIP separately.\n').encode()
    # Recheck source snapshot before committing any output. No writes in checkout.
    require(snapshot(a.foundation,a.catalog,a.site)['snapshotSha256']==s['snapshotSha256'],'Snapshot changed during preparation')
    entries['SHA256SUMS.txt']=''.join(digest(b)+'  '+n+'\n' for n,b in sorted(entries.items())).encode()
    out=output_dir(a.out,s,entries);print(json.dumps({'status':p['status'],'release':'HOLD','planSha256':digest(encoded(p)),'output':str(out),'photoStaged':a.command=='prepare-photo'},ensure_ascii=False))
    return 2 if p['blockers'] else 0

if __name__=='__main__':
    try:sys.exit(main())
    except Exception as e:print('FAIL:',e,file=sys.stderr);sys.exit(1)
