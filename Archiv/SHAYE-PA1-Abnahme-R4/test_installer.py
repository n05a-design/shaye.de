#!/usr/bin/env python3
"""Runs isolated installer regression tests; never touches existing review folders."""
import argparse, hashlib, json, tempfile, zipfile
from pathlib import Path
from unittest.mock import patch
import prepare_review as mod


def require(ok,message):
    if not ok: raise AssertionError(message)

def reject(action, expected):
    try: action()
    except (ValueError,OSError) as exc:
        require(expected in str(exc),f'Unexpected error: {exc}')
    else: raise AssertionError('Expected rejection: '+expected)

def run(archive):
    results=[]
    def passed(name): results.append(name); print('PASS',name)
    before=mod.sha(archive)
    with tempfile.TemporaryDirectory(prefix='shaye-r4-test-') as tmp:
        root=Path(tmp); target=root/'complete'; evidence=mod.prepare(archive,target)
        require(evidence['original_manifest']==965 and not (target/mod.INCOMPLETE).exists(),'Completeness')
        require(mod.sha(target/mod.HELPER)==mod.HELPER_SHA256,'Helper hash')
        html=(target/mod.HELPER).read_text(); pictures=json.loads(html.split('const PICTURES=',1)[1].split(';\n',1)[0])
        require(len(pictures)==632 and len({v['file'] for v in pictures.values()})==632,'Image count')
        for v in pictures.values(): require(mod.sha(target/v['file'])==v['sha256'],'Image hash '+v['file'])
        require(len(list((target/'Details').glob('*.webp')))==8,'Detail pictures')
        passed('Vollinstallation: 965 Originalhashes, 632 Bildpfade, 8 Detailbilder')
        reject(lambda:mod.prepare(archive,target),'Ziel existiert'); passed('Bestehendes Ziel bleibt geschützt')
        wrong=root/'wrong.zip';wrong.write_bytes(b'wrong');reject(lambda:mod.prepare(wrong,root/'wrong-target'),'Falscher PA1-Archivhash');require(not (root/'wrong-target').exists(),'Wrong created destination');passed('Falsches Archiv abgewiesen')
        bad=root/'bad-helper';bad.mkdir();(bad/mod.HELPER).write_text('corrupt')
        with patch.object(mod,'BASE',bad): reject(lambda:mod.prepare(archive,root/'bad-target'),'R4-Referenz')
        require(not (root/'bad-target').exists(),'Bad helper created destination');passed('Geänderte HTML-Hilfe abgewiesen')
        git=root/'repo';git.mkdir();(git/'.git').mkdir();reject(lambda:mod.prepare(archive,git/'target'),'Git-Arbeitsverzeichnisses');passed('Git-Ziel abgewiesen')
        broken=root/'interrupted'; original_rename=Path.rename; calls=0
        def fail_rename(self,new):
            nonlocal calls
            calls+=1
            if calls==2: raise OSError('synthetischer Transferabbruch')
            return original_rename(self,new)
        with patch.object(Path,'rename',fail_rename): reject(lambda:mod.prepare(archive,broken),'Installation unvollständig')
        require((broken/mod.INCOMPLETE).is_file() and not (broken/mod.HELPER).exists(),'Incomplete target not marked')
        reject(lambda:mod.prepare(archive,broken),'Ziel existiert');passed('Transferfehler markiert, keine scheinbar vollständige Hilfe, kein Überschreiben')
        require(mod.sha(archive)==before,'Original archive changed');passed('Originalarchiv unverändert')
    return results

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);a=p.parse_args();print(json.dumps({'status':'PASS','tests':run(a.archive.resolve())},ensure_ascii=False,indent=2))
