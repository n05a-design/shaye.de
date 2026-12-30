"""R09 supplement for the fixed 0.9.0 synthetic/HOLD profile, not a general release authorizer.
Usage: python -BO verify_release_candidate.py EXTRACTED_REVIEW [DISTRIBUTION_ZIP]
Uses original public08.verify; does not execute build, deploy or write anything.
"""

import csv, hashlib, importlib.util, itertools, json, re, stat, sys, zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
import gzip


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def verify_routes(rows):
    # This profile is a review of HOLD candidates, not an activation rule generator.
    for r in rows:
        a, host, target, preview, action = (
            r[k]
            for k in (
                "candidate",
                "candidate_host",
                "candidate_target",
                "private_preview",
                "production_action",
            )
        )
        need(
            r["rights"] == "HOLD"
            and r["release"] == "HOLD"
            and r["production_http_status"] == "TBD"
            and not r["production_target"],
            "HOLD or rights mismatch",
        )
        if r["legacy_url"]:
            u = urlsplit(r["legacy_url"])
            need(
                (u.scheme, u.netloc, u.path or "/")
                == (r["legacy_scheme"], r["legacy_host"], r["legacy_path"] or "/"),
                "legacy identity",
            )
            need(
                (u.netloc, u.path or "/") == (host, r["candidate_path"]),
                "source identity",
            )
        if host == "store.shaye.de" or action in {
            "boundary_exclude",
            "hold_download_rights",
            "hold_legal_separate_page",
        }:
            need(a == "PROTECTED" and not target, "protected boundary")
        if host not in {"shaye.de", "store.shaye.de"}:
            need(a == "EXTERNAL" and not target, "external boundary")
        if a in {"KEEP", "301"}:
            if action == "review_301_or_410_legacy_sitemap":
                need(target == "/sitemap.xml", "sitemap target")
            elif action == "review_generate_robots":
                need(target == "/robots.txt", "robots target")
            else:
                need(
                    target == preview and bool(preview),
                    "target differs from reviewed preview",
                )
    need(
        len(rows) == 263
        and sha(json.dumps(rows, sort_keys=True).encode())
        == "71c8d12a1dd1bef625500def05ad43471f498f0ce4b8370f540ed800e1346df8",
        "reviewed URL decisions differ",
    )
    return len(rows)


def verify(root, archive=None, data=None, rows=None, folder=None):
    result = verify_transport(root, archive, data, rows, folder)
    need(set(result["playback"].values()) == {"PASS"}, "missing WebM playback")
    return result


