"""Local failure injection using only disposable synthetic runs."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from public_release import check_grant, read_authority
from release_manifest import commit, workspace
from synthetic10 import ROOT, digest, need, sha
from test_public_release import fixture, select, PROFILE, SCOPE
from snapshot import render_pair


def denied(label, callback):
    try:
        callback()
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("BLOCKED", label)
        return
    raise RuntimeError(label)


def new_run(root):
    path = workspace(root, "test-") / "b" / "dist"
    path.mkdir(parents=True)
    (path / "index.html").write_bytes(b"fixture")
    return path


def test():
    grant = json.loads((ROOT / "tests/public-fixture.json").read_bytes())
    record = dict(release="HOLD", outputs={"index.html": digest(b"fixture")})
    with tempfile.TemporaryDirectory(dir=ROOT/".local") as tmp:
        root = Path(tmp)
        (root/".local").mkdir()
        site = new_run(root)
        commit(site, record)
        target = site.parent / "manifest.json"
        before = target.read_bytes()
        denied("overwrite", lambda: commit(site, record))
        need(target.read_bytes() == before, "prior receipt")
        for error in ("fsync", "link"):
            path = new_run(root)
            with patch("release_manifest.os."+error, side_effect=OSError("interruption")):
                denied(error, lambda *, path=path: commit(path, record))
            need(not (path.parent/"manifest.json").exists() and (path.parent.parent/"PENDING").is_file(), error)
        path = new_run(root)
        proc = subprocess.run([sys.executable, "-B", "-c", """
import os,sys,json
from pathlib import Path
sys.path.insert(0,'scripts')
from release_manifest import commit
def kill(fd): os._exit(71)
os.fsync=kill
commit(Path(sys.argv[1]), json.loads(sys.argv[2]))
""", str(path), json.dumps(record)], check=False, cwd=ROOT)
        need(proc.returncode == 71 and not (path.parent/"manifest.json").exists()
             and (path.parent.parent/"PENDING").is_file(), "interrupted process")
        print("PASS interrupted process")
        path = new_run(root)
        (path/"index.html").write_bytes(b"changed")
        denied("changed bytes", lambda: commit(path, record))
        need(not (path.parent/"manifest.json").exists(), "unexpected commit")
        files, manifest = select(fixture(), PROFILE)
        with patch("snapshot.ROOT", root), patch("snapshot.render", side_effect=OSError("failed build")):
            denied("failed renderer", lambda: render_pair(files, manifest, public_profile=PROFILE))
        failed = list((root/".local").glob("snapshot-*/PENDING"))
        need(len(failed)==1 and not list(failed[0].parent.rglob("manifest.json")), "failed run")
        if os.name == "posix":
            pin, evidence = root/"pin", root/"grant"
            pin.write_text(sha(grant))
            evidence.write_text(json.dumps(grant))
            pin.chmod(0o600)
            evidence.chmod(0o600)
            def validate():
                check_grant(*read_authority(pin, evidence), SCOPE)
            validate()
            pin.chmod(0o644)
            denied("permissions", validate)
            pin.chmod(0o600)
            pin.write_text("0"*64)
            denied("rotation", validate)
            pin.unlink()
            denied("missing pin", validate)
            pin.write_text(sha(grant))
            pin.chmod(0o600)
            validate()
            evidence.write_text(json.dumps(grant | {"revoked": True}))
            pin.write_text(sha(grant | {"revoked": True}))
            denied("revocation", validate)
            print("PASS synthetic pin restore")
        need(target.read_bytes()==before, "preserved release")
    with ThreadPoolExecutor(max_workers=2) as pool:
        def run(_):
            output = subprocess.check_output([sys.executable, "-B", "scripts/release_e.py",
                                              "SYNTHETIC_ONLY"], cwd=ROOT, text=True)
            return Path(output.splitlines()[-1])
        a,b = list(pool.map(run, range(2)))
        need(a != b and (a.parent/"manifest.json").read_bytes() == (b.parent/"manifest.json").read_bytes()
             and not any((s.parent.parent/"PENDING").exists() for s in (a,b)), "isolation")
        print("PASS two parallel isolated builds")


if __name__ == "__main__":
    test()
