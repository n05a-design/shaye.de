#!/usr/bin/env python3
"""Read-only committed Git-tree audit. No network, execution of website code, or secret-value output.
Reports outside repository; protected paths metadata only. Not a complete secret or rights scan.
"""
import argparse, collections, hashlib, json, os, posixpath, re, subprocess, sys
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, unquote

EXCLUDED={'store','misa','wordpress','auktionshaus','listing-tool','listing-desk','job-profil','musik-scanner','music-deals-scanner','ssl','private','backups','.git','node_modules','dev','mail'}
SENSITIVE={'wp-config.php','configuration.php','credentials.json','secrets.json','config.private.php','id_rsa','id_ed25519','.htpasswd'}
SENSITIVE_EXT={'.pem','.key','.pfx','.p12','.sqlite','.db','.sql'}

def git(root,*args):
    return subprocess.check_output(['git','-C',str(root),*args], stderr=subprocess.DEVNULL)

def tree(root,ref):
    result={}
    for rec in git(root,'ls-tree','-r','-z','--full-tree',ref).split(b'\0'):
        if not rec: continue
        meta,name=rec.split(b'\t',1); mode,kind,oid=meta.decode('ascii').split(); path=os.fsdecode(name)
        result[path]=(mode,kind,oid)
    return result

def protected(rel):
    p=PurePosixPath(rel); parts=[x.casefold() for x in p.parts]
    return any(x in EXCLUDED for x in parts[:-1]) or parts[-1] in SENSITIVE or parts[-1].startswith('.env') or p.suffix.casefold() in SENSITIVE_EXT

class Markup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.tags=collections.Counter(); self.ids=collections.Counter(); self.refs=[]; self.missing_alt=0; self.lang=False; self.canonical=False; self.viewport=False; self.base=False
    def handle_starttag(self,tag,attrs):
        d=dict(attrs); self.tags[tag]+=1
        if d.get('id'): self.ids[d['id']]+=1
        if tag=='html' and d.get('lang'): self.lang=True
        if tag=='link' and 'canonical' in (d.get('rel') or '').lower().split(): self.canonical=True
        if tag=='meta' and (d.get('name') or '').lower()=='viewport': self.viewport=True
        if tag=='base' and d.get('href'): self.base=True
        if tag=='img' and 'alt' not in d: self.missing_alt+=1
        if tag in {'a','img','script','link','iframe','source','video','audio','object','embed','input','track'}:
            for k in ('href','src','poster','data'):
                if d.get(k): self.refs.append(d[k])
    handle_startendtag=handle_starttag

