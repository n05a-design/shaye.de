"""Loopback-free deployment rehearsal. Only the pinned synthetic public profile."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from synthetic10 import ROOT, digest, need, read_tree
from public_release import validate_output
from test_public_release import SCOPE
from test_public_release import PROFILE
from synthetic10 import graph


def verify(tree, expected):
    need({k: digest(v) for k,v in read_tree(tree).items()} == expected, "deployment bytes")


def exercise(site):
    grant = json.loads((ROOT / "tests/public-fixture.json").read_bytes())
    record = json.loads((site.parent / "manifest.json").read_bytes())
    need(record["profile"] == SCOPE and record["release"] == "HOLD"
         and not (site.parent.parent / "PENDING").exists(), "synthetic release only")
    result = graph(site, set(record["snapshot"]["routes"]), public_origin=PROFILE["origin"])
    validate_output(site, result, grant["outputs"])
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        # Invented siblings outside the switchable portfolio root.
        for name in ("app-a", "app-b", "app-c"):
            (base/name).mkdir()
            (base/name/"index.html").write_bytes(name.encode())
        sentinels = {k:v for k,v in read_tree(base).items()}
        old = base/"old"
        old.mkdir()
        (old/"index.html").write_bytes(b"synthetic previous version")
        previous = {"index.html": digest(b"synthetic previous version")}
        backup = base/"backup"
        shutil.copytree(old, backup)
        verify(backup, previous)
        active = base/"active"

        def switch(slot, expected):
            verify(base/slot, expected)
            pointer = base/"pointer.tmp"
            pointer.write_text(slot, encoding="utf-8")
            os.replace(pointer, active)
            verify(base/active.read_text(), expected)
            for name, body in sentinels.items():
                need((base/name).read_bytes() == body, "sibling changed")

        def failed(slot):
            try:
                switch(slot, grant["outputs"])
            except ValueError:
                need(active.read_text()=="old", "active changed")
                verify(old, previous)
                print("BLOCKED",slot)
                return
            raise RuntimeError("unverified install")

        switch("old", previous)
        (base/"interrupted").mkdir()
        shutil.copyfile(site/"index.html",base/"interrupted/index.html")
        failed("interrupted")
        shutil.copytree(site,base/"corrupt")
        (base/"corrupt/index.html").write_bytes(b"changed")
        failed("corrupt")
        shutil.copytree(site,base/"extra")
        (base/"extra/unexpected.txt").write_text("extra")
        failed("extra")
        shutil.copytree(site,base/"new")
        switch("new", grant["outputs"])
        switch("old", previous)
        shutil.copytree(backup,base/"restored")
        switch("restored", previous)
        shutil.copytree(site,base/"retry")
        switch("retry", grant["outputs"])
        print("PASS install, rollback, restore and reinstall",len(grant["outputs"]),"files",len(sentinels),"siblings")


if __name__ == "__main__":
    exercise(Path(sys.argv[1]))
