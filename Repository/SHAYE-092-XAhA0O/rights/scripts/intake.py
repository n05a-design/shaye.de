"""Private, additive Studio basis. No writes into originals, active content or revisions."""
import html, importlib, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image
from io import BytesIO
from projection09 import sha, need
from synthetic10 import ROOT, digest

adapter = importlib.import_module("import")


def checked(p, folder=False):
    need(not p.is_symlink() and not p.is_junction() and p.resolve()==p.absolute() and
         (p.is_dir() if folder else p.is_file() and p.stat().st_nlink==1), "unsafe path")
    return p


def check_model(root):
    subprocess.run(["node","--input-type=module","-e", """
      import {sources,model} from './studio/domain.mjs';
      import {validatePrivateAssets,verifyAssetHashes} from './scripts/asset-guard.mjs';
      const root=process.argv[1];
      const s=sources(false,'0'.repeat(64));
      const read=await import('./studio/boundary.mjs');
      const {files}=await import('./studio/domain.mjs');
      const load=()=>({catalog:read.read(root+'/catalog.json'),
        ...Object.fromEntries(files.map(k=>[k,read.read(root+'/content/'+k+'.json')]))});
      const m=model({...s,load});
      m.apply(m.initial);
      const db=load().catalog;
      validatePrivateAssets(db,root+'/public');
      verifyAssetHashes(db,root+'/public');
    """,str(root)],check=True,cwd=ROOT)


def identity(root):
    hashes = {}
    for p in root.rglob("*"):
        checked(p, p.is_dir())
        if p.is_file():
            hashes[p.relative_to(root).as_posix()] = digest(p.read_bytes())
    return sha(hashes)


