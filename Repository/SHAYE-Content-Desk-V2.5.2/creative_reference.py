#!/usr/bin/env python3
"""Read an explicitly selected clean Git tree. Export allowlisted literal color tokens only."""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path

def extract(css):
    # Fail closed on ambiguous declarations, selectors, or non-literal colors.
    css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
    themes={}
    for theme,pattern in [('dark',r'(?m)^\s*:root\s*\{([^{}]*)\}'),('light',r'(?m)^\s*:root\[data-theme=["\']light["\']\]\s*\{([^{}]*)\}')]:
        blocks=re.findall(pattern,css)
        if len(blocks)!=1: raise ValueError(f'Expected exactly one {theme} root block')
        tokens={}
        for k in ('paper','surface','ink','accent'):
            vals=re.findall(r'(?<![\w-])--'+k+r'\s*:\s*([^;{}]+)\s*;',blocks[0])
            if len(vals)!=1 or not re.fullmatch(r'#[0-9a-fA-F]{6}',vals[0].strip()): raise ValueError(f'Not a unique literal token: {theme}/{k}')
            tokens[k]=vals[0].strip().lower()
        themes[theme]=tokens
    return themes

def capture(repo):
    repo=Path(repo).resolve(strict=True)
    def git(*args): return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.PIPE)
    if Path(os.fsdecode(git('rev-parse','--show-toplevel')).strip()).resolve()!=repo: raise ValueError('Select the actual Git root')
    def clean():
        if git('status','--porcelain=v1','--untracked-files=all'): raise ValueError('Git worktree is not clean')
    clean();head=git('rev-parse','HEAD').decode().strip()
    if not re.fullmatch(r'(?:[a-f0-9]{40}|[a-f0-9]{64})',head): raise ValueError('Unexpected commit format')
    files=git('ls-tree','-r','--name-only','-z',head).decode().split('\0')
    sources=[p for p in ('src/styles/system.css','foundation/src/styles/system.css') if p in files]
    if len(sources)!=1: raise ValueError('No unique supported system.css in selected Git tree')
    source=sources[0];data=git('show',head+':'+source)
    if len(data)>1024*1024: raise ValueError('CSS exceeds 1 MiB')
    prefix=source.removesuffix('styles/system.css')+'components/'
    names=sorted(p[len(prefix):] for p in files if p.startswith(prefix) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,79}\.astro',p[len(prefix):]))
    if not names or len(names)>100: raise ValueError('No supported component inventory')
    payload={'format':'shaye-creative-reference/1','head':head,'source':source,'sourceSha256':hashlib.sha256(data).hexdigest(),'themes':extract(data.decode('utf-8')),'components':names}
    clean()
    if git('rev-parse','HEAD').decode().strip()!=head: raise ValueError('HEAD changed during capture')
    return payload

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('repository',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    try:
        repo=a.repository.resolve(strict=True);out=a.output.resolve();
        if out.is_relative_to(repo): raise ValueError('Output must be outside the source Git repository')
        payload=json.dumps(capture(repo),ensure_ascii=True,sort_keys=True,separators=(',',':'))
        result=json.dumps({'payload':payload,'sha256':hashlib.sha256(payload.encode()).hexdigest()},indent=2)+'\n'
        # Exclusive destination; failure cannot replace an existing file.
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            staged=Path(tmp)/'reference.json';staged.write_text(result,encoding='utf-8');os.link(staged,out)
        print('PASS: private color-token reference written; no website changes; HOLD')
    except (OSError,ValueError,subprocess.CalledProcessError) as e: print('BLOCKED:',e,file=sys.stderr);return 2
    return 0
if __name__=='__main__': raise SystemExit(main())
