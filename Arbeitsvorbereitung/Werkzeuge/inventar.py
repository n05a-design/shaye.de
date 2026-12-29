#!/usr/bin/env python3
"""Read-only inventory of a selected legacy root. Writes JSONL outside that root.
No content printed; no symlink traversal; skips protected/sensitive paths by name.
This is an inventory helper, NOT a secret scanner or full rights qualification.
"""
import argparse, hashlib, json, os, stat, sys
from pathlib import Path

SKIP = {'.git','node_modules','.astro','dist','listing-tool','listing-desk','job-profil','musik-scanner','music-deals-scanner','wordpress','dev','mail','ssl','private','backups','arbeitsvorbereitung'}
SENSITIVE_EXT={'.pem','.key','.p12','.pfx','.sqlite','.db','.sql'}

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--exclude',action='append',default=[],help='Additional directory basename (case-insensitive)')
    a=p.parse_args(); root=a.root.resolve(strict=True); out=a.out.resolve()
    if not root.is_dir(): p.error('root must be a directory')
    if out==root or root in out.parents: p.error('output must be outside input root')
    if out.exists(): p.error('output exists; choose a fresh report filename')
    skip=SKIP|{x.casefold() for x in a.exclude}; out.parent.mkdir(parents=True,exist_ok=True)
    counts={'hashed':0,'skipped':0,'error':0}; seen={}
    with out.open('x',encoding='utf-8') as f:
        def emit(rec): f.write(json.dumps(rec,ensure_ascii=False)+'\n')
        def onerror(exc):
            counts['error']+=1; emit({'path':str(Path(exc.filename).relative_to(root)) if exc.filename else None,'status':'error','reason':type(exc).__name__})
        for directory, dirs, names in os.walk(root,topdown=True,followlinks=False,onerror=onerror):
            d=Path(directory); dirs.sort(); names.sort()
            for name in dirs[:]:
                item=d/name
                if name.casefold() in skip or item.is_symlink():
                    dirs.remove(name); counts['skipped']+=1; emit({'path':item.relative_to(root).as_posix(),'status':'skipped','reason':'protected/ignored directory or symlink'})
            for name in names:
                item=d/name; rel=item.relative_to(root).as_posix(); low=name.casefold()
                if item.is_symlink() or low.startswith('.env') or item.suffix.casefold() in SENSITIVE_EXT or low in {'credentials.json','secrets.json','config.private.php','id_rsa','id_ed25519'}:
                    counts['skipped']+=1; emit({'path':rel,'status':'skipped','reason':'sensitive name or symlink'}); continue
                try:
                    st=item.stat(follow_symlinks=False)
                    if not stat.S_ISREG(st.st_mode):
                        counts['skipped']+=1; emit({'path':rel,'status':'skipped','reason':'non-regular file'}); continue
                    digest=sha(item); duplicate=seen.setdefault(digest,rel); counts['hashed']+=1
                    emit({'path':rel,'status':'hashed','bytes':st.st_size,'sha256':digest,'suffix':item.suffix.casefold(),'duplicate_of':duplicate if duplicate!=rel else None,'publication':'review'})
                except OSError as exc:
                    counts['error']+=1; emit({'path':rel,'status':'error','reason':type(exc).__name__})
    print(json.dumps(counts)); return 1 if counts['error'] else 0

if __name__=='__main__': sys.exit(main())
