"""Mutation and HTTP controls. Only isolated files are changed."""
import gzip
import json
import os
import shutil
import sys
import tempfile
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

import brotli

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import private_static as private
from qa_checks_runtime import StaticServer
from test_perf_budget import check_distribution
import build


class Contracts(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_identity(self):
        names = ("package.json", "package-lock.json", "tsconfig.json", "astro.config.mjs",
                 ".local/catalog.json", ".local/public/test.webp", "content/site.json",
                 "src/a.astro", "src/a.css", "src/a.ts", "src/a.js", "variants/build.py",
                 "variants/E.css", "scripts/profile08/config.mjs", "scripts/snapshot.mjs")
        for key in names:
            path = self.root / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"a")
        with patch.object(private, "ROOT", self.root):
            for key in names:
                with self.subTest(key=key):
                    evidence = {"identity": private.input_identity()}
                    private.verify_source_unchanged(evidence)
                    path = self.root / key
                    path.write_bytes(b"b")
                    with self.assertRaises(ValueError):
                        private.verify_source_unchanged(evidence)
                    path.write_bytes(b"a")
                    with self.assertRaises(ValueError):
                        private.verify_source_unchanged(evidence)
            evidence = {"identity": private.input_identity()}
            new = self.root / "src/new.ts"
            for change in (lambda: new.write_bytes(b"x"), lambda: new.symlink_to(path),
                           lambda: os.link(path, new), lambda: path.unlink()):
                change()
                with self.assertRaises(ValueError):
                    private.verify_source_unchanged(evidence)
                new.unlink(missing_ok=True)

    def test_css(self):
        css = r'''@media (width > 1px) { .a/**/.b:hover, .x\:y { --x:a/**/b; width:calc(100% - 1px); content:"a\"/*x*/"; background:url("a b.png"); font-variation-settings:"wght" 450; } }'''
        result = build.minify_css(css)
        for token in ('.a/**/.b:hover', r'.x\:y', 'a/**/b', 'calc(100% - 1px)',
                      r'"a\"/*x*/"', 'url("a b.png")', '"wght" 450', '@media (width > 1px)'):
            self.assertIn(token, result)
        with tempfile.TemporaryDirectory(dir=ROOT) as folder, patch.object(build, "BASE", Path(folder)):
            (build.BASE / "base.css").write_text(css)
            variant = build.BASE / "E.css"
            variant.write_text("b{color:red}")
            old = build.composition_css("E")
            variant.write_text("b{color:blue}")
            self.assertNotEqual(old, build.composition_css("E"))

    def test_http(self):
        raw = b"abc" * 100
        (self.root / "index.html").write_bytes(raw)
        with StaticServer(self.root) as url:
            def get(encoding, status=200, **headers):
                conn = HTTPConnection("127.0.0.1", urlsplit(url).port, timeout=5)
                try:
                    conn.request("GET", "/", headers={"Accept-Encoding": encoding, **headers})
                    res = conn.getresponse()
                    self.assertEqual(res.status, status)
                    return res.headers, res.read()
                finally:
                    conn.close()
            h, body = get("br;q=0,gzip;q=0")
            self.assertEqual(body, raw)
            gz, data = get("gzip, br;q=0")
            self.assertEqual(gzip.decompress(data), raw)
            br, data = get("br, gzip;q=0")
            self.assertEqual(brotli.decompress(data), raw)
            self.assertEqual(len({h["ETag"], gz["ETag"], br["ETag"]}), 3)
            get("*;q=0", 406)
            get("br", 304, **{"If-None-Match": "W/" + br["ETag"]})
            get("gzip", 200, **{"If-None-Match": br["ETag"]})
            get("identity", 304, **{"If-Modified-Since": h["Last-Modified"]})
            get("identity", 200, **{"If-Range": br["ETag"], "Range":"bytes=0-1"})
            self.assertEqual(get("identity", 206, Range="bytes=-500")[1], raw)
            self.assertEqual(get("identity", 206, Range="bytes=0-1")[1], raw[:2])
            get("identity", 416, Range="bytes=-0")
            get("identity", 416, Range="bytes=300-")
            get("identity", 200, Range="bytes=-")

    def test_budget(self):
        src = Path(os.environ["SHAYE_VERIFY_DIST"])
        site = self.root / "site"
        shutil.copytree(src, site)
        receipt = self.root / "manifest.json"
        shutil.copyfile(src.parent / "manifest.json", receipt)
        check_distribution(site)
        pages = list(site.rglob("*.html"))
        comp = next((site / "_astro").glob("composition.*.css"))
        base = next(p for p in (site / "_astro").glob("*.css") if p != comp)
        home = site / "index.html"
        for name, changes in {
            "no_html": {p:None for p in pages},
            "only_404": {p:None for p in pages if p.name != "404.html"},
            "missing_404": {site / "404.html":None},
            "base_50000": {base:b"x"*50000},
            "missing_css": {home:home.read_bytes().replace(comp.name.encode(), b"missing.css")},
            "orphan": {site / "_astro/orphan.js":b""},
            "priority": {home:home.read_bytes().replace(b'fetchpriority="high"', b'fetchpriority="low"')},
        }.items():
            with self.subTest(name=name):
                originals = {p:p.read_bytes() if p.exists() else None for p in changes}
                self.assertNotEqual(originals, changes)
                for p, data in changes.items():
                    p.unlink() if data is None else p.write_bytes(data)
                with self.assertRaises((ValueError, RuntimeError)):
                    check_distribution(site)
                for p, data in originals.items():
                    p.unlink() if data is None else p.write_bytes(data)
        limits = json.loads((ROOT / "tests/perf_budgets.json").read_bytes())
        limits["global"]["maxExternalBaseCssRawBytes"] = 1
        config = self.root / "limits.json"
        config.write_text(json.dumps(limits))
        with self.assertRaisesRegex(RuntimeError, "base CSS budget"):
            check_distribution(site, config)


if __name__ == "__main__":
    unittest.main(verbosity=2)
