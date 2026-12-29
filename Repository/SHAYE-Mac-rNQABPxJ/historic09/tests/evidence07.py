"""Refuse incomplete review evidence even when a test process exited normally."""

from pathlib import Path
import sys, json

folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".local")
from verify_evidence_candidate import verify
summary = {"raw":verify(folder)}


def load(name):
    return json.loads((folder / (name + ".json")).read_text())


def gate(name, rows, n, condition):
    if len(rows) != n or not all(condition(r) for r in rows):
        raise ValueError(f"{name} failed or incomplete (expected {n})")
    summary[name] = dict(expected=n, passed=n)


for name, n in [("browser", 234), ("smoke", 51), ("feature_checks", 65)]:
    gate(name, load(name), n, lambda r: r["result"] == "PASS")
gate("nojs", load("nojs")["routes"], 51, lambda r: r["result"] == "PASS")
gate("visual", load("visual"), 1008, lambda r: r["pass"] is True)
gate("focus07", load("focus07"), 30, lambda r: r["ok"] is True)
for name in ["focus-r06", "focus-r06-private"]:
    gate(name, load(name)["rows"], 36, lambda r: r["ok"] is True)
gate("merge07", load("merge07"), 10, lambda r: r["pass"] is True)
gate("r05-final", load("r05-final"), 14, lambda r: r["expected_met"] is True)
gate("graph07", load("graph07")["blocked"], 18, lambda r: isinstance(r, str) and r)
gate(
    "performance07",
    load("performance07"),
    20,
    lambda r: not r["missing"] and not r["exceeded"],
)
gate(
    "studio",
    load("studio"),
    39,
    lambda r: (
        r.get("editor") == "PASS"
        or (r.get("scope") == "readonly" and r.get("api") == "PASS")
        or ("surface" in r and "width" in r)
    ),
)
gate(
    "glide07",
    [load("glide07")],
    1,
    lambda r: (
        r["local_upstream_blob_check"] == "PASS"
        and r["skill_pairs"] == 4
        and r["source_count"] == 17
        and r["transfer_count"] == 17
    ),
)
print(json.dumps(summary, indent=2))
