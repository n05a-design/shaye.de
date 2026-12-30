"""Offline route decisions. No resolution, request, rewrite or upload."""

import csv, json, sys, re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit


def check(ok):
    if not ok:
        raise ValueError("route boundary")


def qualify(rows):
    from release09 import verify_routes

    verify_routes(rows)
    check(
        len(rows) == 263
        and Counter(x["candidate"] for x in rows)
        == {"KEEP": 53, "301": 42, "410": 73, "EXTERNAL": 42, "PROTECTED": 53}
    )
    keep = set()
    sources = {}
    for x in rows:
        h = x["candidate_host"]
        p = x["candidate_path"]
        t = x["candidate_target"]
        a = x["candidate"]
        u = urlsplit(x["legacy_url"])
        check(
            x["release"] == "HOLD"
            and x["production_http_status"] == "TBD"
            and not x["production_target"]
        )
        if x["legacy_url"]:
            check(
                (u.netloc, u.path or "/") == (h, p)
                and u.scheme == x["legacy_scheme"]
                and x["query_policy"] == "exact_no_query"
            )
        else:
            check(x["query_policy"] == "new_route" and x["private_preview"] == p)
        key = (u.scheme or "https", h, p)
        check(sources.setdefault(key, (a, t)) == (a, t))
        if a in ("KEEP", "301"):
            check(
                h == "shaye.de"
                and re.fullmatch("/[a-z0-9./-]*", t)
                and "//" not in t
                and ".." not in t
                and not u.query
                and not u.fragment
            )
            if a == "KEEP":
                check(p == t and key[0] == "https")
                keep.add(t)
        else:
            check(not t)
    for (scheme, h, p), (a, t) in sources.items():
        if a == "301":
            check(t in keep and (scheme != "https" or p != t))
    return keep


base = Path(sys.argv[1] if len(sys.argv) > 1 else ".local")
rows = list(csv.DictReader((base / "url_matrix.csv").open(encoding="utf-8-sig")))
targets = qualify(rows)
hosts = Counter(x["candidate_host"] for x in rows)
check(
    len(hosts) == 14 and len({x["legacy_url"] for x in rows if x["legacy_url"]}) == 246
)
redirect = next(i for i, x in enumerate(rows) if x["candidate"] == "301")
p = rows[redirect]["candidate_path"]
cases = [
    ("loop", "candidate_target", p),
    ("chain", "candidate_target", "/oase"),
    ("query", "candidate_target", "/oase/?x"),
    ("fragment", "candidate_target", "/#x"),
    ("host", "candidate_host", "other.invalid"),
    ("encoded", "candidate_target", "/%2e/"),
    ("path", "candidate_target", "/../"),
    ("case", "candidate_target", "/Oase/"),
    ("duplicate-slash", "candidate_target", "//other/"),
    ("activation", "release", "YES"),
    ("protected", "candidate_target", "/"),
]
for label, k, v in cases:
    changed = [dict(r) for r in rows]
    i = (
        redirect
        if label != "protected"
        else next(j for j, r in enumerate(rows) if r["candidate"] == "PROTECTED")
    )
    changed[i][k] = v
    try:
        qualify(changed)
    except ValueError:
        continue
    raise RuntimeError(label)
graph = json.loads((base / "distribution08.json").read_text())["graph"]
print(
    json.dumps(
        dict(
            hosts=hosts,
            denied=[c[0] for c in cases],
            positions=len(rows),
            targets=sorted(targets),
            syntheticOnly=sorted(graph["closure"]),
            activated=0,
        ),
        indent=2,
    )
)
