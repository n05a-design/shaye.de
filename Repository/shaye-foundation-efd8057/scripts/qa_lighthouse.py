"""Run local Lighthouse against the private loopback origin."""
import json
import subprocess
import sys
from pathlib import Path
from qa_checks_runtime import CORE_7_ROUTES, StaticServer


def audit(site, folder, executable):
    folder.mkdir()
    outcomes = {}
    with StaticServer(site) as origin:
        for route in CORE_7_ROUTES:
            for profile in ("desktop", "mobile"):
                name = (route.strip("/") or "home") + "-" + profile
                target = folder / (name + ".json")
                with (folder / (name + ".log")).open("w") as log:
                    result = subprocess.run([executable, origin + route, "--quiet", "--output=json",
                        "--output-path=" + str(target), "--no-enable-error-reporting",
                        "--chrome-flags=--headless --disable-background-networking --disable-sync --no-first-run",
                        *(["--preset=desktop"] if profile == "desktop" else [])],
                        stdout=log, stderr=subprocess.STDOUT, check=False)
                data = json.loads(target.read_bytes()) if target.exists() else {}
                outcomes[name] = dict(exit=result.returncode, error=data.get("runtimeError"),
                    version=data.get("lighthouseVersion"), agent=data.get("userAgent"),
                    scores={k:v["score"] for k,v in data.get("categories", {}).items()})
                (folder / "summary.json").write_text(json.dumps(outcomes, indent=2))
    return all(not v["exit"] and not v["error"] and v["scores"] for v in outcomes.values())


if __name__ == "__main__":
    sys.exit(not audit(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]))
