"""Private, pre-render selection only. This module has no export or deployment path."""

import hashlib, json, re, subprocess
from datetime import date
from pathlib import Path


def need(test, reason):
    if not test:
        raise ValueError(reason)


def sha(value):
    return hashlib.sha256(
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode()
    ).hexdigest()


def load(path):
    return json.loads(Path(path).read_bytes())


def inventory(db, content):
    uses = {}

    def add(route, subject, role, value, source="", asset="", rights="OPEN"):
        key = "use-" + sha([route, subject, role, asset])[:24]
        need(key not in uses, key)
        uses[key] = dict(
            route=route,
            subjectId=subject,
            role=role,
            assetId=asset,
            contentHash=sha(value),
            sourceHash=source,
            rights=rights,
            value=value,
        )

    def resource(route, subject, role, id):
        m = db["media"][id]
        for size in m["sizes"]:
            add(
                route,
                subject,
                role + "." + str(size["width"]),
                {k: size[k] for k in ("width", "height", "url", "sha256")},
                m["sha256"],
                id,
                m["rights"],
            )

    site = content["site"]

    def walk(route, subject, role, value):
        if isinstance(value, dict):
            for k, v in value.items():
                walk(route, subject, role + "." + k, v)
        elif isinstance(value, list):
            for i, v in enumerate(value):
                walk(route, subject, role + "." + str(i), v)
        elif isinstance(value, str) and value in db["media"]:
            resource(route, subject, role, value)
        elif isinstance(value, str) and value in videos:
            video = videos[value]
            add(
                route,
                subject,
                role,
                {k: video[k] for k in ["url", "outputSha256", "duration"]},
                video["sha256"],
                value,
                video["rights"],
            )
            resource(route, subject, role + ".poster", video["poster"])
        elif value is not None:
            add(route, subject, role, value)

    videos = {v["id"]: v for v in db["videos"]}
    pages = [page for page in db["pages"] if page["kind"] != "experiment"] + [
        dict(p, slug="projects/" + p["id"], kind="software")
        for p in content["projects"]
    ]
    for p in pages:
        id = p["id"]
        route = "/" + p["slug"] + "/"
        add(route, id, "route", p["kind"])
        for k in (
            "title",
            "summary",
            "images",
            "tech",
            "license",
            "url",
            "docs",
            "head",
            "release",
            "downloads",
            "screenshots",
            "marketing",
            "professional",
            "weight",
            "alt",
            "tags",
            "status",
        ):
            if k in p:
                walk(route, id, k, p[k])
        for k in ("layouts", "editorial", "software", "captions", "journal", "plates"):
            data = content[k]
            if id in data or id.removeprefix("blog-") in data:
                walk(route, id, k, data.get(id, data.get(id.removeprefix("blog-"))))
        if id in db["shots"]:
            resource(route, id, "software.cover", db["shots"][id])
    model = json.loads(subprocess.check_output(
        ["node", str(Path(__file__).with_name("inventory.mjs"))],
        input=json.dumps(dict(db=db, content=content)).encode()))
    def url(slug):
        return "/" + slug + "/" if slug else "/"
    for section in model["sections"]:
        slug = section["slug"]
        for role, value in (("route", "index"), ("title", section["title"]), ("summary", section["summary"])):
            add(url(slug), slug or "home", role, value)
    for page in model["routes"]:
        route = url(page["slug"])
        if not any(u["route"] == route for u in uses.values()):
            for role in ("route","title","summary"):
                add(route,page["slug"],role,"study" if role=="route" else page[role])
        for role in ("header","footer"):
            add(route,"shell",role,model[role])
        add(route,"shell","metadata",dict(path=route,title=page["title"],description=page.get("summary") or page["title"]))
        if page["slug"].startswith("lab/"):
            walk(route,page["slug"],"study",content["studies"][page["slug"][4:]])
        for fid in model["fonts"][page["slug"]]:
            if fid != site["defaultDisplayFont"]["id"]:
                font = next(f for f in db["variants"] if f["id"] == fid)
                add(route,"shell","font",font["outputSha256"],font["sha256"],fid,font["rights"])
        for role, value in (("canonical",route), ("og.url",route), ("og.title",page["title"]),
                            ("og.description",page.get("summary") or page["title"]), ("sitemap",route)):
            add(route,"shell",role,value)
    add("/","shell","robots","Disallow: /")
    # The same identity is displayed in different editorial contexts.
    for field in ("name", "positioning"):
        walk("/", "home", "profile." + field, content["profile"][field])
    for item in model["discover"]:
        subject = item["slug"] if item["slug"] != "lab" else "lab-"+sha(item)[:16]
        walk("/suche/",subject,"search",item)
        index = {"Arbeit":"work","Fotografie":"fotografie","Schrift":"type","Journal":"blog","Software":"projects","Lab":"lab"}[item["kind"]]
        walk(url(index),subject,"teaser",{k:v for k,v in item.items() if k != "preview"})
    for page in db["pages"]:
        pid = page["id"]
        kind = page["kind"]
        targets = {"case":["/work/"],"series":["/fotografie/"],"post":["/blog/"]}.get(kind,[])
        if kind == "case":
            walk(url(page["slug"]), pid, "signature.name", content["profile"]["name"])
            if "professional" in page:
                walk("/work/", pid, "professional", page["professional"])
        if pid in site["curatedCases"]:
            targets.append("/")
        if kind=="family":
            add("/",pid,"family.title",page["title"])
        for route in targets:
            cover = (site["seriesCovers"].get(pid) or site["postCovers"].get(pid)
                     or content["layouts"].get(pid,{}).get("modules",[{}])[0].get("asset")
                     or next(iter(page["images"]),None))
            if cover:
                resource(route,pid,"card.cover",cover)
                add(route,pid,"card.alt",content["captions"].get(pid,{}).get(cover) or page["title"])
            add(route,pid,"card.title",page["title"])
    for item in content["projects"]:
        add("/",item["id"],"software.title",item["title"])
        walk("/downloads/",item["id"],"software.release",item["release"])
    walk("/kontakt/","kontakt","contact",content["profile"]["contact"])
    for role in ("impressum","datenschutz"):
        add("/recht/","recht",role,None,rights="HOLD")
    for slide in model["heroSlides"]:
        subject = slide["kind"] + "/" + slide["id"]
        walk("/", subject, "hero", slide)
        need(url(slide["slug"]) in {url(r["slug"]) for r in model["routes"]}, "slide target")
    for k in ["curatedCases", "curatedFoundry"]:
        walk("/", "home", k, site[k])
    walk("/about/", "about", "profile", content["profile"])
    for f in db["variants"]:
        add(
            "/" + f["parent"] + "/",
            f["parent"],
            "webfont",
            dict(axes=f["axes"], sha256=f["outputSha256"]),
            f["sha256"],
            f["id"],
            f["rights"],
        )
    for d in db["downloads"]:
        add(
            "/downloads/",
            "downloads",
            "download",
            d["name"],
            d["sha256"],
            d["id"],
            d["rights"],
        )
    for route in sorted({v["route"] for v in uses.values()}):
        f = next(
            v for v in db["variants"] if v["id"] == site["defaultDisplayFont"]["id"]
        )
        add(
            route,
            "shell",
            "display",
            f["outputSha256"],
            f["sha256"],
            f["id"],
            f["rights"],
        )
    return uses


