"""Rebuild twice and compare exact private output bytes."""
import hashlib
import json
import subprocess
import shutil
from pathlib import Path


def build():
    subprocess.run([shutil.which("npm"), "run", "build"], check=True)
    return [{"file": p.relative_to("dist").as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(Path("dist").rglob("*")) if p.is_file()]


first, second = build(), build()
if first != second:
    raise RuntimeError("Private build digests differ")
data = dict(version=json.loads(Path("package.json").read_text())["version"], fileCount=len(first),
            htmlPages=len(list(Path("dist").rglob("*.html"))), identicalSecondBuild=True, files=first)
Path(".local/build_manifest.json").write_text(json.dumps(data,indent=2))
print("Byte-identical", len(first))
