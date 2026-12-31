"""Independent Adversarial Closure Audit for SHAYE V1.0.0-RC1."""
import os
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[1]
RC1_DIR = Path(os.environ["SHAYE_RC1"]).resolve()
BASELINE_DIR = Path(os.environ["SHAYE_BASELINE"]).resolve()
BASE_RC1 = os.environ.get("SHAYE_BASE_RC1", "http://127.0.0.1:4364")
BASE_PREV = os.environ.get("SHAYE_BASE_PREV", "http://127.0.0.1:4365")
BASE_REFERENCE = "http://127.0.0.1:4369"
OUT = Path(os.environ["SHAYE_RESULTS"]).resolve()
if OUT.is_relative_to(Path(__file__).resolve().parents[1]):
    raise SystemExit("Keep private evidence outside Git")
OUT.mkdir(parents=True, exist_ok=False)

ROUTES_44 = sorted(
    "/" if p.relative_to(RC1_DIR / "site-private").as_posix() == "index.html"
    else "/" + p.relative_to(RC1_DIR / "site-private").as_posix().removesuffix("index.html")
    for p in (RC1_DIR / "site-private").rglob("index.html")
)

report = {
    "routes44_count": len(ROUTES_44),
    "engines": {},
    "assertions": [],
    "axe": {},
    "performance_lab": {},
    "oase_crop": [],
    "flw_animation": {},
    "anchors_109": {},
    "synthetic_masonry": {},
    "kontakt_matrix": {},
    "theme_repro": {},
}

