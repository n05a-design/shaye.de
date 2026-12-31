"""Private, isolated browser checks with durable per-process outcomes."""
import json
import os
import subprocess
import sys
import tempfile
import shutil
from contextlib import contextmanager
from pathlib import Path
from qa_checks_runtime import StaticServer, ROOT


@contextmanager
def study_preview():
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "preview"
        subprocess.run([sys.executable, ROOT / "variants/build.py"], cwd=ROOT, check=True,
                       env=dict(os.environ, SHAYE_STUDIES=str(stage)))
        for key in ("media", "_astro"):
            shutil.move(stage / "R" / key, stage / "E" / key)
        with StaticServer(stage / "E") as origin:
            yield origin


def regress(site, out):
    folder = Path(tempfile.mkdtemp(dir=out, prefix="regression-"))
    results = {}
    report = out / "regression.json"
    with StaticServer(site) as url, study_preview() as preview:
        for name, args in {
            "df_index": [site.parent, folder, url],
            "df_geometry": [url, folder],
            "df_ink": [url, folder],
            "verify_rc1": [],
        }.items():
            results[name] = {"status": "RUNNING", "folder": folder.name}
            report.write_text(json.dumps(results, indent=2))
            with (folder / (name + ".log")).open("w") as log:
                code = subprocess.call([sys.executable, ROOT / "tests" / (name + ".py"), *args],
                    env=dict(os.environ, SHAYE_RESULTS=str(folder), SHAYE_BASE_PRIVATE=url,
                             SHAYE_BASE_PREVIEW=preview), stdout=log, stderr=subprocess.STDOUT)
            results[name].update(status="PASS" if code == 0 else "FAIL", exitCode=code)
            report.write_text(json.dumps(results, indent=2))
    return all(r["status"] == "PASS" for r in results.values())
