"""Closed synthetic profile. Never accepts private paths, drafts or actual release authority."""
import hashlib, json, os, re, subprocess, tempfile, sys
from pathlib import Path
from datetime import date
from bs4 import BeautifulSoup
from projection09 import inventory, need, sha, project

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "variants"))
from references import verify_targets
ROUTES = {"/"} | {"/"+p+"/" for p in (
    "work blog type fotografie projects about kontakt suche downloads recht "
    "oase architektur rift opaque blog/farbenlehre tim projects/glide-to-do"
).split()}
ORIGIN = "https://portfolio.invalid"
PROFILE = dict(distribution=True, origin=ORIGIN, legal=dict(
    imprint="Synthetisches Testimpressum", privacy="Synthetischer Datenschutzhinweis"))
PIN = ROOT / "tests/projection-oda03.json"


def digest(b):
    return hashlib.sha256(b).hexdigest()


def read_tree(base):
    result = {}
    need(base.is_dir() and not base.is_symlink(), "root")
    for p in sorted(base.rglob("*")):
        need(not p.is_symlink() and not p.is_junction(), "link")
        if p.is_file():
            need(p.stat().st_nlink == 1, "alias")
            result[p.relative_to(base).as_posix()] = p.read_bytes()
    return result


def inputs():
    files = {"src/"+k:v for k,v in read_tree(ROOT/"src").items() if k != "render.ts"}
    files.update(read_tree(ROOT/"fixture"))
    # This fixture is independent of the private portfolio and its curation.
    site = json.loads(files["content/site.json"])
    site["heroSlides"] = json.loads((ROOT/"tests/oda02-slides.json").read_bytes())
    files["content/site.json"] = json.dumps(site, ensure_ascii=False).encode()
    for name in ("build.py", "E.css", "base.css"):
        files["variants/"+name] = (ROOT/"variants"/name).read_bytes()
    files["astro.config.mjs"] = (ROOT/"scripts/profile08/config.mjs").read_bytes()
    files["src/render.ts"] = ("export const projection = "+json.dumps(PROFILE)+";").encode()
    files["package.json"] = b'{"type":"module","version":"0.9.1","private":true}'
    return files


def claims(files):
    db=json.loads(files["catalog.json"])
    c={Path(k).stem:json.loads(v) for k,v in files.items() if k.startswith("content/")}
    uses=inventory(db,c)
    need({u["route"] for u in uses.values()} == ROUTES, "route inventory")
    for uid,u in uses.items():
        if u["role"] in ("impressum","datenschutz"):
            u["value"]=PROFILE["legal"]["imprint" if u["role"]=="impressum" else "privacy"]
            u["contentHash"]=sha(u["value"])
        # Never change source rights. These records exist only inside this pinned test.
        u["rights"]="cleared"
    return uses


def authorize(files, uses, evidence):
    pin=json.loads(PIN.read_bytes())
    need(evidence == pin["authority"] and evidence["profile"] == "SYNTHETIC_ONLY"
         and evidence["holder"] == "fixture" and evidence["revoked"] is False
         and date.fromisoformat(evidence["expires"]) >= date.today()
         and evidence["inventory"] == sha(uses) and evidence["inputs"] == sha(pin["inputs"]),
         "untrusted, revoked or expired evidence")
    need({k:digest(v) for k,v in files.items()}==pin["inputs"],"unapproved input")
    need(sha(uses)==pin["inventory"],"inventory mismatch")
    need(set(evidence["approvedUses"]) == set(uses) and
         len(evidence["approvedUses"]) == len(uses), "missing synthetic use grant")
    decisions=[]
    for uid,u in uses.items():
        decisions.append(dict({k:u[k] for k in ("route","subjectId","role","assetId","sourceHash","contentHash")},
            useId=uid,decisionId=uid,decision="APPROVED",scope="local-rc1",decidedBy="fixture",
            decidedAt="2020-01-01",rightsholder="fixture",conditions="synthetic only",
            revocation="fixture",evidenceRef=pin["inventory"]))
    result=project(uses,decisions,dict(routes=sorted(ROUTES),uses=sorted(uses)))
    need(set(result)==ROUTES and sum(map(len,result.values()))==len(uses),"selection")
    for route,targets in pin["edges"].items():
        resources={u["assetId"] for u in result[route].values() if u["assetId"]}
        for url in targets:
            if url.startswith("/media/"):
                need(any(url.startswith("/media/"+uid+".") or url.startswith("/media/"+uid+"-")
                         for uid in resources), "unbound resource "+route+" "+url)
    return files


