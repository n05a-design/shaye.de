"""Package the independently pinned test artifact, never private dist."""

import json, sys, zipfile, tempfile, hashlib
from pathlib import Path
from public08 import ROOT, safe, verify, need

sys.path.insert(0, str(ROOT / "tests"))
from release09 import verify as check

local = ROOT / ".local"
sub = Path((local / "qualified08").read_text())
need(
    sub.resolve().is_relative_to(local.resolve()) and sub.resolve() == sub,
    "isolated root",
)
graph = json.loads((local / "distribution08.json").read_text())["graph"]
need(graph["files"] == verify(sub)["files"], "synthetic output")
check(ROOT, folder=local)
target = local / "SHAYE-V0.9.0-SYNTHETIC_ONLY.zip"
with tempfile.TemporaryDirectory(dir=local) as t:
    tmp = Path(t) / target.name
    with zipfile.ZipFile(tmp, "x", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(graph, indent=2))
        for k in sorted(graph["files"]):
            z.writestr("site/" + k, safe(sub / k))
    check(ROOT, tmp, folder=local)
    tmp.replace(target)
target.with_suffix(".sha256").write_text(
    hashlib.sha256(target.read_bytes()).hexdigest() + "  " + target.name + "\n"
)
print("PASS RC0 synthetic ZIP and HTTP evidence")
