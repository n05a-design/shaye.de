"""Private build and report binding. Never issue or accept publication authority."""
import json
import subprocess
import sys
import time
from pathlib import Path

from synthetic10 import ROOT, digest, need, read_tree, sha


def identity(site):
    receipt = site.parent / "manifest.json"
    manifest = json.loads(receipt.read_bytes())
    actual = {name: digest(raw) for name, raw in read_tree(site).items()}
    need(actual and actual == manifest["outputs"], "output identity")
    need(manifest["profile"] == "PRIVATE_STATIC" and manifest["release"] == "HOLD", "private HOLD only")
    need(sha(manifest["snapshot"]) == manifest["source"]["snapshot"], "snapshot identity")
    return dict(snapshot=manifest["source"]["snapshot"], content=manifest["snapshot"]["source"],
                manifest=digest(receipt.read_bytes()), output=sha(actual), files=len(actual))


def real_pair(out):
    builds = []
    for i in (1, 2):
        start = time.monotonic()
        result = subprocess.run([sys.executable, "-B", "scripts/release_e.py", "PRIVATE_STATIC"],
                                cwd=ROOT, capture_output=True, text=True, check=False)
        (out / f"private-{i}.log").write_text(result.stdout + result.stderr)
        result.check_returncode()
        site = Path(result.stdout.strip().splitlines()[-1])
        values = identity(site)
        receipt = (site.parent / "manifest.json").read_bytes()
        (out / f"manifest-{i}.json").write_bytes(receipt)
        outputs = json.loads(receipt)["outputs"]
        (out / f"SHA256SUMS-{i}").write_text("".join(f"{h}  {k}\n" for k,h in sorted(outputs.items())))
        builds.append(dict(identity=values, seconds=time.monotonic()-start,
                           size=sum((site / k).stat().st_size for k in outputs)))
    need(builds[0]["identity"] == builds[1]["identity"], "different real builds")
    (out / "private-builds.json").write_text(json.dumps(builds, indent=2))
    return site


def validate_metrics(site, report):
    from qa_checks_runtime import all_routes, CORE_7_ROUTES
    need(identity(site) == report["identity"], "different product")
    routes = report["routes"]
    need(set(routes) == set(all_routes(site)), "route coverage")
    for route, profiles in routes.items():
        need(set(profiles) == {"desktop-cold","desktop-warm","mobile-cold","mobile-warm"}, "profiles")
        for key, data in profiles.items():
            need(data["browser"] and data["profile"]["mobile"] == key.startswith("mobile")
                 and data["profile"]["warm"] == key.endswith("warm"), "profile")
            need(len(data["samples"]) >= (5 if route in CORE_7_ROUTES else 3), "samples")
            for sample in data["samples"]:
                need(sample["networkRequests"] and sample["resources"] and sample["observedUntil"] >= 1000,
                     "metrics incomplete")
                for prop in ("transferSize", "encodedBodySize", "decodedBodySize"):
                    need(sample[prop] == sum(x[prop] for x in sample["resources"]), "timing sum")