def verify_transport(root, archive=None, data=None, rows=None, folder=None):
    root = Path(root).resolve()
    spec = importlib.util.spec_from_file_location(
        "public08", root / "scripts/public08.py"
    )
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    folder = Path(folder) if folder else root / "review"
    site = (
        Path((folder / "qualified08").read_text())
        if folder.name == ".local"
        else root / "synthetic"
    )
    graph = p.verify(site)
    for line in (root / "tests/inputs08.sha256").read_text().splitlines():
        h, name = line.split("  ", 1)
        need(sha((root / name).read_bytes()) == h, "renderer input " + name)
    graph["chunks"] = [{"fileName": p.JS, "imports": [], "dynamicImports": []}]
    if archive:
        with zipfile.ZipFile(archive) as z:
            names = z.namelist()
            expected = {"manifest.json", *("site/" + n for n in graph["files"])}
            need(
                len(names) == len(set(names))
                and set(names) == expected
                and z.testzip() is None,
                "distribution ZIP membership",
            )
            for i in z.infolist():
                need(not stat.S_ISLNK(i.external_attr >> 16), "zip symlink")
            need(json.loads(z.read("manifest.json")) == graph, "distribution manifest")
            for n, h in graph["files"].items():
                need(sha(z.read("site/" + n)) == h, "distribution byte " + n)
    d = (
        data
        if data is not None
        else json.loads((folder / "distribution08.json").read_text())
    )
    need(set(d.get("playback", {})) == {"chromium","firefox","webkit"}
         and set(d["playback"].values()) <= {"PASS","BLOCKED"}, "playback matrix")
    need(d.get("gzipProfile") == p.PROFILE, "gzip codec profile")
    need(d["graph"] == graph, "receipt graph differs from actual bytegraph")
    denied = "private.txt SYSTEM/index.html Index.html é.txt é.txt symlink hardlink missing font video home search footer css chunk foreign fragment query encoded sitemap traversal wrong-root overwrite connection partial manifest".split()
    need(sorted(d["denied"]) == sorted(denied), "distribution negative case identity")
    expected = set(itertools.product(("chromium", "firefox", "webkit"), p.PATHS))
    need(
        len(d["browser"]) == len(expected)
        and {(b["engine"], b["path"]) for b in d["browser"]} == expected,
        "browser matrix",
    )
    for b in d["browser"]:
        route = b["path"]
        allowed = {route, *graph["closure"][route]}
        seen = set(b["requests"])
        required = {route, "/" + p.CSS, "/" + p.JS}
        if route in {"/studie/", "/galerie/", "/journal/"}:
            required.add("/wide.webp")
        if route == "/studie/":
            required.update(("/blue.webp", "/clip.webm"))
        if route == "/schrift/":
            required.add("/sample.woff2")
        need(
            len(b["requests"]) == len(seen) and required <= seen <= allowed,
            "missing required HTTP resource " + route,
        )
        need(set(b["unseen"]) == set(graph["closure"][route]) - seen, "unseen coverage")
        need({t["path"] for t in b["transfers"]} == seen, "transfer coverage")
        need(
            not b["internalBlobs"]
            or (
                b["engine"] == "webkit"
                and route == "/studie/"
                and set(b["internalBlobs"]) == {"image"}
            ),
            "blob scope",
        )
        for t in b["transfers"]:
            key = t["path"][1:] + ("index.html" if t["path"].endswith("/") else "")
            body = (site / key).read_bytes()
            need(
                t["sourceHash"] == sha(body)
                and isinstance(t["size"], int)
                and t["size"] > 0
                and re.fullmatch("[a-f0-9]{64}", t["responseHash"]),
                "source/response record",
            )
            need(t["encoding"] in ("identity", "gzip"), "encoding")
            if key.endswith((".webp", ".woff2", ".webm")):
                need(t["encoding"] == "identity", "binary encoding")
            # Static binary payloads are not transformed by the loopback server.
            if key.endswith((".webp", ".woff2", ".webm")):
                if t["status"] == 206:
                    m = re.fullmatch(r"bytes=(\d+)-(\d*)", t["range"] or "")
                    need(m is not None, "range syntax")
                    first = int(m[1])
                    last = min(len(body) - 1, int(m[2] or len(body) - 1))
                    need(0 <= first <= last < len(body), "range bounds")
                    body = body[first : last + 1]
                else:
                    need(t["status"] == 200 and t["range"] is None, "binary status")
                need(
                    t["size"] == len(body) and t["responseHash"] == sha(body),
                    "binary response mismatch",
                )
            else:
                need(t["status"] == 200 and t["range"] is None, "text status")
                if key.endswith(".html"):
                    body = body.replace(
                        b"https://portfolio.invalid", b"https://stage.invalid"
                    )
                if t["encoding"] == "gzip":
                    body = p.transport_gzip(body)
                need(
                    t["responseHash"] == sha(body) and t["size"] == len(body),
                    "transformed response mismatch",
                )
            need(t["cache"] == "private, no-store", "cache")
    need(len(d["responsive"]) == 12, "DPR scope")
    combos = set(
        itertools.product(
            ("chromium", "firefox", "webkit"), ("/galerie/", "/journal/"), (1, 2)
        )
    )
    for b in d["responsive"]:
        k = (b["engine"], b["path"], b["dpr"])
        need(k in combos and b["width"] == 360, "DPR identity")
        combos.remove(k)
        wanted = "/blue.webp" if b["dpr"] == 1 else "/wide.webp"
        need(
            b["selected"] == wanted
            and b["pixels"] > 0
            and any(t["path"] == wanted for t in b["transfers"]),
            "srcset selection",
        )
        for t in b["transfers"]:
            path = t["path"]
            need(path in [b["path"], *graph["closure"][b["path"]]], "responsive path")
            key = path[1:] + ("index.html" if path.endswith("/") else "")
            raw = (site / key).read_bytes()
            need(
                t["sourceHash"] == sha(raw)
                and t["status"] == 200
                and t["range"] is None
                and t["encoding"] in ("identity", "gzip"),
                "responsive source",
            )
            if key.endswith(".html"):
                raw = raw.replace(
                    b"https://portfolio.invalid", b"https://stage.invalid"
                )
            if t["encoding"] == "gzip":
                raw = p.transport_gzip(raw)
            need(
                t["responseHash"] == sha(raw) and t["size"] == len(raw),
                "responsive bytes",
            )
    plan = d["plan"]
    need(
        set(plan["allow"]) == set(graph["files"])
        and len(plan["allow"]) == len(graph["files"])
        and plan["slots"] == ["A", "B", "A"]
        and plan["diff"] == ["robots.txt"]
        and plan["maintenance"] is True
        and plan["restore"] is True,
        "rollout scope",
    )
    rows = (
        rows
        if rows is not None
        else list(
            csv.DictReader((folder / "url_matrix.csv").open(encoding="utf-8-sig"))
        )
    )
    verify_routes(rows)
    return {
        "playback": d["playback"],
        "files": len(graph["files"]),
        "edges": len(graph["edges"]),
        "browser_records": len(d["browser"]),
        "transfers": sum(len(b["transfers"]) for b in d["browser"]),
        "route_rows": len(rows),
    }


if __name__ == "__main__":
    print(
        json.dumps(
            verify(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None), indent=2
        )
    )
