"""Private, pre-render selection only. This module has no export or deployment path."""

import hashlib, json, re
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
    pages = db["pages"] + [
        dict(p, slug="projects/" + p["id"], kind="software")
        for p in content["projects"]
    ]
    for p in pages:
        id = p["id"]
        route = "/" + p["slug"] + "/"
        if p["kind"] == "experiment":
            route = "/lab/" + id + "/"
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
    for slug in [
        "",
        "work",
        "fotografie",
        "blog",
        "type",
        "projects",
        "downloads",
        "lab",
        "about",
        "kontakt",
        "recht",
        "suche",
    ]:
        route = "/" + slug + "/" if slug else "/"
        add(route, slug or "home", "route", "index")
    for k in ["heroSlides", "curatedCases", "curatedFoundry"]:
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
    # The approved plan is independent of observed build files.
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
            not in {"studio", "system", "admin", "api", "store"},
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
        need(uid in uses, "unknown")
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
