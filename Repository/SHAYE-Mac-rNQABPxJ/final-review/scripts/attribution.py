"""Read-only historical attribution. Never changes the release or rights columns."""
import csv, json, hashlib, collections
from pathlib import Path
from urllib.parse import urlsplit
from projection09 import need, load, sha


def attribute(base, db, uses, grouped):
    statement=base/"owner-declaration.json"
    if not statement.exists():
        return
    decl=load(statement)
    ref=hashlib.sha256(statement.read_bytes()).hexdigest()
    need(ref=="888f8653804fd5fff0f9fe2e399fe474ebeda529b3d02a359947c2ad5352ee95" and decl["publicationAuthorization"] is False,"statement identity")
    reg=base/"register"
    def table(name):
        with (reg/name).open(encoding="utf-8-sig",newline="") as f:
            return list(csv.DictReader(f))
    def index(rows):
        result={}
        for row in rows:
            key=row["path"]
            need(key not in result or result[key]==row,"conflicting register")
            result[key]=row
        return result
    fonts=index(table("font_registry.csv"))
    assets=index(table("asset_matrix.csv"))
    rights=index(table("rights_matrix.csv"))
    inv=index(json.loads(line) for line in (reg/"inventory.jsonl").read_bytes().splitlines())
    live={r["local_path"] for r in table("url_matrix.csv") if r["http_status"]=="200"
          and urlsplit(r["legacy_url"]).hostname in {"shaye.de","www.shaye.de","n05a.de","www.n05a.de"}}
    raw=load(base/"raw.json")
    def verified(path,h):
        row=rights.get(path,{})
        return (bool(h) and inv.get(path,{}).get("sha256")==h==row.get("sha256")
                and row["owner"] in {"unknown","self"} and row["rights"]=="unknown"
                and row["nearest_notice"] in {"","unassigned"} and row["license_scope"] in {"","unverified"})
    edges=collections.defaultdict(set)
    for src,kind,url,target,status,_ in load(reg/"dependency_graph.json")["edges"]:
        if status=="resolved" and kind in {"img.src","source.src","video.src","css.url","link.href"}:
            if urlsplit(url).hostname in {None,"shaye.de","www.shaye.de","n05a.de","www.n05a.de"}:
                edges[src].add(target)
    pages={}
    origins=collections.defaultdict(set)
    home={"id":"home","slug":"","source":"index.html"}
    for page in [home,*db["pages"]]:
        source=page["source"]
        h=inv[source]["sha256"] if page is home else raw.get(page["slug"],{}).get("sha256")
        if source not in live or page.get("professional") or not verified(source,h):continue
        route="/" if page is home else "/"+page["slug"]+"/"
        pages[route]=(page["id"],source,h)
        deps=set(edges[source])
        for path in list(deps):
            if path.endswith(".css") and verified(path,inv.get(path,{}).get("sha256")):deps.update(edges[path])
        for path in deps:
            if verified(path,assets.get(path,{}).get("sha256")):
                origins[path].add(route)
    aliases=collections.defaultdict(set)
    for path in origins:aliases[assets[path]["sha256"]].add(path)
    matches={}
    exceptions=collections.defaultdict(set)
    media={m["id"]:m for m in [*db["media"].values(),*db["variants"],*db["videos"]]}
    for aid,m in media.items():
        paths={m["original"],*m.get("aliases",[])}
        if aid.startswith("f-") and fonts.get(m["original"],{}).get("sha256")!=m["sha256"]: continue
        proven=[path for path in sorted(paths | aliases[m["sha256"]]) if path in origins and assets[path]["sha256"]==m["sha256"]]
        if (proven and m["rights"]=="unknown" and all(verified(path,m["sha256"]) for path in paths)
            and all(u["sha256"]==m["sha256"] and u["rights"]=="unknown" for u in m.get("usages",[]))):
            matches[aid]=dict(hash=m["sha256"],paths=proven,routes=sorted(set.union(*(origins[p] for p in proven))))
    links={}
    reasons=collections.Counter()
    for g in grouped["groups"]:
        for row in g["members"]:
            if row["recordType"]!="CANDIDATE":continue
            uid=row["useId"]; u=uses[uid]; aid=u["assetId"]; route=u["route"]
            basis=None
            if u["role"]=="download":reason="Download separat · gesperrt"
            elif u["rights"] in {"restricted","HOLD"}:reason="Gesperrt"
            elif aid:
                match=matches.get(aid)
                if match and match["hash"]==u["sourceHash"]:
                    basis=aid
                    if aid.startswith("f-"):reason="Webfont-Umfang"
                    elif route not in match["routes"]:reason="Anderer Einsatzort"
                    else:reason="Historischer Eigenbestand"
                else: reason="Herkunft oder Fremdanteile"
            elif route in pages and u["subjectId"]==pages[route][0] and isinstance(u["value"],str) and u["value"] in raw.get(route.strip("/"),{}).get("blocks",[]):
                basis=pages[route][1];reason="Historischer Eigenbestand"
            else:reason="Redaktion und Snapshot"
            issue=reason not in {"Historischer Eigenbestand","Redaktion und Snapshot"}
            if issue:exceptions[reason].add(g["groupId"])
            reasons[reason]+=1
            links[uid]=dict(reason=reason,exception=issue,reference=ref if basis else None,origin=basis,
                            scope=route,contentHash=u["contentHash"],sourceHash=u["sourceHash"])
    grouped["attribution"]=links
    grouped["overview"]=dict(matchedAssets=len(matches),historicalPages=len(pages),
        referenced=sum(bool(x["reference"]) for x in links.values()),categories=dict(reasons),
        exceptionGroups=len(set().union(*exceptions.values())),exceptions={k:len(v) for k,v in exceptions.items()},approvals=0,release="HOLD")
    record=dict(statement=decl,digest=ref,register=grouped["registerDigest"],origins=matches,pages=pages,
                links=links,overview=grouped["overview"])
    dest=base/("attribution-"+sha(record)[:16]+".json")
    if not dest.exists():
        with dest.open("x",encoding="utf8") as f:json.dump(record,f,ensure_ascii=False,indent=2)
    need(load(dest)==json.loads(json.dumps(record)),"private attribution drift")
    print(dest.name,grouped["overview"])
