#!/usr/bin/env python3
"""Private PA1 review preparation; no writes to website repo or existing archive."""
import argparse, hashlib, re, shutil, tempfile, zipfile
from pathlib import Path, PurePosixPath

EXPECTED='e0a725fcc52f1a81f1a38d3bfb41718422067f2ab17249f56285b3bb6a4521da'
HELPER='SHAYE-Entscheidung-R4.html'
BASE=Path(__file__).resolve().parent
HELPER_SHA256='d34ddb82f914b8d154a47b23f030f0636b39b430481e77cc18f448857bcdab57'
INCOMPLETE='.shaye-installation-unvollstaendig'

def require(ok,message):
    if not ok: raise ValueError(message)

def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def safe_name(name):
    p=PurePosixPath(name)
    require(not p.is_absolute() and '\\' not in name and all(x not in ('','.','..') for x in name.split('/')) and not re.search(r'[\x00-\x1f]',name),f'Unsicherer Pfad: {name}')
    return p

def inspect(z):
    entries=z.infolist(); names=[i.filename for i in entries]
    require(len(names)==len(set(names)), 'Doppelte ZIP-Pfade')
    require(len({n.casefold() for n in names})==len(names),'Case-insensitive Pfadkollision')
    for i in entries:
        safe_name(i.filename)
        require(not i.is_dir() and (i.external_attr>>16 & 0o170000) in (0,0o100000),'Unerwarteter Dateityp')
    manifest={}
    for line in z.read('SHA256SUMS.txt').decode('utf-8').splitlines():
        digest,name=line.split('  ',1); safe_name(name)
        require(re.fullmatch('[a-f0-9]{64}',digest) and name not in manifest, 'Ungültiges Manifest')
        manifest[name]=digest
    require(set(names)==set(manifest)|{'SHA256SUMS.txt'},'Manifestabdeckung fehlerhaft')
    for name,digest in manifest.items():
        with z.open(name) as f: actual=hashlib.file_digest(f,'sha256').hexdigest()
        require(actual==digest,'Hashabweichung: '+name)
    return manifest

def prepare(archive,dest):
    archive=archive.resolve(strict=True); dest=dest.expanduser().absolute()
    require(sha(archive)==EXPECTED,'Falscher PA1-Archivhash – keine Änderung vorgenommen')
    require(not dest.exists() and not dest.is_symlink(),'Ziel existiert bereits – nichts wird überschrieben')
    require(dest.parent.is_dir(),'Ziel-Elternordner fehlt')
    require(not any((p/'.git').exists() for p in (dest.parent.resolve(),*dest.parent.resolve().parents)),'Ziel liegt innerhalb eines Git-Arbeitsverzeichnisses')
    require((BASE/HELPER).is_file(),'Entscheidungshilfe fehlt im Paket')
    require(sha(BASE/HELPER)==HELPER_SHA256,'Entscheidungshilfe stimmt nicht mit R4-Referenz überein')
    with zipfile.ZipFile(archive) as z:
        manifest=inspect(z)
        need=sum(i.file_size for i in z.infolist())+(BASE/HELPER).stat().st_size
        require(shutil.disk_usage(dest.parent).free>need+100*1024*1024,'Zu wenig freier Speicher')
        # Unique staging directory; never overwrite existing target; remove only own temporary files on failure.
        with tempfile.TemporaryDirectory(prefix='.shaye-prepare-',dir=dest.parent) as tmp:
            stage=Path(tmp)/'review'; stage.mkdir(mode=0o700)
            for i in z.infolist():
                target=stage/safe_name(i.filename); target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(i) as src,target.open('xb') as dst: shutil.copyfileobj(src,dst)
            for n,h in manifest.items(): require(sha(stage/n)==h,'Extraktionsfehler: '+n)
            shutil.copyfile(BASE/HELPER,stage/HELPER)
            require(sha(stage/HELPER)==HELPER_SHA256,'Kopierfehler Entscheidungshilfe')
            # Exclusive target creation, not atomic whole-directory publication.
            # Mark incomplete before moving anything; entrypoint is moved last.
            dest.mkdir(mode=0o700)
            marker=dest/INCOMPLETE
            with marker.open('x',encoding='utf-8') as f: f.write('Nicht zur Abnahme verwenden. Installation nicht abgeschlossen.\n')
            try:
                for child in stage.iterdir():
                    if child.name!=HELPER: child.rename(dest/child.name)
                (stage/HELPER).rename(dest/HELPER)
                for n,h in manifest.items(): require(sha(dest/n)==h,'Zieldatei fehlerhaft: '+n)
                require(sha(dest/HELPER)==HELPER_SHA256,'Zielhilfe fehlerhaft')
                marker.unlink()
            except (OSError,ValueError) as e:
                raise ValueError(f'Installation unvollständig; Ziel nicht verwenden: {dest}. Vorhandene Dateien bleiben erhalten. {e}') from e
    return {'original_manifest':len(manifest),'helper_sha256':sha(dest/HELPER),'entrypoint':str(dest/HELPER)}

if __name__=='__main__':
    import json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    try: print(json.dumps(prepare(a.archive,a.output),ensure_ascii=False,indent=2))
    except (OSError,ValueError,zipfile.BadZipFile) as e: p.exit(2,f'BLOCKED: {e}\n')
