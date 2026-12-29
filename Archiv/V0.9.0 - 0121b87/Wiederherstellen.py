"""Private SHAYE-Arbeitskopie in einem neuen lokalen Verzeichnis anlegen."""
import sys, subprocess, hashlib, json, zipfile, os
from pathlib import Path
base=Path(__file__).resolve().parent
os.umask(0o077)
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
check(len(sys.argv)==2,'Bitte einen neuen lokalen Zielordner angeben.')
dest=Path(sys.argv[1]).expanduser().resolve()
check(not dest.exists() and not dest.is_relative_to(base),'Neues Ziel ausserhalb der Ablage erforderlich.')
check(not any(k in os.environ for k in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_COMMON_DIR')),'Git-Umgebungsvariablen entfernen.')
for line in (base/'SHA256SUMS.txt').read_text().splitlines():
    digest,name=line.split('  ',1)
    check(Path(name).name==name and sha(base/name)==digest,'Pruefsumme falsch: '+name)
m=json.loads((base/'Stand.json').read_bytes())
def git(*args):
    return subprocess.check_output(['git',*args],cwd=dest,text=True).strip()
def path(k):
    parts=k.split('/')
    check(all(v not in ('','.','..') and v.lower()!='.git' and ':' not in v and '\\' not in v for v in parts),'Pfad ungueltig')
    p=dest.joinpath(*parts)
    check(p.resolve().is_relative_to(dest),'Ziel ungueltig')
    return p
with zipfile.ZipFile(base/'SHAYE-Privat.zip') as z:
    check(sorted(z.namelist())==sorted(m['files']),'Dateiliste abweichend')
    dest.mkdir(parents=True)
    git('init','--object-format=sha256','-b','development')
    git('config','core.autocrlf','false')
    for d in m['dirs']:path(d).mkdir(parents=True,exist_ok=True)
    for k,h in m['files'].items():
        p=path(k) if k!='entwicklung.bundle' else dest/'.git/entwicklung.bundle'
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(z.read(k))
        check(sha(p)==h,'Dateifehler: '+k)
    print(len(m['files']),'Dateien geprueft.')
git('fetch','--no-tags','.git/entwicklung.bundle','refs/heads/development')
check(git('rev-parse','FETCH_HEAD')==m['head'],'Falscher Commit')
git('update-ref','HEAD',m['head'])
git('read-tree','HEAD')
for entry in git('ls-files','--stage','-z').strip('\0').split('\0'):
    mode,k=entry.split('\t',1)
    if mode.startswith('100755 ') and os.name!='nt':path(k).chmod(0o700)
with (dest/'.git/info/exclude').open('a',encoding='utf-8') as f: f.write('\nfixture/\n')
git('fsck','--full')
check(not git('status','--porcelain') and not git('remote'),'Git-Stand pruefen')
path('.local/source').write_text('.local/register\n',encoding='utf-8')
print('OK',dest,'development',m['head'],'HOLD')
