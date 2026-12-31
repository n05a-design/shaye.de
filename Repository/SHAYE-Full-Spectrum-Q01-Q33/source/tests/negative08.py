"""Run the integrated gate under -O against mutated copies of current results."""

import tempfile, sys, json, subprocess
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else ".local")
cases = [
    ("visual", lambda x: x.pop()),
    ("feature_checks", lambda x: x[0].update(skipped=True)),
    ("browser", lambda x: x[0].update(axe=["violation"])),
    ("browser", lambda x: x[0].update(route="/unknown/")),
    ("lab-after", lambda x: x["rows"][0].update(cls=float("nan"))),
    ("lab-before", lambda x: x["rows"][0].update(resources=[])),
    ("smoke", lambda x: x.clear()),
    ("focus07", lambda x: x[0]["geometry"].pop("clear")),
    ("nojs", lambda x: x["privateExclusions"][0].update(status=200)),
]


def run(folder):
    return subprocess.run(
        [sys.executable, "-BO", "tests/evidence07.py", str(folder)], check=False, capture_output=True
    )


with tempfile.TemporaryDirectory() as t:
    folder = Path(t)
    for name in "browser smoke feature_checks visual focus07 focus-r06 focus-r06-private merge07 r05-final performance07 nojs studio graph07 lab-before lab-after glide07".split():
        f = name + ".json"
        (folder / f).write_bytes((src / f).read_bytes())
    run(folder).check_returncode()
    for n, mutate in cases:
        path = folder / (n + ".json")
        prev = path.read_bytes()
        data = json.loads(prev)
        mutate(data)
        path.write_text(json.dumps(data))
        try:
            result = run(folder)
            if result.returncode != 1 or not any(
                k in result.stderr for k in [b"ValueError:", b"KeyError:"]
            ):
                raise RuntimeError(n)
        finally:
            path.write_bytes(prev)
    run(folder).check_returncode()
print("PASS 9 additional evidence mutations under -O")
