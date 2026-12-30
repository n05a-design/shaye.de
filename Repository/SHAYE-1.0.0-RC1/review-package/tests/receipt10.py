"""Recompute R10 usage IDs and reject inconsistent offline receipts under -O."""
import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from synthetic10 import ROOT, inputs, claims
from evidence10 import qualify, sha

base = Path(sys.argv[1])
report = json.loads((base / "synthetic10.json").read_bytes())
receipt = json.loads((base / "receipt10.json").read_bytes())
uses = claims(inputs())
qualify(ROOT, report, receipt, uses)


def reject(matrix, proof):
    try:
        qualify(ROOT, matrix, proof, uses)
    except ValueError:
        return
    raise RuntimeError("invalid receipt accepted")


for field in ("report", "runner", "run"):
    reject(report, receipt | {field: "0" * 64})
for field in ("denied", "resources", "http", "failed", "font"):
    bad = copy.deepcopy(report)
    if field == "denied":
        bad[field][0] = bad[field][1]
    elif field == "failed":
        next(iter(bad["resources"].values()))["failed"].append("/")
    elif field == "font":
        case = next(c for c in bad["cases"] if not c["js"] and any(
            x.endswith(".woff2") for x in c["completed"]))
        case["completed"].remove(next(x for x in case["completed"] if x.endswith(".woff2")))
    else:
        bad[field].popitem()
    reject(bad, receipt | {"report": sha(bad)})
print("PASS receipt10, 8 mutations, HOLD")