def render(files, dest):
    dest.mkdir()
    for name,value in files.items():
        p=dest/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(value)
    env={k:os.environ[k] for k in ("PATH","SYSTEMROOT","TEMP","TMP") if k in os.environ}
    env.update(HOME=str(dest),ASTRO_TELEMETRY_DISABLED="1")
    subprocess.run(["node",str(ROOT/"node_modules/astro/bin/astro.mjs"),"build"],cwd=dest,env=env,check=True)
    # The pinned renderer must be the same code used by the private E generation.
    from build import compose_distribution
    for name in ("build.py", "E.css", "base.css"):
        need(files["variants/"+name] == (ROOT/"variants"/name).read_bytes(), "E renderer drift")
    site = dest/"dist"
    compose_distribution(site)
    return site


def graph(site, routes=ROUTES):
    raw=read_tree(site)
    html={r:r[1:]+"index.html" for r in routes}
    need(set(html.values())=={k for k in raw if k.endswith(".html")},"route output")
    docs = {route: BeautifulSoup(raw[key], "html.parser") for route, key in html.items()}
    verify_targets(docs, ORIGIN)
    edges={}
    for route,key in sorted(html.items()):
        text=raw[key].decode()
        soup=docs[route]
        need(soup.html.get("data-design") == "E" and not soup.html.has_attr("data-study")
             and soup.select_one("style.composition") and soup.select_one("#menu").text == "Index"
             and soup.select_one(".signoff") and soup.select_one("main h1"), "E composition "+route)
        need(soup.title and soup.title.get_text(strip=True) and soup.select_one('link[rel=canonical]')["href"]==ORIGIN+route
             and soup.select_one('meta[property="og:url"]')["content"]==ORIGIN+route, "metadata "+route)
        need(not any(s in text for s in ("preview.invalid","Private Vorschau","/system/","/studio/","Home-Studien","Tim von Trostorff","/lab/","/variants/","/audit/","/review/")), "internal link "+route)
        targets=set()
        for tag in soup.find_all(True):
            for attr in ("src","href","poster","srcset"):
                for part in (tag.get(attr,"").split(",") if attr=="srcset" else [tag.get(attr,"")]):
                    if not part or part.startswith(("data:","#","mailto:")): continue
                    url=part.strip().split()[0]
                    if url.startswith("https://github.com/n05a-design/glide-to-do") and tag.name=="a":continue
                    target,_,fragment=url.removeprefix(ORIGIN).partition("#")
                    if fragment:
                        need(target in html, "fragment route")
                    targets.add(target)
        targets.update(re.findall(r"/media/[-A-Za-z0-9_.]+",text))
        for url in targets:
            need(url.startswith("/") and not url.startswith("//") and
                 (url in routes or url[1:] in raw),route+" -> "+url)
        edges[route]=sorted(targets)
    need(not any(part in {"lab", "system", "variants", "studio", "audit", "review"}
                 for file in raw for part in Path(file).parts), "internal output")
    need(set(re.findall(r"<loc>(.*?)</loc>",raw["sitemap.xml"].decode()))=={ORIGIN+r for r in routes},"sitemap")
    need(b"Disallow: /" in raw["robots.txt"],"robots")
    for key, body in raw.items():
        if key.endswith((".html", ".js", ".css", ".xml")):
            need(not re.search(rb"/(?:lab|system|variants|studio|audit|review)/", body), "internal link "+key)
        if key.startswith("media/"):
            need(any("/"+key in targets for targets in edges.values()), "unreferenced resource "+key)
    chunks=json.loads((site.parent/"chunks.json").read_bytes())
    need(chunks and all(not c["imports"] and not c["dynamicImports"] and not c.get("referencedFiles")
                        and c["fileName"] in raw for c in chunks),"chunk closure")
    return dict(outputs={k:digest(v) for k,v in raw.items()},edges=edges,chunks=chunks)


def build():
    pin=json.loads(PIN.read_bytes())
    files=inputs()
    need({k:digest(v) for k,v in files.items()}==pin["inputs"],"unapproved input")
    approved=authorize(files,claims(files),pin["authority"])
    work=Path(tempfile.mkdtemp(dir=ROOT/".local",prefix="synthetic10-"))
    for name in ("a","b"):
        site=render(approved,work/name)
        result=graph(site)
        need(all(result[k]==pin[k] for k in result),"output differs from reviewed graph")
    return site


if __name__=="__main__":
    print(build())
