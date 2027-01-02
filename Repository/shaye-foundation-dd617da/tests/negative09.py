"""Reproduce the nine independent probes against the current release contract."""

from pathlib import Path
import copy, csv, json, sys, shutil, tempfile, subprocess
from release09 import verify, verify_transport

if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
    folder = Path(sys.argv[1])
else:
    # Preserve historical receipts. Fresh runs use a separate evidence folder.
    folder = Path(tempfile.mkdtemp(prefix="negative09-", dir=".local")) / ".local"
    folder.mkdir()
    shutil.copyfile(".local/url_matrix.csv", folder / "url_matrix.csv")
    subprocess.run([sys.executable, "-B", "tests/distribution08.py", str(folder)],
                   stdout=sys.stderr, check=True)
d = json.loads((folder / "distribution08.json").read_text())
rows = list(csv.DictReader((folder / "url_matrix.csv").open(encoding="utf-8-sig")))


def check(data, rows):
    checker = verify_transport if "--transport-only" in sys.argv else verify
    return checker(".", folder=folder, data=data, rows=rows)


control = check(d, rows)


def empty(x):
    b = x["browser"][0]
    b.update(requests=[], transfers=[], unseen=x["graph"]["closure"][b["path"]])


def font(x):
    b = next(v for v in x["browser"] if v["path"] == "/schrift/")
    b["requests"].remove("/sample.woff2")
    b["transfers"] = [t for t in b["transfers"] if t["path"] != "/sample.woff2"]
    b["unseen"].append("/sample.woff2")


def wrong(x, path):
    next(t for b in x["browser"] for t in b["transfers"] if t["path"] == path)[
        "responseHash"
    ] = "0" * 64


def swap(x):
    for a, b in zip(
        [r for r in x if r["candidate_host"] == "store.shaye.de"],
        [r for r in x if r["candidate"] == "410"],
        strict=False,
    ):
        a["candidate"], b["candidate"] = b["candidate"], a["candidate"]


def unrelated(x):
    next(
        r
        for r in x
        if r["candidate"] == "301" and r["candidate_target"] == "/jennifer-subke/"
    )["candidate_target"] = "/oase/"


blocked = {}
for key, mutate in {
    "empty_home_http": empty,
    "missing_font_http": font,
    "graph_edge_removed": lambda x: x["graph"]["edges"].pop(),
    "invented_negative_ids": lambda x: x.update(denied=list(map(str, range(26)))),
    "wrong_binary_response_hash": lambda x: wrong(x, "/clip.webm"),
    "unmanifested_plan_path": lambda x: x["plan"]["allow"].append("private.txt"),
    "wrong_text_hash": lambda x: wrong(x, "/"),
    "wrong_dpr": lambda x: x["responsive"][0].update(dpr=7),
    "protected_store_410_swap": swap,
    "unrelated_301_target": unrelated,
    "rights_without_review": lambda x: x[0].update(rights="cleared"),
}.items():
    a, b = copy.deepcopy(d), copy.deepcopy(rows)
    mutate(b if mutate in [swap, unrelated] or key == "rights_without_review" else a)
    try:
        check(a, b)
    except ValueError as e:
        blocked[key] = str(e)
    else:
        raise RuntimeError(key)
print(json.dumps(dict(control=control, denied=blocked), indent=2))
