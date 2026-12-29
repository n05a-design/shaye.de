"""Cross-check scoped run provenance. Never infer execution from this receipt alone."""

import json, sys, hashlib, subprocess, uuid, re, itertools
from pathlib import Path
from verify_evidence_candidate import verify, req

folder = Path(sys.argv[1])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def get(name):
    return json.loads((folder / (name + ".json")).read_text())


verify(folder)
raw = "browser smoke feature_checks visual focus07 focus-r06 focus-r06-private merge07 r05-final performance07 nojs studio graph07 lab-before lab-after glide07 distribution08 quality08 routes08 versions r08integrated negative09 rollout09 rift09 scope09 prior08 gallery-before gallery-after".split()
files = {n: sha(folder / (n + ".json")) for n in raw}
inputs = [
    "tests/evidence_contract_070.json",
    "tests/inputs08.sha256",
    "tests/synthetic07.json",
    "tests/approval07.json",
    "package-lock.json",
    "requirements.txt",
]
runners = [
    "tests/" + s + ".py"
    for s in "browser visual nojs focus07 focus_r06 studio_browser lab07 lab_compare07 evidence07 verify_evidence_candidate routes08 distribution08 quality08 release09 negative09 rollout09 rift09 gallery08 probe_evidence negative08 test_graph07".split()
] + ["tests/probe_merge.mjs", "scripts/public08.py", "scripts/repeat_build.py"]
manifest = folder / (
    "build_manifest.json" if folder.name == ".local" else "build-manifest.json"
)
build = json.loads(manifest.read_text())
req(
    build["identicalSecondBuild"] is True
    and build["version"] == "0.9.0"
    and build["htmlPages"] == 51
    and len({x["file"] for x in build["files"]}) == build["fileCount"],
    "build",
)
if "--record" in sys.argv:
    req(folder == Path(".local"), "private recording only")
    for x in build["files"]:
        req(sha(Path("dist") / x["file"]) == x["sha256"], "dist mismatch")
    req((folder / "all08").read_text().strip() == "COMPLETE", "runner completion")
    receipt = dict(
        run=(folder / "run08id").read_text().strip(),
        app=(folder / "run08head").read_text().strip(),
        runnerCommit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        catalog=sha(folder / "catalog.json"),
        baseline=get("prior08")["app"],
        inherited=["lab-before", "gallery-before", "r08integrated"],
        files=files,
        build=sha(manifest),
        inputs={p: sha(Path(p)) for p in inputs + runners},
    )
    (folder / "receipt08.json").write_text(json.dumps(receipt, indent=2))
r = get("receipt08")
req(
    uuid.UUID(r["run"]).version == 4
    and all(
        re.fullmatch("[a-f0-9]{64}", r[k]) for k in ["app", "runnerCommit", "catalog"]
    ),
    "identity",
)
req(
    r["files"] == files
    and r["build"] == sha(manifest)
    and r["inputs"] == {p: sha(Path(p)) for p in inputs + runners},
    "receipt mismatch",
)
d = get("distribution08")
expected = set(
    itertools.product(
        ("chromium", "firefox", "webkit"),
        ("/", "/studie/", "/galerie/", "/journal/", "/schrift/"),
    )
)
req(
    len(d["browser"]) == 15
    and {(x["engine"], x["path"]) for x in d["browser"]} == expected
    and len(set(d["denied"])) == len(d["denied"]) == 26,
    "distribution",
)
req(
    len(get("r08integrated")) == 8
    and all(
        x["candidate_rejected"] is True
        and x["original_exit"] == 0
        and x["canonical_exit"] == 1
        for x in get("r08integrated")
    ),
    "probes",
)
req(
    len(get("routes08")["denied"]) == 11 and get("routes08")["activated"] == 0,
    "routing",
)
prior = get("prior08")
req(
    r["baseline"] == prior["app"]
    and prior["files"]["lab-after"] == files["lab-before"]
    and prior["run"] != r["run"],
    "baseline identity",
)
req(
    {x["case"] for x in get("r08integrated")}
    == set(
        "visual_duplicate browser_contradiction budget_exceeded studio_invalid graph_duplicate focus_hidden smoke_http500 private_http200".split()
    ),
    "original probes",
)
for name in ["gallery-before", "gallery-after"]:
    rows = get(name)
    req(
        len(rows) == 9
        and {(x["engine"], x["width"]) for x in rows}
        == set(itertools.product(("chromium", "firefox", "webkit"), (320, 768, 1440))),
        name,
    )
    for x in rows:
        s = x["states"]
        req(
            x["shift"] == s["ready"]["y"] - s["initial"]["y"]
            and (abs(x["shift"]) <= 1 if name == "gallery-after" else x["shift"] > 70),
            name,
        )
for x in d["browser"]:
    allowed = {x["path"], *d["graph"]["closure"][x["path"]]}
    req(
        {t["path"] for t in x["transfers"]} == set(x["requests"]) <= allowed,
        "http graph",
    )
    for t in x["transfers"]:
        key = t["path"][1:] + ("index.html" if t["path"].endswith("/") else "")
        req(
            t["sourceHash"] == d["graph"]["files"][key]
            and t["status"] in [200, 206]
            and t["size"] > 0,
            "source",
        )
    if x["path"] == "/studie/":
        req("/clip.webm" in x["requests"], "video coverage")
req(
    d["plan"]["restore"] is True
    and d["plan"]["diff"] == ["robots.txt"]
    and d["plan"]["maintenance"] is True,
    "rollback",
)
from release09 import verify as release_check
from rollout09 import plans

control = release_check(".", folder=folder)
extra = get("negative09")
req(extra["control"] == control and len(extra["denied"]) == 11, "R09 probes")
roll = get("rollout09")
req(
    roll["manifests"] == plans
    and roll["changed"] == ["index.html"]
    and roll["retentionSeconds"] == 3600
    and roll["revokedRollbackBlocked"] is True
    and roll["removed"] == ["previous-chunk.js", "previous-wide.webp", "previous.js"]
    and roll["added"] == sorted(plans["B"].keys() - plans["A"].keys()),
    "slot payload",
)
req(
    roll["maintenance"] == 503
    and roll["restored"] == "A"
    and set(roll["denied"])
    == set(
        "connection partial tamper unknown protected symlink hardlink wrong-root".split()
    )
    and set(roll["parallel"]) == {"A", "B"}
    and min(roll["parallel"].values()) > 0
    and sum(roll["parallel"].values()) == 100,
    "rollout",
)
print("PASS receipt", r["run"])
