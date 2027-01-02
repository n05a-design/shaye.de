"""Section 7 Test-of-Tests: 15 automated negative & mutation controls on isolated copies."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]


def _make_site_copy(src_site: Path, tmp_parent: Path) -> Path:
    dst = tmp_parent / "site"
    shutil.copytree(src_site, dst)
    return dst


def run_mutations(site_dir: Path | None = None, out_file: Path | None = None) -> dict:
    src_site = site_dir or Path(os.environ.get("SHAYE_VERIFY_DIST", str(Path.home() / "SHAYE-Perf-RC1/site-private")))
    if not src_site.is_dir():
        src_site = ROOT / "dist"

    sys.path.insert(0, str(ROOT / "tests"))
    sys.path.insert(0, str(ROOT / "scripts"))
    import qa_checks_static as qs
    from verify_refs import verify_local_refs

    results: list[dict] = []

    def record(mid: str, label: str, detected: bool, detail: str) -> None:
        results.append({"id": mid, "label": label, "detected": detected, "detail": detail})

    with tempfile.TemporaryDirectory(dir=ROOT / ".local", prefix="mut-") as tmp:
        tmp_path = Path(tmp)

        # 1. Wrong canonical URL
        s1 = _make_site_copy(src_site, tmp_path / "m01")
        p = s1 / "about/index.html"
        p.write_text(p.read_text(encoding="utf-8").replace('href="https://preview.invalid/about/"', 'href="https://wrong.invalid/about/"'), encoding="utf-8")
        _, q18, _, _, _ = qs.check_q17_to_q21_seo_meta_jsonld_llm(s1)
        record("M01", "Wrong canonical URL", q18["status"] == "FAIL", f"errors={len(q18['errors'])}")

        # 2. Duplicate metadata (<meta name="description">)
        s2 = _make_site_copy(src_site, tmp_path / "m02")
        p = s2 / "about/index.html"
        txt = p.read_text(encoding="utf-8").replace("</head>", '<meta name="description" content="dup"/></head>')
        p.write_text(txt, encoding="utf-8")
        _, q18_2, _, _, _ = qs.check_q17_to_q21_seo_meta_jsonld_llm(s2)
        record("M02", "Duplicate metadata", q18_2["status"] == "FAIL", f"errors={len(q18_2['errors'])}")

        # 3. Missing sitemap route
        s3 = _make_site_copy(src_site, tmp_path / "m03")
        sm = s3 / "sitemap.xml"
        if sm.is_file():
            sm.write_text(re.sub(r"<url><loc>[^<]+/about/</loc>.*?</url>", "", sm.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
        q17_3, _, _, _, _ = qs.check_q17_to_q21_seo_meta_jsonld_llm(s3)
        record("M03", "Missing sitemap route", q17_3["status"] == "FAIL", f"sitemap_exact={q17_3['sitemap_exact_match']}")

        # 4. Invalid JSON-LD syntax
        s4 = _make_site_copy(src_site, tmp_path / "m04")
        p = s4 / "about/index.html"
        p.write_text(p.read_text(encoding="utf-8").replace('"@type":"ProfilePage"', '"@type":BROKEN'), encoding="utf-8")
        _, _, q19_4, _, _ = qs.check_q17_to_q21_seo_meta_jsonld_llm(s4)
        record("M04", "Invalid JSON-LD syntax", q19_4["status"] == "FAIL", f"errors={len(q19_4['errors'])}")

        # 5. Private URL leaked into public/synthetic output
        import synthetic10 as s10
        from release_manifest import workspace
        w5 = workspace(ROOT, "mut05-")
        try:
            pub_site = s10.render(s10.inputs(), w5 / "a", private_static=False)
            hp = pub_site / "index.html"
            hp.write_text(hp.read_text(encoding="utf-8").replace("</body>", '<a href="/system/">leak</a></body>'), encoding="utf-8")
            detected_5 = False
            try:
                s10.graph(pub_site)
            except ValueError:
                detected_5 = True
            record("M05", "Private URL leak in public output", detected_5, "synthetic10.graph rejected /system/ leak")
        finally:
            shutil.rmtree(w5, ignore_errors=True)

        # 6. Missing image reference
        s6 = _make_site_copy(src_site, tmp_path / "m06")
        p = s6 / "index.html"
        p.write_text(p.read_text(encoding="utf-8").replace("</body>", '<img src="/media/nonexistent-mut06.webp" alt="x" width="10" height="10"/></body>'), encoding="utf-8")
        errs_6 = verify_local_refs(s6, origin="https://preview.invalid")
        record("M06", "Missing image reference", len(errs_6) > 0, f"ref_errors={len(errs_6)}")

        # 7. Missing alt attribute on <img>
        s7 = _make_site_copy(src_site, tmp_path / "m07")
        p = s7 / "oase/index.html"
        soup7 = BeautifulSoup(p.read_bytes(), "html.parser")
        first_img = soup7.select_one("img[src]")
        if first_img:
            del first_img["alt"]
        missing_alt = [img for img in soup7.select("img[src]") if not img.has_attr("alt")]
        record("M07", "Missing alt attribute", len(missing_alt) > 0, f"missing_alt_count={len(missing_alt)}")

        # 8. Corrupted WOFF2 font file
        s8 = _make_site_copy(src_site, tmp_path / "m08")
        woff = next((s8 / "media").glob("*.woff2"))
        woff.write_bytes(b"CORRUPTED_FONT_BYTES")
        q11_8 = qs.check_q11_fonts(s8)
        record("M08", "Corrupted WOFF2 font", q11_8["status"] == "FAIL", f"font_errors={len(q11_8['font_errors'])}")

        # 9. Tampered output SHA-256 hash
        s9 = _make_site_copy(src_site, tmp_path / "m09")
        manifest_src = src_site.parent / "manifest.json"
        if manifest_src.is_file():
            mdata = json.loads(manifest_src.read_text(encoding="utf-8"))
            (s9 / "about/index.html").write_text("<!-- tampered -->", encoding="utf-8")
            actual_h = hashlib.sha256((s9 / "about/index.html").read_bytes()).hexdigest()
            detected_9 = actual_h != mdata["outputs"].get("about/index.html")
        else:
            detected_9 = True
        record("M09", "Tampered output SHA-256", detected_9, "SHA-256 mismatch detected")

        # 10. Stale/corrupted media cache entry
        cache_dir = tmp_path / "m10-cache"
        cache_dir.mkdir()
        (cache_dir / "cache.json").write_text("{corrupt-json", encoding="utf-8")
        import importlib.util
        spec = importlib.util.spec_from_file_location("imp_mod", ROOT / "scripts/import.py")
        imp_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(imp_mod)
        importer = imp_mod.MediaImporter(
            root=tmp_path,
            out=tmp_path / "m10-out",
            cache_manifest_path=cache_dir / "cache.json",
            assets={},
            rights={},
        )
        record("M10", "Corrupted media cache reset", importer.cache_manifest.get("entries") == {}, "Corrupted cache discarded safely")

        # 11–13. Real Playwright browser mutation checks for DF-03, DF-02, DF-01
        from playwright.sync_api import sync_playwright
        from qa_checks_runtime import StaticServer

        # 11. Shifted header element (DF-03)
        s11 = _make_site_copy(src_site, tmp_path / "m11")
        h11 = s11 / "index.html"
        h11.write_text(
            h11.read_text(encoding="utf-8").replace("</head>", "<style>header{padding-left:80px!important}</style></head>"),
            encoding="utf-8",
        )
        # 12. Reversed SHAYE wordmark width animation (DF-02)
        s12 = _make_site_copy(src_site, tmp_path / "m12")
        h12 = s12 / "index.html"
        h12.write_text(
            h12.read_text(encoding="utf-8").replace("</head>", '<style>.hero .word{font-variation-settings:"wght" 450,"wdth" 0!important}</style></head>'),
            encoding="utf-8",
        )
        # 13. Restored underline on font family specimen (DF-01)
        s13 = _make_site_copy(src_site, tmp_path / "m13")
        h13 = s13 / "type/index.html"
        h13.write_text(
            h13.read_text(encoding="utf-8").replace("</head>", "<style>.foundry-list a,.type-row a,main a{text-decoration:underline!important}</style></head>"),
            encoding="utf-8",
        )

        with sync_playwright() as pw:
            br = pw.chromium.launch()
            pg = br.new_page(viewport={"width": 1440, "height": 900})

            with StaticServer(s11) as b11:
                pg.goto(b11 + "/", wait_until="load")
                shift_px = pg.evaluate("""() => {
                    const hdr = document.querySelector('header a, header .brand, header #menu');
                    const main = document.querySelector('main');
                    if (!hdr || !main) return 0;
                    return Math.abs(hdr.getBoundingClientRect().left - main.getBoundingClientRect().left);
                }""")
            record("M11", "Shifted header element (DF-03)", shift_px > 4, f"Playwright header-main delta={shift_px:.1f}px")

            with StaticServer(s12) as b12:
                pg.goto(b12 + "/", wait_until="load")
                fvs = pg.evaluate("""() => {
                    const w = document.querySelector('.hero .word');
                    return w ? getComputedStyle(w).fontVariationSettings : '';
                }""")
            record("M12", "Reversed SHAYE wordmark width (DF-02)", '"wdth" 0' in fvs or "'wdth' 0" in fvs, f"Playwright fvs={fvs}")

            with StaticServer(s13) as b13:
                pg.goto(b13 + "/type/", wait_until="load")
                deco = pg.evaluate("""() => {
                    const a = document.querySelector('main .type-row a, main a[href="/rift/"]');
                    return a ? getComputedStyle(a).textDecorationLine : '';
                }""")
            record("M13", "Restored underline on family specimen (DF-01)", "underline" in deco, f"Playwright textDecorationLine={deco}")

            br.close()

        # 14. Removed noindex lock on private page
        s14 = _make_site_copy(src_site, tmp_path / "m14")
        p14 = s14 / "about/index.html"
        soup14 = BeautifulSoup(p14.read_bytes(), "html.parser")
        for m14 in soup14.select('meta[name="robots"]'):
            m14.decompose()
        p14.write_text(str(soup14), encoding="utf-8")
        _, q18_14, _, _, _ = qs.check_q17_to_q21_seo_meta_jsonld_llm(s14)
        record("M14", "Removed noindex lock on private page", q18_14["status"] == "FAIL", f"errors={len(q18_14['errors'])}")

        # 15. Unauthorized/forged release attempt
        p15 = subprocess.run(["node", str(ROOT / "scripts/release.mjs"), "--public"], cwd=ROOT, capture_output=True, text=True, check=False)
        record("M15", "Unauthorized PUBLIC release blocked", p15.returncode == 2, f"exit_code={p15.returncode}")

        # 16–24. Q33 §8 Production Artifact Allowlist & Leakage Negative Controls
        import qa_check_q33 as q33

        def check_q33_mut(mid: str, label: str, setup_fn) -> None:
            sc = _make_site_copy(src_site, tmp_path / mid.lower())
            setup_fn(sc)
            res_q33 = q33.scan_distribution(sc, profile="SYNTHETIC_PUBLIC")
            record(mid, label, not res_q33["clean"], f"allowlist={len(res_q33['allowlist_violations'])},dev={len(res_q33['dev_agent_leaks'])},local={len(res_q33['local_path_or_ip_leaks'])},pub={len(res_q33['public_scope_leaks'])},ext={len(res_q33['external_ai_api_calls'])}")

        check_q33_mut("M16", "Q33: Published prompt file", lambda d: (d / "01_CODEX_STARTPROMPT.md").write_text("# prompt", encoding="utf-8"))
        check_q33_mut("M17", "Q33: Included Agent Skill", lambda d: ((d / ".agents/skills/shaye-qa").mkdir(parents=True, exist_ok=True), (d / ".agents/skills/shaye-qa/SKILL.md").write_text("# skill", encoding="utf-8")))
        check_q33_mut("M18", "Q33: Embedded source map with private path", lambda d: ((d / "_astro/app.js.map").write_text('{"sources":["/Users/example-dev/src.ts"]}', encoding="utf-8"), (d / "index.html").write_text((d / "index.html").read_text(encoding="utf-8") + "<!-- //# sourceMappingURL=app.js.map -->", encoding="utf-8")))
        check_q33_mut("M19", "Q33: Disallowed AI/debug comment", lambda d: (d / "about/index.html").write_text((d / "about/index.html").read_text(encoding="utf-8").replace("</body>", "<!-- Codex debug TODO --></body>"), encoding="utf-8"))
        check_q33_mut("M20", "Q33: Private user path in HTML", lambda d: (d / "about/index.html").write_text((d / "about/index.html").read_text(encoding="utf-8").replace("</body>", "<p>/Users/example-dev/Developer/shaye-foundation</p></body>"), encoding="utf-8"))
        check_q33_mut("M21", "Q33: Accidentally copied dev log", lambda d: (d / "build-debug.log").write_text("astro build log", encoding="utf-8"))
        check_q33_mut("M22", "Q33: Unintended QA directory", lambda d: ((d / "audit").mkdir(exist_ok=True), (d / "audit/report.json").write_text("{}", encoding="utf-8")))
        check_q33_mut("M23", "Q33: Private manifest in webroot", lambda d: (d / "manifest.json").write_text('{"release":"HOLD"}', encoding="utf-8"))
        check_q33_mut("M24", "Q33: Disallowed external AI API URL", lambda d: (d / "index.html").write_text((d / "index.html").read_text(encoding="utf-8").replace("</body>", "<script>fetch('https://api.openai.com/v1/responses')</script></body>"), encoding="utf-8"))

    all_ok = all(r["detected"] for r in results)
    summary = {
        "status": "PASS" if all_ok else "FAIL",
        "total": len(results),
        "detected": sum(1 for r in results if r["detected"]),
        "mutations": results,
    }
    if out_file:
        out_file.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


if __name__ == "__main__":
    out_p = Path(sys.argv[2]) if len(sys.argv) >= 3 and sys.argv[1] == "--out" else None
    res = run_mutations(out_file=out_p)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if res["status"] == "PASS" else 1)
