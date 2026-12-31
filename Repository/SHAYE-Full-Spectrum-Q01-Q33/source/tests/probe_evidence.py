"""Run against an extracted original 0.7.0 review. Mutate copies only."""

import json, shutil, tempfile, subprocess, sys
from pathlib import Path
from verify_evidence_candidate import verify

root = Path(sys.argv[1]).resolve()
source = root / "review"
old = root / "tests/evidence07.py"
cases = [
    (
        "visual_duplicate",
        "visual",
        lambda d: d.__setitem__(slice(None), [d[0]] * len(d)),
    ),
    (
        "browser_contradiction",
        "browser",
        lambda d: d[0].update(overflow=500, errors=["test error"]),
    ),
    (
        "budget_exceeded",
        "performance07",
        lambda d: d[0]["after"].update(transferSize=999999999),
    ),
    ("studio_invalid", "studio", lambda d: d[2].update(surface="fake", width=0)),
    ("graph_duplicate", "graph07", lambda d: d.update(blocked=["same"] * 18)),
    (
        "focus_hidden",
        "focus07",
        lambda d: d[0]["geometry"].update(clear=False, focus=False),
    ),
    ("smoke_http500", "smoke", lambda d: d[0].update(status=500)),
    ("private_http200", "nojs", lambda d: d["privateExclusions"][0].update(status=200)),
]
current = Path(__file__).with_name("evidence07.py")


def gate(folder):
    return subprocess.run(
        [sys.executable, "-BO", str(current), str(folder)], check=False, capture_output=True
    )


assertion = []
with tempfile.TemporaryDirectory() as t:
    p = Path(t) / "review"
    shutil.copytree(source, p)
    verify(p)
    gate(p).check_returncode()
    for name, file, mutate in cases:
        f = p / (file + ".json")
        raw = f.read_bytes()
        d = json.loads(raw)
        mutate(d)
        f.write_text(json.dumps(d))
        a = subprocess.run(
            [sys.executable, str(old), str(p)], check=False, capture_output=True
        ).returncode
        attempt = gate(p)
        if attempt.returncode != 1 or b"ValueError:" not in attempt.stderr:
            raise RuntimeError(name)
        try:
            verify(p)
            rejected = False
            detail = "accepted"
        except (ValueError, KeyError, TypeError) as e:
            rejected = True
            detail = str(e)
        finally:
            f.write_bytes(raw)
        assertion.append(
            dict(
                case=name,
                original_exit=a,
                candidate_rejected=rejected,
                canonical_exit=attempt.returncode,
                detail=detail,
            )
        )
    verify(p)
print(json.dumps(assertion, indent=2))
sys.exit(
    0
    if all(x["original_exit"] == 0 and x["candidate_rejected"] for x in assertion)
    else 1
)
