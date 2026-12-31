"""Offline robots/canonical test with fixture content, no owner grant or upload."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from test_public_release import fixture, PROFILE, select
from snapshot import render_pair
from synthetic10 import graph, need


def check():
    for indexing in (False, True):
        profile = PROFILE | {"origin": "https://shaye.de", "indexing": indexing}
        files, manifest = select(fixture(), profile)
        site, result = render_pair(files, manifest, public_profile=profile)
        need((site.parent.parent/"PENDING").is_file(), "not a release")
        need(not (site.parent/"manifest.json").exists(), "unexpected authority")
        try:
            graph(site, set(manifest["routes"]), public_origin=profile["origin"], indexing=not indexing)
        except ValueError:
            print("PASS wrong indexing rejected", indexing)
        else:
            raise RuntimeError("indexing mismatch")
        print("PASS offline fixture", indexing, len(result["outputs"]), "files")


if __name__ == "__main__":
    check()
