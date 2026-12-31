"""Regression tests for tests/verify_refs.py and Python -O gate safety (D23, D24)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_refs import verify_css_urls, verify_local_refs


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def main() -> None:
    passed = 0
    with tempfile.TemporaryDirectory(prefix="shaye-refs-test-") as d:
        root = Path(d)
        (root / "target").mkdir()
        (root / "target/index.html").write_text('<p id="good">OK</p><a name="old"></a>', encoding="utf8")
        (root / "present.webp").write_bytes(b"x")
        (root / "style.css").write_text(".ok{background:url(/present.webp)}", encoding="utf8")

        html_tests = [
            ("cross-page good", '<a href="/target/#good">OK</a>', 0),
            ("cross-page missing", '<a href="/target/#missing">bad</a>', 1),
            ("same-page good", '<a href="#good">OK</a><p id="good">x</p>', 0),
            ("same-page missing", '<a href="#missing">bad</a>', 1),
            ("named anchor", '<a href="/target/#old">OK</a>', 0),
            ("video poster missing", '<video poster="/missing.webp"></video>', 1),
            ("poster exists", '<video poster="/present.webp"></video>', 0),
            ("srcset missing", '<img src="/present.webp" srcset="/present.webp 16w, /missing.webp 32w">', 1),
            ("external ignored", '<a href="https://example.invalid/foo">external</a>', 0),
            ("query preserved for resolution", '<a href="/target/?q=x#good">OK</a>', 0),
            ("object data missing", '<object data="/missing.pdf"></object>', 1),
            ("encoded fragment", '<a href="/target/#%67ood">OK</a>', 0),
            ("disallowed javascript scheme", '<a href="javascript:alert(1)">bad</a>', 1),
        ]
        for name, html, expected_count in html_tests:
            (root / "index.html").write_text(html, encoding="utf8")
            actual = verify_local_refs(root)
            require(len(actual) == expected_count, f"{name}: got {actual}, expected {expected_count}")
            passed += 1
            print(f"PASS {name}")

        # CSS url() checks
        (root / "index.html").write_text('<link rel="stylesheet" href="/style.css"><style>.a{src:url(/present.webp)}</style>', encoding="utf8")
        require(len(verify_css_urls(root)) == 0, "valid CSS url should pass")
        passed += 1
        print("PASS css url valid")

        (root / "bad.css").write_text(".miss{src:url(/missing-font.woff2)}", encoding="utf8")
        css_errs = verify_css_urls(root)
        require(len(css_errs) == 1, f"expected 1 css error, got {css_errs}")
        passed += 1
        print("PASS css url missing rejected")

        # D24: verify.py MUST fail under `python -O` when given a broken build
        broken_dist = root / "broken_dist"
        (broken_dist / "media").mkdir(parents=True)
        (broken_dist / "index.html").write_text(
            '<!doctype html><html><head><title>Fix</title>'
            '<meta name="description" content="d"><meta name="robots" content="noindex">'
            '<link rel="canonical" href="https://shaye.de/"></head>'
            '<body><main><h1>T</h1><a href="/not-present/">broken</a></main></body></html>',
            encoding="utf8",
        )
        (broken_dist / "sitemap.xml").write_text(
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://shaye.de/</loc></url></urlset>',
            encoding="utf8",
        )
        cat_file = root / "catalog.json"
        cat_file.write_text(json.dumps({"pages": [], "media": {}, "variants": [], "videos": [], "downloads": [], "shots": {}}), encoding="utf8")
        exp_file = root / "expectations.json"
        exp_file.write_text(json.dumps({"version": "test", "htmlRoutes": 1, "videos": 0, "variants": 0, "seriesPhotos": 0, "collectionCounts": {}}), encoding="utf8")
        pol_file = root / "policy.json"
        pol_file.write_text(json.dumps({"approvedFiles": [], "approvedRoutes": [], "approvedAssets": []}), encoding="utf8")

        verify_script = Path(__file__).resolve().parent / "verify.py"
        res = subprocess.run(
            [sys.executable, "-O", str(verify_script)], check=False,
            env={
                "SHAYE_VERIFY_DIST": str(broken_dist),
                "SHAYE_CATALOG_FILE": str(cat_file),
                "SHAYE_EXPECTATIONS": str(exp_file),
                "SHAYE_POLICY_FILE": str(pol_file),
            },
            capture_output=True,
            text=True,
        )
        require(res.returncode != 0, "D24 failed: python -O bypassed verify.py gate!")
        passed += 1
        print("PASS D24 python -O does not bypass verify.py")

    print(f"PASS {passed}/{passed} reference and -O gate tests")


if __name__ == "__main__":
    main()