def intake(batch, fixture=False, previous="", *, test_root=None):
    need(test_root is None or fixture, "fixture only")
    local=checked(test_root if test_root is not None else ROOT/".local",True)
    need(re.fullmatch("[a-z][a-z0-9-]{0,40}",batch),"batch")
    src=checked(checked(local/"inbox",True)/batch,True)
    spec=json.loads(checked(src/"series.json").read_bytes())
    sid=spec["id"]
    need(re.fullmatch("[a-z][a-z0-9-]{0,40}",sid),"id")
    base=ROOT/"fixture" if fixture else local
    if previous:
        need(re.fullmatch("[a-f0-9]{64}",previous),"base")
        base=checked(local/("intake-"+previous),True)
        need(identity(base)==previous,"previous intake changed")
    db=json.loads(checked(base/"catalog.json").read_bytes())
    need(all(sid not in (p["slug"],p["id"]) for p in db["pages"]),"existing series")
    content=checked((base if fixture or previous else ROOT)/"content",True)
    with tempfile.TemporaryDirectory(dir=local) as tmp:
        stage=Path(tmp)/"candidate"
        stage.mkdir()
        (stage/"content").mkdir()
        for p in content.glob("*.json"):
            shutil.copyfile(checked(p),stage/"content"/p.name)
        public=checked(base/"public",True)
        for p in public.rglob("*"):
            checked(p,p.is_dir())
        shutil.copytree(public,stage/"public")
        media=stage/"public/media"
        cache=checked(local/"intake-cache",True) if (local/"intake-cache").exists() else local/"intake-cache"
        cache.mkdir(exist_ok=True)
        page=dict(id=sid,slug=sid,title=spec["title"],kind="series",stage="normalized",
                  summary=spec["summary"],rights="unknown",images=[],alt={},tags=spec.get("tags",[]),
                  source="inbox/"+batch+"/series.json")
        db["pages"].append(page)
        captions={}
        rows=[]
        cards=[]
        reused=0
        seen={}
        for i,row in enumerate(spec["photos"]):
            name=row["file"]
            need(re.fullmatch(r"[\w -]+\.(jpg|jpeg|png|webp)",name,re.I) and
                 type(row["selected"]) is bool and all(isinstance(row[k],str) and row[k].strip()
                 for k in ("alt","caption","rightsBasis")),"photo metadata")
            original=checked(src/name)
            need(original.stat().st_size<=100_000_000,"file limit")
            raw=original.read_bytes()
            h=digest(raw)
            rows.append(dict(row,sha256=h))
            with Image.open(BytesIO(raw)) as im:
                need(im.mode in ("RGB","RGBA","L") and not im.info.get("icc_profile")
                     and not getattr(im,"is_animated",False),"prepare static sRGB copy")
            folder=cache/h
            folder.mkdir(exist_ok=True)
            checked(folder,True)
            for path in folder.iterdir(): checked(path)
            importer=adapter.MediaImporter(src,folder,folder/"cache.json",{}, {})
            path="inbox/"+batch+"/"+name
            aid=importer.image(path,sid,data=raw,source_rights="unknown")
            if importer.cache_manifest["entries"]==importer.new_cache_entries: reused+=1
            importer.finalize_cache(False)
            item=importer.media[aid]
            thumb=item["sizes"][0]["url"].split("/")[-1]
            cards.append(f'<label><img loading="lazy" width="160" src="../intake-cache/{h}/{thumb}" alt="{html.escape(row["alt"])}"><input type="checkbox" data-i="{i}" {"checked" if row["selected"] else ""}>{html.escape(name)}</label>')
            if not row["selected"]: continue
            if aid in db["media"]:
                existing=db["media"][aid]
                need(existing["sha256"]==h and existing["rights"]!="restricted","collision or restriction")
                if aid in seen: need(seen[aid]==(row["caption"],row["alt"],row["rightsBasis"]),"conflicting duplicate")
                for k in ("aliases","uses","usages"):
                    for value in item[k]:
                        if value not in existing[k]: existing[k].append(value)
                existing.update(rights="unknown",release="HOLD")
            else:
                db["media"][aid]=item
                for size in item["sizes"]:
                    dest=media/Path(size["url"]).name
                    need(not dest.exists(),"collision")
                    shutil.copyfile(folder/dest.name,dest)
            if aid not in seen: page["images"].append(aid)
            seen[aid]=(row["caption"],row["alt"],row["rightsBasis"])
            captions[aid]=row["caption"]
            page["alt"][aid]=row["alt"]
        need(seen,"empty selection")
        for key,extra in (("captions",captions),("site",page["images"][0])):
            p=stage/"content"/(key+".json")
            obj=json.loads(p.read_bytes())
            (obj if key=="captions" else obj["seriesCovers"])[sid]=extra
            p.write_text(json.dumps(obj))
        (stage/"catalog.json").write_text(json.dumps(db))
        (stage/"intake.json").write_text(json.dumps(dict(batch=batch,previous=previous,photos=rows)))
        sheet='<!doctype html><meta charset=utf-8><title>Auswahl · privat</title><button>Auswahl speichern</button><main>'+''.join(cards)+'</main><script>const spec='+json.dumps(spec).replace("<","\\u003c")+''';
document.querySelector("button").onclick=()=>{
 document.querySelectorAll("input").forEach(x=>spec.photos[x.dataset.i].selected=x.checked);
 const a=document.createElement("a");a.download="series.json";
 a.href=URL.createObjectURL(new Blob([JSON.stringify(spec,null,2)]));a.click();URL.revokeObjectURL(a.href)
}</script>'''
        (stage/"selection.html").write_text(sheet,encoding="utf8")
        check_model(stage)
        key=identity(stage)
        target=local/("intake-"+key)
        if target.exists(): need(identity(checked(target,True))==key,"basis changed")
        else: stage.rename(target)
        return dict(key=key,rows=len(rows),selected=len(seen),cacheHits=reused,release="HOLD")


if __name__=="__main__":
    print(json.dumps(intake(sys.argv[1],previous=sys.argv[2] if len(sys.argv)>2 else "")))