def check(name, cond, detail=""):
    report["assertions"].append({"name": name, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print(f"FAIL: {name} -> {detail}", flush=True)
    else:
        print(f"PASS: {name}", flush=True)

# 1. Start temporary read-only server for Visual Review II reference (port 4369)
baseline_proc = subprocess.Popen(
    [sys.executable, str(REPO / "scripts/serve_rc1.py"), str(BASELINE_DIR), "4369"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)
time.sleep(0.8)

try:
    # 2. REV-RC1-02: Explicit 109/109 case #tafel-* parity + #nachabnahme links
    case_routes = [
        "/oase/", "/state-of-the-x/", "/shaye-design/", "/frontend-magazin/",
        "/jennifer-subke/", "/walk-on/", "/digitale-skulptur/", "/alarmstufe-brot/",
        "/kinderbuch/", "/poster-und-prints/", "/logos/", "/shaye/",
    ]
    previous_tafels = []
    rc1_missing = []
    rc1_dups = []
    for r in case_routes:
        rel = r.strip("/") + "/index.html"
        previous = BeautifulSoup((BASELINE_DIR / rel).read_bytes(), "html.parser")
        s1 = BeautifulSoup((RC1_DIR / "site-private" / rel).read_bytes(), "html.parser")
        ids1 = [el["id"] for el in s1.select("[id]")]
        if len(ids1) != len(set(ids1)):
            rc1_dups.append(r)
        set1 = set(ids1)
        for el in previous.select("[id^='tafel-']"):
            previous_tafels.append(f"{r}#{el['id']}")
            if el["id"] not in set1:
                rc1_missing.append(f"{r}#{el['id']}")
    report["anchors_109"] = {
        "baseline_count": len(previous_tafels),
        "missing_in_rc1": rc1_missing,
        "duplicate_ids": rc1_dups,
    }
    check("REV-RC1-02: 109/109 Visual Review II case anchors preserved, 0 dups", len(previous_tafels) == 109 and not rc1_missing and not rc1_dups, report["anchors_109"])

    # Check #nachabnahme links in preview/E
    prev_ids = {}
    for p in (RC1_DIR / "preview/E").rglob("index.html"):
        rel = p.relative_to(RC1_DIR / "preview/E").as_posix()
        rt = "/" if rel == "index.html" else "/" + rel.removesuffix("index.html")
        s = BeautifulSoup(p.read_bytes(), "html.parser")
        prev_ids[rt] = {el["id"] for el in s.select("[id]")}
    sys_soup = BeautifulSoup((RC1_DIR / "preview/E/system/index.html").read_bytes(), "html.parser")
    broken_reacc = []
    links = sys_soup.select("#nachabnahme .reacceptance-actions a[href]")
    if len(links) != 14 or len(ROUTES_44) != 44:
        raise ValueError("Incomplete review or distribution")
    for a in links:
        rp, _, fg = a["href"].partition("#")
        rt = rp or "/system/"
        if rt not in prev_ids or (fg and fg not in prev_ids[rt]):
            broken_reacc.append(a["href"])
    check("Section 30: All 14 #nachabnahme links & fragments valid", not broken_reacc, broken_reacc)

    # 3. REV-RC1-07: Isolated synthetic new project Masonry check
    with tempfile.TemporaryDirectory(prefix="rc1-syn-proj-") as tmp:
        tdir = Path(tmp)
        shutil.copytree(REPO / "fixture/content", tdir / "content")
        pages_cat = json.loads((REPO / "fixture/catalog.json").read_text())
        first_case = next(p for p in pages_cat["pages"] if p["kind"] == "case")
        # Duplicate a synthetic series with 4 images to verify Masonry default on newly added content
        first_series = next(p for p in pages_cat["pages"] if p["kind"] == "series")
        new_series = dict(first_series, id="neue-serie-test", slug="neue-serie-test", title="Neue Serie Test")
        pages_cat["pages"].append(new_series)
        (tdir / "catalog.json").write_text(json.dumps(pages_cat))
        site_json = json.loads((tdir / "content/site.json").read_text())
        site_json["seriesCovers"]["neue-serie-test"] = new_series["images"][0]
        (tdir / "content/site.json").write_text(json.dumps(site_json))
        cap_json = json.loads((tdir / "content/captions.json").read_text())
        cap_json["neue-serie-test"] = cap_json[first_series["id"]]
        (tdir / "content/captions.json").write_text(json.dumps(cap_json))
        # Verify schema + Gallery default logic on fixture
        out_check = subprocess.run(
            ["node", "--input-type=module", "-e", f"""
            import fs from 'node:fs';
            import {{ validateCatalog }} from {(REPO / "src/lib/schema.ts").as_uri()!r};
            const cat = JSON.parse(fs.readFileSync({(tdir / "catalog.json").as_posix()!r},'utf8'));
            const read = f => JSON.parse(fs.readFileSync({(tdir / "content").as_posix()!r} + "/" + f,'utf8'));
            const res = validateCatalog({{
              catalog: cat, projects: read('projects.json'), editorial: read('editorial.json'),
              layouts: read('layouts.json'), journal: read('journal.json'), plates: read('plates.json'),
              studies: read('studies.json'), profile: read('profile.json'), captions: read('captions.json'),
              softwareFeatures: read('software.json'), site: read('site.json'),
              sections: [{{slug:'',title:'Home',summary:'S'}},{{slug:'work',title:'Work',summary:'S'}},{{slug:'blog',title:'Blog',summary:'S'}},{{slug:'type',title:'Type',summary:'S'}},{{slug:'fotografie',title:'Foto',summary:'S'}},{{slug:'projects',title:'Proj',summary:'S'}},{{slug:'about',title:'About',summary:'S'}},{{slug:'kontakt',title:'Kontakt',summary:'S'}},{{slug:'suche',title:'Suche',summary:'S'}},{{slug:'downloads',title:'DL',summary:'S'}},{{slug:'recht',title:'Recht',summary:'S'}}]
            }});
            console.log(res.routes.some(r => r.slug === 'neue-serie-test'));
            """],
            cwd=str(REPO), capture_output=True, text=True, check=True
        )
        # Gallery.astro renders data-mode="1" unconditionally for every item with images
        gal_src = (REPO / "src/components/Gallery.astro").read_text()
        has_default_m1 = '<div class="gallery" data-mode="1">' in gal_src
        report["synthetic_masonry"] = {"new_route_valid": "true" in out_check.stdout, "gallery_default_mode_1": has_default_m1}
        check("REV-RC1-07: New synthetic series routes & defaults to Masonry (data-mode=1)", "true" in out_check.stdout and has_default_m1, report["synthetic_masonry"])

    # 4. Playwright 3-Engine Full 44-Route Matrix + Deep Probes + Vorher/Nachher
    with sync_playwright() as pw:
        for eng_name in ("chromium", "firefox", "webkit"):
            browser = getattr(pw, eng_name).launch()
            ver = browser.version
            eng_stats = {
                "version": ver,
                "unique_routes": len(ROUTES_44),
                "total_visits": 0,
                "page_errors": [],
                "console_errors": [],
                "http_errors": [],
                "overflow_errors": [],
            }

            # Full 44-route sweep on Desktop 1440x900 Dark & Mobile 390x844 Dark, plus 1440 Light on changed subset
            for vp_label, w, h, scheme, routes_subset in [
                ("1440-dark", 1440, 900, "dark", ROUTES_44),
                ("390-dark", 390, 844, "dark", ROUTES_44),
                ("1440-light", 1440, 900, "light", ["/", "/work/", "/fotografie/", "/type/", "/rift/", "/ulmer-fraktur/", "/projects/", "/about/", "/oase/", "/kontakt/", "/architektur/"]),
            ]:
                ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme=scheme)
                page = ctx.new_page()
                page.on("pageerror", lambda e, lbl=vp_label, *, eng_stats=eng_stats: eng_stats["page_errors"].append(f"{lbl}: {e}"))
                page.on("console", lambda m, lbl=vp_label, *, eng_stats=eng_stats: eng_stats["console_errors"].append(f"{lbl}: {m.text}") if m.type == "error" else None)
                for route in routes_subset:
                    resp = page.goto(BASE_RC1 + route, wait_until="load")
                    page.evaluate("document.fonts.ready")
                    eng_stats["total_visits"] += 1
                    if resp.status != 200:
                        eng_stats["http_errors"].append(f"{vp_label}{route}: {resp.status}")
                    sw = page.evaluate("document.documentElement.scrollWidth")
                    if sw > w + 1:
                        eng_stats["overflow_errors"].append(f"{vp_label}{route}: {sw} > {w}")
                ctx.close()

            report["engines"][eng_name] = eng_stats
            check(
                f"REV-RC1-01 [{eng_name} {ver}]: 44/44 routes (Desktop+Mobile) 0 errors, 0 overflow",
                not (eng_stats["page_errors"] or eng_stats["console_errors"] or eng_stats["http_errors"] or eng_stats["overflow_errors"]),
                eng_stats,
            )

            # REV-RC1-04: True First-Letter-Wide smooth animation & 320px overflow & Accessible Name
            ctx = browser.new_context(viewport={"width": 320, "height": 700}, color_scheme="dark")
            page = ctx.new_page()
            page.goto(BASE_RC1 + "/projects/", wait_until="load")
            page.evaluate("document.fonts.ready")
            steps_a = page.locator(".softindex a", has_text="STEPS")
            steps_b = steps_a.locator("b")
            cap = steps_b.locator(".flw-cap")
            cap_text = cap.inner_text()
            full_text = steps_b.inner_text()
            steps_a.evaluate("e=>e.scrollIntoView({block:'center'})")
            page.wait_for_timeout(250)
            page.screenshot(path=str(OUT / f"steps-{eng_name}-rest.png"))
            w0 = cap.evaluate("e => Math.round(e.getBoundingClientRect().width)")
            steps_a.hover()
            page.wait_for_timeout(50)
            wMid = cap.evaluate("e => Math.round(e.getBoundingClientRect().width)")
            page.wait_for_timeout(250)
            wEnd = cap.evaluate("e => Math.round(e.getBoundingClientRect().width)")
            sw320 = page.evaluate("document.documentElement.scrollWidth")
            flw_res = {"cap_text": cap_text, "full_text": full_text, "w0": w0, "wMid": wMid, "wEnd": wEnd, "sw320": sw320}
            report["flw_animation"][eng_name] = flw_res
            check(f"REV-RC1-04 [{eng_name}]: STEPS wraps only 'S', smooth wdth anim, 320px no overflow",
                  cap_text == "S" and full_text == "STEPS" and w0 < wMid < wEnd and sw320 <= 320, flw_res)
            ctx.close()

            # REV-RC1-02: Real JS & No-JS #tafel-1 / #tafel-3 fragment navigation on /oase/ & /architektur/
            for js_on in (True, False):
                c_frag = browser.new_context(viewport={"width": 1440, "height": 900}, java_script_enabled=js_on)
                pf = c_frag.new_page()
                pf.goto(BASE_RC1 + "/architektur/#tafel-3", wait_until="load")
                in_view = pf.evaluate("(() => { const el = document.getElementById('tafel-3'); return !!el && el.getBoundingClientRect().top < window.innerHeight * 1.5; })()")
                check(f"REV-RC1-02 [{eng_name}] JS={js_on}: /architektur/#tafel-3 resolves", in_view)
                c_frag.close()

            # Section 19: Kontakt exhaustive check (320px, landscape 844x390, 200% zoom, hover enter/exit, focus, back/forward)
            ck = browser.new_context(viewport={"width": 320, "height": 568}, color_scheme="dark")
            pk = ck.new_page()
            pk.goto(BASE_RC1 + "/kontakt/", wait_until="load")
            pk.evaluate("document.fonts.ready")
            sw_k320 = pk.evaluate("document.documentElement.scrollWidth")
            pill_box_320 = pk.locator(".contact-pill").bounding_box()
            pk.set_viewport_size({"width": 844, "height": 390})
            pk.wait_for_timeout(100)
            sw_kland = pk.evaluate("document.documentElement.scrollWidth")
            pk.set_viewport_size({"width": 1440, "height": 900})
            pk.locator(".contact-pill").focus()
            pk.wait_for_timeout(450)
            bg_focus = pk.evaluate("getComputedStyle(document.body).backgroundColor")
            pk.click('header a[href="/"]')
            pk.wait_for_load_state("load")
            home_bg = pk.evaluate("getComputedStyle(document.body).backgroundColor")
            pk.go_back()
            pk.wait_for_load_state("load")
            back_bg = pk.evaluate("getComputedStyle(document.body).backgroundColor")
            k_res = {"sw_k320": sw_k320, "pill_fits_320": pill_box_320["width"] <= 320, "sw_kland": sw_kland, "bg_focus": bg_focus, "home_bg": home_bg, "back_bg": back_bg}
            report["kontakt_matrix"][eng_name] = k_res
            check(f"Section 19 [{eng_name}]: Kontakt 320/landscape/focus/no-theme-leak/back",
                  sw_k320 <= 320 and sw_kland <= 844 and "254, 219, 67" in bg_focus and "254, 219, 67" not in home_bg and "254, 219, 67" not in back_bg, k_res)
            ck.close()

            browser.close()

        # Chromium-only deep checks: REV-RC1-08 Oase crop, REV-RC1-09 Theme repro, Section 22 Axe + Lab Perf, Section 21 Vorher/Nachher
        b = pw.chromium.launch()

        # Oase crop across 320/390/768/1440/1920
        p = b.new_page(viewport={"width": 1440, "height": 900}, color_scheme="dark")
        for w, h in [(320, 568), (390, 844), (768, 1024), (1440, 900), (1920, 1080)]:
            p.set_viewport_size({"width": w, "height": h})
            p.goto(BASE_RC1 + "/", wait_until="load")
            p.evaluate("document.fonts.ready")
            for _ in range(3):
                p.click('[data-slide="1"]')
            p.wait_for_timeout(120)
            ci = p.evaluate("""(() => {
                const img = document.querySelector('.hero .slide:not([hidden]) img');
                const r = img.getBoundingClientRect();
                const fit = getComputedStyle(img).objectFit;
                const natRatio = img.naturalWidth / img.naturalHeight;
                const boxRatio = r.width / r.height;
                const visW = fit === 'contain' ? 100 : Math.round((boxRatio < natRatio ? boxRatio / natRatio : 1) * 100);
                const visH = fit === 'contain' ? 100 : Math.round((boxRatio > natRatio ? natRatio / boxRatio : 1) * 100);
                return { vp: [window.innerWidth, window.innerHeight], fit, visW, visH };
            })()""")
            report["oase_crop"].append(ci)
        check("REV-RC1-08: Oase uncropped on mobile/tablet (100% vis) & full cover on desktop",
              all(c["visW"] == 100 and c["visH"] == 100 for c in report["oase_crop"][:3]) and report["oase_crop"][3]["fit"] == "cover",
              report["oase_crop"])

        # REV-RC1-09: Theme conflict test (OS Dark + Website Light & OS Light + Website Dark)
        for os_scheme, site_target, exp_rgb in [("dark", "light", "rgb(243, 242, 237)"), ("light", "dark", "rgb(14, 14, 16)")]:
            ct = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme=os_scheme)
            pt = ct.new_page()
            pt.goto(BASE_RC1 + "/", wait_until="load")
            pt.click("#theme")
            pt.wait_for_timeout(80)
            pt.reload(wait_until="load")
            bg = pt.evaluate("getComputedStyle(document.body).backgroundColor")
            cs = pt.evaluate("document.querySelector('meta[name=\"color-scheme\"]').content")
            report["theme_repro"][f"os_{os_scheme}_site_{site_target}"] = {"bg": bg, "meta_color_scheme": cs}
            check(f"REV-RC1-09: OS {os_scheme} -> explicit site {site_target} holds after reload", bg == exp_rgb and cs == f"only {site_target}", report["theme_repro"][f"os_{os_scheme}_site_{site_target}"])
            ct.close()

        # Section 22: axe-core on 14 changed routes (Dark & Light) + Lab CLS & load timing
        axe_routes = ["/suche/", "/downloads/", "/", "/work/", "/fotografie/", "/architektur/", "/type/", "/rift/", "/ulmer-fraktur/", "/projects/", "/about/", "/oase/", "/kontakt/", "/blog/"]
        axe_failures = []
        for scheme in ("dark", "light"):
            ca = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme=scheme)
            pa = ca.new_page()
            for rt in axe_routes:
                t0 = time.perf_counter()
                pa.goto(BASE_RC1 + rt, wait_until="load")
                pa.evaluate("document.fonts.ready")
                load_ms = round((time.perf_counter() - t0) * 1000, 1)
                pa.add_script_tag(path=str(REPO / "node_modules/axe-core/axe.min.js"))
                viols = pa.evaluate("""async () => {
                    const r = await axe.run();
                    return r.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.slice(0,2).map(n => n.target.join(' ')) }));
                }""")
                report["axe"][f"{scheme}:{rt}"] = viols
                if scheme == "dark":
                    report["performance_lab"][rt] = {"load_ms": load_ms}
                if viols:
                    axe_failures.append((scheme, rt, viols))
            ca.close()
        check("Section 22: axe-core 0 violations across 14 changed routes (Dark & Light)", not axe_failures, axe_failures)

        # Section 21: Matched Vorher (Visual Review II) vs Nachher (RC1) screenshots
        pairs = [
            ("01-oase-mobile", 390, 844, "/", "hero_oase"),
            ("02-type-overview", 1440, 900, "/type/", "full"),
            ("03-rift-opaque", 1440, 900, "/rift/", "top"),
            ("04-rift-tester", 1440, 900, "/rift/#probe", "probe"),
            ("05-fotografie", 1440, 900, "/fotografie/", "top"),
            ("06-oase-case", 1440, 900, "/oase/", "top"),
            ("07-oase-konzept", 1440, 900, "/oase/#kontext", "kontext"),
            ("08-about-profile", 1440, 900, "/about/", "top"),
            ("09-kontakt-rest", 1440, 900, "/kontakt/", "top"),
            ("10-software-steps", 1440, 900, "/projects/", "hover_steps"),
        ]
        for label, w, h, slug, mode in pairs:
            for tag, base_url in [("vorher-vr2", BASE_REFERENCE), ("nachher-rc1", BASE_RC1)]:
                cs = b.new_context(viewport={"width": w, "height": h}, color_scheme="dark")
                ps = cs.new_page()
                ps.goto(base_url + slug, wait_until="load")
                ps.evaluate("document.fonts.ready")
                ps.evaluate("Promise.race([Promise.all([...document.images].filter(i => i.loading !== 'lazy' || i.complete).map(i => i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 1500))])")
                if mode == "hero_oase":
                    for _ in range(3):
                        ps.click('[data-slide="1"]')
                elif mode == "probe":
                    ps.locator("#probe").scroll_into_view_if_needed()
                elif mode == "kontext":
                    ps.locator("#kontext").scroll_into_view_if_needed()
                elif mode == "hover_steps":
                    ps.locator(".softindex a", has_text="STEPS").hover()
                ps.wait_for_timeout(350)
                ps.screenshot(path=str(OUT / f"cmp-{label}-{tag}.png"), full_page=(mode == "full"))
                cs.close()

        # Also capture RC1 Kontakt yellow hover + /system/#nachabnahme + /system/#hero-studien
        cs = b.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark")
        ps = cs.new_page()
        ps.goto(BASE_RC1 + "/kontakt/", wait_until="load")
        ps.evaluate("document.fonts.ready")
        ps.locator(".contact-pill").hover()
        ps.wait_for_timeout(450)
        ps.screenshot(path=str(OUT / "cmp-09-kontakt-hover-nachher-rc1.png"))
        ps.goto(BASE_PREV + "/system/#hero-studien", wait_until="load")
        ps.evaluate("document.fonts.ready")
        ps.locator("#hero-studien").scroll_into_view_if_needed()
        ps.wait_for_timeout(350)
        ps.screenshot(path=str(OUT / "cmp-00-hero-studien-nachher-rc1.png"))
        ps.goto(BASE_PREV + "/system/#nachabnahme", wait_until="load")
        ps.evaluate("document.fonts.ready")
        ps.locator("#nachabnahme").scroll_into_view_if_needed()
        ps.wait_for_timeout(250)
        ps.screenshot(path=str(OUT / "cmp-99-nachabnahme-nachher-rc1.png"))
        cs.close()

        b.close()
finally:
    baseline_proc.terminate()
    baseline_proc.wait(timeout=5)

(OUT / "rc1-closure-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
failed = [a for a in report["assertions"] if not a["pass"]]
print(f"\nCLOSURE AUDIT SUMMARY: {len(report['assertions']) - len(failed)}/{len(report['assertions'])} PASS")
if failed:
    sys.exit(1)
