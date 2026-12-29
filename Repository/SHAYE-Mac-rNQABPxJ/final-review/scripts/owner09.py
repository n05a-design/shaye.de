"""Generate private decision aids only. Never feed preview HTML back to the renderer."""

from group_owner_register import group
from projection09 import inventory, load, project, need, sha
from pathlib import Path
from bs4 import BeautifulSoup
import json, re, hashlib, collections

base = Path(".local")
db = load(base / "catalog.json")
content = {p.stem: load(p) for p in Path("content").glob("*.json")}
uses = inventory(db, content)
policy = content["publication"]
need(
    all(policy[k] == [] for k in ["approvedRoutes", "approvedAssets", "approvedFiles"]),
    "owner review required",
)
try:
    project(uses, [], dict(routes=[], uses=[]))
except ValueError:
    pass
else:
    raise RuntimeError("RC1 empty policy")
assets = {}
for a in db["media"].values():
    for s in a["sizes"]:
        assets[s["url"]] = (a["id"], s["sha256"])
for a in db["videos"] + db["variants"]:
    assets[a.get("url", "/media/" + a["id"] + ".woff2")] = (a["id"], a["outputSha256"])
# Read-only audit of existing private usage; no generated HTML enters project().
observed = []
for file in sorted(Path("dist").rglob("index.html")):
    route = "/" + file.relative_to("dist").as_posix().removesuffix("index.html")
    text = file.read_text()
    for i, match in enumerate(re.finditer(r"/media/[-A-Za-z0-9_.]+", text)):
        url = match.group()
        id, h = assets[url]
        need(
            hashlib.sha256((Path("dist") / url[1:]).read_bytes()).hexdigest() == h,
            "media drift",
        )
        tag = text[max(0, text.rfind("<", 0, match.start())) : match.start()]
        role = (
            "font"
            if url.endswith("woff2")
            else "srcset"
            if "srcset=" in tag
            else "poster"
            if tag.endswith('poster="')
            else "video"
            if url.endswith("webm")
            else "link"
            if tag.startswith("<a ")
            else "src"
        )
        observed.append(
            dict(
                route=route,
                subjectId=id,
                role=role,
                assetId=id,
                contentHash=h,
                sourceHash=h,
                useId="preview-" + sha([route, role, id, h, i])[:24],
                rights="HOLD",
            )
        )
rows = [
    dict(useId=k, **{a: b for a, b in v.items() if a != "value"})
    for k, v in uses.items()
] + observed
for id, m in db["media"].items():
    for i, u in enumerate(m["usages"]):
        rows.append(
            dict(
                route="source:" + u["use"],
                subjectId=id,
                role="source",
                assetId=id,
                contentHash=u["sha256"],
                sourceHash=m["sha256"],
                useId="origin-" + sha([id, i, u])[:24],
                rights=u["rights"],
            )
        )
need(len(rows) == len(set(x["useId"] for x in rows)), "duplicate")
need(
    {
        a["id"]
        for a in list(db["media"].values())
        + db["variants"]
        + db["videos"]
        + db["downloads"]
    }
    <= {r["assetId"] for r in rows},
    "incomplete assets",
)
grouped = group(rows)
from attribution import attribute
attribute(base,db,uses,grouped)
if "overview" in grouped:
    (base/"delta-rights.json").write_text(json.dumps(grouped["overview"]))
    base=base/"living"
    base.mkdir(exist_ok=True)
grouped["works"] = [
    dict(id=p["id"], title=p["title"], route="/"+p["slug"]+"/")
    for p in db["pages"] if p["kind"]=="case"
]
grouped["previews"] = {}
for aid,media in db["media"].items():
    thumb = min(media["sizes"],key=lambda size:size["width"])
    need(re.fullmatch(r"/media/[a-zA-Z0-9._-]+\.webp",thumb["url"]), "preview path")
    path=Path(".local/public")/thumb["url"][1:]
    need(hashlib.sha256(path.read_bytes()).hexdigest()==thumb["sha256"],"thumbnail drift")
    grouped["previews"][aid]=("../public" if "overview" in grouped else "public")+thumb["url"]
summary = dict(
    groups=grouped["groupCount"],
    rc1="BLOCKED",
    approvals=0,
    sourceFields=len(uses),
    previewReferences=len(observed),
    register=len(rows),
    media=len(db["media"]),
    fonts=len(db["variants"]),
    videos=len(db["videos"]),
    downloads=len(db["downloads"]),
    decisions="OPEN",
    scope="FULL_PORTFOLIO",
    home="OPEN",
    works="OPEN",
    evidence="PENDING",
)
(base / "scope09.json").write_text(json.dumps(summary, indent=2))
(base / "uses09.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2))
template = Path("docs/OWNER-0.9.0.html").read_text()
(base / "Owner-Decision-Center.html").write_text(
    template.replace('{"groups":[]}', json.dumps(grouped).replace("<", "\\u003c"))
)
print(summary)
