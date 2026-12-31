"""Median comparison and explicit lab budgets. No real user metrics."""

from pathlib import Path
from statistics import median
import json, itertools
from lab07 import profiles, routes

root = Path(".local")
metrics = ("transferSize", "encodedBodySize", "lcp", "cls", "themeFrameMs")
keys = list(itertools.product(profiles, routes, ("cold", "warm")))


def checked(path):
    d = json.loads(path.read_text())
    if d["profiles"] != {k: list(v) for k, v in profiles.items()}:
        raise ValueError("profiles changed")
    groups = {k: [] for k in keys}
    for r in d["rows"]:
        groups[r["profile"], r["route"], r["cache"]].append(r)
    if any(
        sorted(r["repeat"] for r in group) != [0, 1, 2] for group in groups.values()
    ):
        raise ValueError("missing or duplicate samples")
    return d["chromium"], {
        k: {
            m: median(r[m] for r in grp)
            if all(r.get(m) is not None for r in grp)
            else None
            for m in metrics
        }
        for k, grp in groups.items()
    }


b, before = checked(root / "lab-before.json")
a, after = checked(root / "lab-after.json")
if b != a:
    raise ValueError("browser changed")
rows = []
for k in keys:
    limits = dict(
        transferSize=10000
        if k[2] == "warm"
        else (420000 if k[0] == "mobile" else 650000),
        lcp=1500,
        cls=0.1,
        themeFrameMs=120,
    )
    missing = [m for m in metrics if after[k][m] is None or before[k][m] is None]
    exceeded = [
        m for m, val in limits.items() if m not in missing and after[k][m] > val
    ]
    rows.append(
        dict(
            profile=k[0],
            route=k[1],
            cache=k[2],
            before=before[k],
            after=after[k],
            limits=limits,
            missing=missing,
            exceeded=exceeded,
        )
    )
    if k[2] == "cold":
        print(
            k[0],
            k[1],
            *[
                f"{before[k][m]:.3f} → {after[k][m]:.3f}" if m not in missing else "n/a"
                for m in metrics
            ],
        )
(root / "performance07.json").write_text(json.dumps(rows, indent=2))
if any(r["missing"] or r["exceeded"] for r in rows):
    raise SystemExit("PARTIAL: check budgets or missing data")
print("PASS 20 lab profiles, 120 measurements")