def project(uses, decisions, plan):
    # Selection is never authority. The isolated renderer also requires the pinned ledger.
    # No real decision importer is enabled while O04/O06/O07 are missing.
    need(
        set(plan) == {"routes", "uses"} and plan["routes"] and plan["uses"],
        "empty scope",
    )
    routes = plan["routes"]
    wanted = plan["uses"]
    need(
        len(set(routes)) == len(routes) and len(set(wanted)) == len(wanted),
        "duplicate scope",
    )
    for route in routes:
        need(
            re.fullmatch(r"/(?:[a-z0-9-]+/)*", route)
            and route.split("/")[1]
            not in {"studio", "system", "lab", "variants", "admin", "api", "store"},
            "protected",
        )
    need(
        len({d["decisionId"] for d in decisions}) == len(decisions) == len(wanted)
        and {d["useId"] for d in decisions} == set(wanted),
        "decisions",
    )
    result = {path: {} for path in routes}
    for d in decisions:
        uid = d["useId"]
        need(uid in uses and not uid.startswith(("origin-", "preview-")), "unknown")
        need(set(d) == {"route","subjectId","role","assetId","sourceHash","contentHash",
                        "decisionId","useId","scope","decision","decidedBy","decidedAt",
                        "rightsholder","conditions","revocation","evidenceRef"}, "decision schema")
        need(d["revocation"].strip().lower() not in {"unknown","expired","revoked","widerrufen","abgelaufen"}, "revocation")
        u = uses[uid]
        need(u["route"] in result and u["contentHash"] == sha(u["value"]), "stale")
        need(
            all(
                d.get(k) == u[k]
                for k in [
                    "route",
                    "subjectId",
                    "role",
                    "assetId",
                    "sourceHash",
                    "contentHash",
                ]
            ),
            "identity",
        )
        need(
            d["scope"] == "local-rc1"
            and d["decision"] == "APPROVED"
            and all(
                isinstance(d.get(k), str) and d[k].strip()
                for k in [
                    "decisionId",
                    "decidedBy",
                    "rightsholder",
                    "evidenceRef",
                    "conditions",
                    "revocation",
                ]
            ),
            "authority",
        )
        need(date.fromisoformat(d["decidedAt"]) <= date.today(), "date")
        need(u["rights"] == "cleared", "uncleared use")
        if u["assetId"]:
            need(
                u["rights"] == "cleared"
                and re.fullmatch("[a-f0-9]{64}", u["sourceHash"]),
                "rights",
            )
        result[u["route"]][uid] = {
            k: u[k] for k in ["subjectId", "role", "assetId", "value"]
        }
    for selected in result.values():
        roles = [x["role"] for x in selected.values()]
        need(roles.count("route") == 1 and roles.count("title") == 1, "route fields")
    return result
