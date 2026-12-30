"""A local assembly boundary. The release callers verify authority before rendering."""
from pathlib import Path
from datetime import date
import json,re,subprocess,tempfile
from synthetic10 import ROOT, PROFILE, read_tree, digest, need, sha, render, graph


def plan(catalog, content, paths, assets, downloads=(), *, private_static=False, public_profile=None):
    routes = sorted(paths)
    need("/" in routes and len(set(routes)) == len(routes), "route set")
    for route in routes:
        need(re.fullmatch(r"/(?:[a-z0-9-]+/)*", route) and
             route.split("/")[1] not in {"api","admin","studio","store","system","lab","variants","media","_astro"}, "route")
    request = dict(catalog=catalog, content=content, paths=routes)
    if public_profile is not None:
        need(not private_static and not downloads, "public scope")
        request["publicRelease"] = True
    if private_static:
        need(not downloads, "private downloads")
        request["privateStatic"] = True
    result = subprocess.run(["node", str(ROOT/"scripts/snapshot.mjs")], capture_output=True,
                            input=json.dumps(request).encode())
    need(result.returncode == 0, "selection: "+result.stderr.decode()[:500])
    data = json.loads(result.stdout)
    files = {"src/"+k:v for k,v in read_tree(ROOT/"src").items() if k != "render.ts"}
    for name in ("build.py", "E.css", "base.css"):
        files["variants/"+name] = (ROOT/"variants"/name).read_bytes()
    files["astro.config.mjs"] = (ROOT/"scripts/profile08/config.mjs").read_bytes()
    files["package.json"] = b'{"type":"module","version":"0.9.2","private":true}'
    db = data["db"]
    def add(url, expected):
        need(re.fullmatch(r"/media/[a-z0-9-]+[.](woff2|webp|webm)",url), "asset path")
        body = assets[url]
        need(digest(body)==expected,"derivative hash")
        files["public"+url] = body
    for m in db["media"].values():
        for size in m["sizes"]:
            add(size["url"], size["sha256"])
    for v in db["videos"]:
        add(v["url"], v["outputSha256"])
    for f in db["variants"]:
        add("/media/"+f["id"]+".woff2", f["outputSha256"])
    links = []
    for item in downloads:
        body = item["bytes"]
        name = digest(body)
        need("/downloads/" in routes and item["rights"]=="cleared" and name==item["sha256"]
             and item["title"].strip() and body.decode().strip() and b"<" not in body, "download")
        url = "/downloads/"+name+".txt"
        need("public"+url not in files,"duplicate download")
        files["public"+url] = body
        links.append(dict(title=item["title"],url=url))
    profile = dict(public_profile or PROFILE, files=links)
    if public_profile is not None:
        profile = json.loads(json.dumps(profile, sort_keys=True))
    if private_static:
        profile = dict(distribution=True, privateStatic=True, origin="https://preview.invalid",
                       legal=dict(imprint="", privacy=""), files=[])
    files["src/render.ts"] = ("export const projection = "+json.dumps(profile)+";").encode()
    code = files["src/catalog.ts"].decode()
    code = (code[:code.index("const contentDir")]+"const validated = JSON.parse("+
            json.dumps(json.dumps(data))+");\n"+code[code.index("export const {"):])
    files["src/catalog.ts"] = code.replace(".map((s) => sections.find",
        ".filter(s=>sections.some(x=>x.slug===s)).map((s) => sections.find").encode()
    uses = {}
    def walk(path,value):
        if isinstance(value,dict):
            for k,v in value.items(): walk(path+[k],v)
        elif isinstance(value,list):
            for i,v in enumerate(value): walk(path+[i],v)
        else:
            uses[sha(path)] = sha([path,value])
    walk([],dict(model=data,downloads=links,legal=profile["legal"]))
    return files,dict(routes=routes,source=sha(request),uses=uses,
                      inputs={k:digest(v) for k,v in files.items()})


def assemble(files, manifest, grant, trusted_digest):
    need(sha(grant)==trusted_digest and grant["scope"]=="SYNTHETIC_ONLY"
         and grant["revoked"] is False and date.fromisoformat(grant["expires"])>=date.today()
         and grant["snapshot"]==sha(manifest) and grant["approved"]==manifest["uses"]
         and {k:digest(v) for k,v in files.items()}==manifest["inputs"],"authority")
    return render_pair(files, manifest)


def render_pair(files, manifest, *, private_static=False, public_profile=None):
    """Render only an already selected and verified snapshot. Keep each run isolated."""
    need({k:digest(v) for k,v in files.items()}==manifest["inputs"],"snapshot inputs")
    from release_manifest import workspace
    work=workspace(ROOT, "private-E-" if private_static else "snapshot-")
    reports=[]
    for name in ("a","b"):
        site=render(files,work/name,private_static=private_static)
        if public_profile is not None:
            from build import write_error
            from bs4 import BeautifulSoup
            home = BeautifulSoup((site / "index.html").read_bytes(), "html.parser")
            for tag in home.select('link[rel=canonical],meta[property="og:url"]'):
                tag.decompose()
            write_error(home, site / "404.html")
            from release_manifest import indexing_policy
            indexing_policy(site, public_profile)
        result=graph(site,set(manifest["routes"]),private_static=private_static,
                     indexing=bool(public_profile and public_profile.get("indexing")),
                     public_origin=public_profile["origin"] if public_profile else None)
        for key,value in files.items():
            if key.startswith("public/"):
                need(result["outputs"].get(key[7:]) == digest(value), "asset drift "+key)
        referenced={url for urls in result["edges"].values() for url in urls}
        need(all("/"+k in referenced for k in result["outputs"] if k.startswith(("media/","downloads/"))
                 and not k.endswith("index.html")),"orphan resource")
        reports.append(result)
    need(reports[0]==reports[1],"rebuild")
    return site,reports[0]