def ref_stats(refs,rel,root_prefix,files,dirs,base=False):
    counts=collections.Counter()
    for raw in refs:
        raw=raw.strip()
        if not raw or raw.startswith('#'): continue
        try: u=urlsplit(raw)
        except ValueError: counts['invalid']+=1; continue
        if u.scheme or u.netloc: counts['external_or_scheme']+=1; continue
        if not u.path: continue
        if base and not u.path.startswith('/'): counts['base_dependent']+=1; continue
        path=unquote(u.path)
        target=posixpath.normpath(posixpath.join(root_prefix,path.lstrip('/')) if path.startswith('/') else posixpath.join(posixpath.dirname(rel),path))
        if target.startswith('../') or (root_prefix and not (target==root_prefix or target.startswith(root_prefix+'/'))): counts['outside_candidate']+=1; continue
        if target in files or target+'/index.html' in files: counts['resolved_file']+=1
        elif target in dirs: counts['directory_only']+=1
        else: counts['unresolved']+=1
    return dict(counts)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--repo',required=True,type=Path); p.add_argument('--out',required=True,type=Path); p.add_argument('--ref',default='HEAD'); p.add_argument('--prefix',default='2026-12-25'); p.add_argument('--baseline'); a=p.parse_args()
    root=Path(os.fsdecode(git(a.repo.resolve(strict=True),'rev-parse','--show-toplevel')).strip()).resolve(); out=a.out.resolve()
    if out==root or root in out.parents: p.error('report must be outside repository')
    if out.exists(): p.error('report already exists')
    prefix=a.prefix.strip('/')
    if any(x in {'.','..'} for x in prefix.split('/')): p.error('invalid prefix')
    head=git(root,'rev-parse','--verify',a.ref+'^{commit}').decode().strip(); fmt=git(root,'rev-parse','--show-object-format').decode().strip(); files=tree(root,head)
    dirs={str(d) for n in files for d in PurePosixPath(n).parents if str(d)!='.'}; groups=collections.defaultdict(list); excluded=0; sensitive=0; nonregular=0
    for path,(mode,kind,oid) in sorted(files.items()):
        if prefix and not path.startswith(prefix+'/'): continue
        rel=path[len(prefix)+1:] if prefix else path
        if protected(rel): excluded+=1; continue
        if mode not in {'100644','100755'} or kind!='blob': nonregular+=1; continue
        if PurePosixPath(path).suffix.lower() in {'.html','.css','.js','.webmanifest','.xml'}: groups[oid].append(path)
    for path in files:
        if PurePosixPath(path).name.casefold() in SENSITIVE or PurePosixPath(path).suffix.casefold() in SENSITIVE_EXT or PurePosixPath(path).name.casefold().startswith('.env'): sensitive+=1
    report={'head':head,'object_format':fmt,'prefix':prefix,'tracked_paths':len(files),'excluded_candidate_paths':excluded,'nonregular_candidate_paths':nonregular,'sensitive_name_candidates_metadata_only':sensitive,'unique_text_candidates':len(groups),'variants':[],'errors':[],'limitations':['No working-tree/untracked scan; no protected file content, archives, binaries or credentials scanned.','No browser, HTTP, JavaScript execution, CSS cascade, srcset or complete dynamic reference scan.','Default exclusions include dev and mail; intentionally narrower than remote candidate scope.','Directory-only resolutions need hosting confirmation; not a security or release qualification.']}
    if a.baseline:
        old=tree(root,git(root,'rev-parse','--verify',a.baseline+'^{commit}').decode().strip()); report['delta']={'added':len(files.keys()-old.keys()),'removed':len(old.keys()-files.keys()),'changed':sum(files[k]!=old[k] for k in files.keys()&old.keys())}
    for oid,paths in sorted(groups.items()):
        ext=PurePosixPath(paths[0]).suffix.lower(); item={'blob':oid,'extension':ext,'copies':len(paths),'paths':paths}
        try:
            data=git(root,'cat-file','blob',oid); h=hashlib.new(fmt); h.update(f'blob {len(data)}\0'.encode()); h.update(data)
            if h.hexdigest()!=oid: raise ValueError('blob verification failed')
            s=data.decode('utf-8-sig',errors='strict'); item['bytes']=len(data)
            if ext=='.html':
                m=Markup(); m.feed(s); m.close(); item.update({'h1':m.tags['h1'],'main':m.tags['main'],'lang':m.lang,'canonical':m.canonical,'viewport':m.viewport,'duplicate_id_occurrences':sum(v-1 for v in m.ids.values()),'missing_alt_attributes':m.missing_alt,'fullpage_reference':bool(re.search(r'fullpage\.js',s,re.I)),'service_worker_register':bool(re.search(r'serviceWorker\s*\.\s*register',s)),'reference_counts':{path:ref_stats(m.refs,path,prefix,files,dirs,m.base) for path in paths}})
            elif ext=='.css': item.update({'media':len(re.findall(r'@media\b',s,re.I)),'absolute':len(re.findall(r'position\s*:\s*absolute\b',s,re.I)),'important':len(re.findall(r'!important\b',s,re.I)),'reduced_motion':bool(re.search(r'prefers-reduced-motion',s,re.I)),'user_select_none':bool(re.search(r'user-select\s*:\s*none',s,re.I))})
            elif ext=='.webmanifest': json.loads(s); item['json_parse']='PASS'
            report['variants'].append(item)
        except (ValueError,UnicodeError,OSError,subprocess.CalledProcessError) as e: report['errors'].append({'blob':oid,'type':type(e).__name__})
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=True,indent=2); f.write('\n')
    print(json.dumps({'head':head,'variants':len(report['variants']),'errors':len(report['errors']),'status':'PARTIAL_STATIC_AUDIT' if not report['errors'] else 'FAIL'}))
    return int(bool(report['errors']))

if __name__=='__main__': sys.exit(main())
