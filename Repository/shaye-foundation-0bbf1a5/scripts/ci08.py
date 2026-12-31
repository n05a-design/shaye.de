"""Offline after provision. Run in an isolated source export, never deploy."""

import sys, subprocess, shutil, os
from pathlib import Path


def run(*args):
    subprocess.run(args, check=True)


py = sys.executable
if not Path("fixture/catalog.json").is_file():
    raise RuntimeError("synthetic fixture required")
if any(k.startswith("SHAYE_") for k in os.environ):
    raise RuntimeError("unexpected override")
# Review packages must validate their immutable evidence before any runner writes.
if Path("review").exists() or Path("SHA256SUMS.txt").exists():
    from archive09 import validate

    validate(Path.cwd())
    for test in ("evidence07", "receipt08", "negative08", "routes08", "negative09"):
        run(py, "-BO", "tests/" + test + ".py", "review")
run(shutil.which("npm"), "run", "build:fixture")
for file in [
    "verify_kit",
    "test_design_kit",
    "verify_glide_governance",
    "test_governance_r06",
    "test_graph07",
    "distribution08",
    "rollout09",
    "projection09",
    "archive09_test",
]:
    run(py, "-B", "tests/" + file + ".py")
for file in ["probe_merge", "generations07", "test_boundary", "test_release_policy"]:
    run(shutil.which("node"), "tests/" + file + ".mjs", ".")
if subprocess.run([shutil.which("node"), "scripts/release.mjs"], check=False).returncode != 2:
    raise RuntimeError("HOLD")
run("gitleaks", "dir", "dist-fixture", "--no-banner", "--redact=100")
print("PASS local fixture pipeline")
