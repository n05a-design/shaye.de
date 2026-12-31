"""Comprehensive Playwright cross-browser verification & visual evidence for SHAYE V1.0.0-RC1."""
import os
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_PRIVATE = os.environ.get("SHAYE_BASE_PRIVATE", "http://127.0.0.1:4364")
BASE_PREVIEW = os.environ.get("SHAYE_BASE_PREVIEW", "http://127.0.0.1:4365")
OUT = Path(os.environ["SHAYE_RESULTS"]).resolve()
if OUT.is_relative_to(Path(__file__).resolve().parents[1]):
    raise SystemExit("Keep private evidence outside Git")
import tempfile
OUT.mkdir(parents=True, exist_ok=True)
OUT = Path(tempfile.mkdtemp(prefix="rc1-", dir=OUT))
print(OUT, flush=True)

results = {"assertions": [], "errors": [], "engines": {}}


def check(name, cond, detail=""):
    results["assertions"].append({"name": name, "pass": bool(cond), "detail": str(detail)})
    if not cond:
        print(f"FAIL: {name} -> {detail}", flush=True)
    else:
        print(f"PASS: {name}", flush=True)


def contracts(browser, engine):
    page = browser.new_page(reduced_motion="reduce", viewport={"width": 390, "height": 844})
    try:
        response = page.goto(BASE_PRIVATE + "/missing-rc1-check/")
        check(engine + ": HTTP 404, noindex, no structured data",
              response.status == 404 and page.locator('meta[name=robots][content*="noindex"]').count() == 1
              and not page.locator('script[type="application/ld+json"]').count())
        page.goto(BASE_PRIVATE + "/type/")
        page.evaluate("document.fonts.ready")
        roles = page.locator("main .line[data-family]").evaluate_all("""rows => rows.map(row => {
          const sample = getComputedStyle(row.querySelector('.sample'));
          const label = getComputedStyle(row.querySelector('span:not(.sample)'));
          return [row.dataset.family, +sample.getPropertyValue('--optical-display'),
                  +label.getPropertyValue('--optical-label'), sample.fontFamily, label.fontFamily,
                  parseFloat(sample.fontSize) > parseFloat(label.fontSize)]
        })""")
        expected = {"rift": (1, 1, "0a37f7b438c7484c5d35"), "opaque": (1.02, 1.16, "be8af5a507bbce62042e"),
                    "frontend": (1, 1.02, "be5899b0442f87f07b74"), "ulmer-fraktur": (.78, .86, "ef362b179d03d692dfd3")}
        check(engine + ": optical roles and preview cuts", {r[0] for r in roles} == set(expected)
              and all((d, l) == expected[k][:2] and expected[k][2] in a and expected[k][2] in b and bigger
                      for k, d, l, a, b, bigger in roles), roles)
        page.goto(BASE_PRIVATE + "/architektur/")
        buttons = page.locator(".modes button[data-mode]")
        states = []
        for mode in ("1", "0", "1"):
            if states:
                page.locator(f'.modes button[data-mode="{mode}"]').click()
            states.append((page.locator(".gallery").get_attribute("data-mode"),
                           buttons.evaluate_all("bs=>bs.filter(b=>b.ariaPressed==='true').map(b=>b.dataset.mode)")))
        check(engine + ": Masonry and ARIA agree", buttons.count() == 2 and states == [(x, [x]) for x in ("1", "0", "1")], states)
        page.goto(BASE_PRIVATE + "/about/")
        fit = page.locator(".profile-intro img").first.evaluate("""async img=>{
          await img.decode(); const r=img.getBoundingClientRect();
          return getComputedStyle(img).objectFit==='contain'||Math.abs(r.width/r.height-img.naturalWidth/img.naturalHeight)<.01
        }""")
        check(engine + ": portrait proportions", fit)
        c = page.locator("footer .signoff-word").first
        c.hover()
        state = c.evaluate("""el=>[getComputedStyle(el).fontVariationSettings,el.getAnimations().length,
                                  el.parentElement.textContent.trim()]""")
        check(engine + ": reduced motion, safe Mono in one word",
              '"wght" 450' in state[0] and '"wdth" 0' in state[0] and '"mono" 100' in state[0] and not state[1] and len(state[2]) > 1, state)
    finally:
        page.close()


def run_engine(pw, engine_name):
    launcher = getattr(pw, engine_name)
    browser = launcher.launch()
    eng = {"overflow_issues": [], "page_errors": [], "routes_checked": 0}
    try:
        contracts(browser, engine_name)
        if sys.argv[1:] == ["--contracts-only"]:
            return
        # Check key routes across Desktop (1440x900) and Mobile (390x844 & 320x700)
        key_routes = [
            "/", "/work/", "/fotografie/", "/architektur/", "/type/", "/rift/",
            "/ulmer-fraktur/", "/opaque/", "/frontend/", "/projects/", "/about/",
            "/oase/", "/kontakt/", "/blog/", "/suche/", "/digitale-skulptur/",
        ]
        for vp_name, w, h, scheme in [
            ("desktop-dark", 1440, 900, "dark"),
            ("desktop-light", 1440, 900, "light"),
            ("mobile-390-dark", 390, 844, "dark"),
            ("mobile-320-light", 320, 700, "light"),
        ]:
            ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme=scheme)
            page = ctx.new_page()
            page.on("pageerror", lambda e, vn=vp_name: eng["page_errors"].append(f"{engine_name}/{vn}: {e}"))
            for route in key_routes:
                if vp_name == "mobile-320-light" and route not in ("/", "/about/", "/kontakt/", "/type/", "/rift/", "/architektur/", "/fotografie/"):
                    continue
                if vp_name == "desktop-light" and route not in ("/", "/about/", "/kontakt/", "/type/", "/rift/", "/oase/", "/projects/"):
                    continue
                resp = page.goto(BASE_PRIVATE + route, wait_until="load")
                page.evaluate("document.fonts.ready")
                eng["routes_checked"] += 1
                if resp.status != 200:
                    eng["page_errors"].append(f"{engine_name}/{vp_name}{route}: HTTP {resp.status}")
                ov = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                if ov:
                    sw = page.evaluate("document.documentElement.scrollWidth")
                    eng["overflow_issues"].append(f"{engine_name}/{vp_name}{route}: scrollWidth={sw} > {w}")
            ctx.close()

        # Deep functional checks + Chromium visual captures
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark")
        page = ctx.new_page()
        page.on("pageerror", lambda e: eng["page_errors"].append(f"{engine_name}/deep: {e}"))

        # 1. Index N05A + No Profil outline + Underline offset (OA-RC1-09, OA-RC1-14)
        page.goto(BASE_PRIVATE + "/", wait_until="load")
        page.evaluate("document.fonts.ready")
        page.click("#menu")
        page.wait_for_timeout(120)
        n05a_text = page.locator('#primary a[href="/type/"]').inner_text()
        n05a_aria = page.locator('#primary a[href="/type/"]').get_attribute("aria-label")
        profil_border = page.evaluate("getComputedStyle(document.querySelector('#primary a[href=\"/about/\"]')).borderInlineStartWidth")
        eng["underline_offset"] = page.evaluate("getComputedStyle(document.querySelector('#primary a[href=\"/blog/\"]')).textUnderlineOffset")
        check(f"{engine_name}: OA-RC1-09 N05A label", n05a_text.strip() == "N05A" and n05a_aria == "N05A Type Foundry", f"{n05a_text}/{n05a_aria}")
        check(f"{engine_name}: OA-RC1-14 Profil border-inline-start removed", profil_border == "0px", profil_border)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-09-14-index-menu.png"))
        page.click("#menu")

        # 2. Hero slide Oase full cover (OA-RC1-13)
        for _ in range(3):
            page.click('[data-slide="1"]')
            page.wait_for_timeout(100)
        oase_fit = page.evaluate("getComputedStyle(document.querySelector('.hero .slide:not([hidden]) img')).objectFit")
        check(f"{engine_name}: OA-RC1-13 Oase hero object-fit cover", oase_fit == "cover", oase_fit)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-13-oase-hero.png"))

        # 3. Manifest 3 words + consolidated links (OA-RC1-05)
        manifest_links = page.evaluate("[...document.querySelectorAll('.manifest a')].map(a => a.textContent.trim())")
        foundry_head_links = page.evaluate("[...document.querySelectorAll('.home-foundry .section-head a')].map(a => a.textContent.trim())")
        check(f"{engine_name}: OA-RC1-05 Manifest links consolidated", manifest_links == ["Alle Schriftfamilien →", "Rift ausprobieren →"] and foundry_head_links == ["N05A Type Foundry"], f"{manifest_links} / {foundry_head_links}")
        if engine_name == "chromium":
            page.locator(".manifest").scroll_into_view_if_needed()
            page.wait_for_timeout(200)
            page.screenshot(path=str(OUT / "rc1-05-manifest-rest.png"))
            page.locator(".manifest-weight").hover()
            page.wait_for_timeout(500)
            page.screenshot(path=str(OUT / "rc1-05-manifest-identitaet-hover.png"))
            page.locator(".manifest-mono").hover()
            page.wait_for_timeout(500)
            page.screenshot(path=str(OUT / "rc1-05-manifest-digitales-hover.png"))

        # 4. Rift Homepage Futur 100 (OA-RC1-04)
        page.locator(".foundry-callout-wrap").scroll_into_view_if_needed()
        page.wait_for_timeout(150)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-04-rift-home-rest.png"))
        page.click("[data-rift-futr-toggle]")
        page.wait_for_timeout(500)
        futr_fvs = page.evaluate("getComputedStyle(document.querySelector('.callout-word')).fontVariationSettings")
        check(f"{engine_name}: OA-RC1-04 Rift Futur 100 toggle", "futr" in futr_fvs and "100" in futr_fvs, futr_fvs)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-04-rift-home-futr100.png"))

        # 5. Type overview: Optical harmonization + Ulmer Filled + Ligature (OA-RC1-02, 03, 15, 16)
        page.goto(BASE_PRIVATE + "/type/", wait_until="load")
        page.evaluate("document.fonts.ready")
        ff_settings = page.evaluate("getComputedStyle(document.querySelector('h2.type-ligatures')).fontFeatureSettings")
        check(f"{engine_name}: OA-RC1-16 dlig enabled on Schriftfamilien", "dlig" in ff_settings, ff_settings)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-02-03-15-16-type-overview.png"), full_page=True)

        # 6. Rift page: Opaque pair link readable + tester single variant + no rift slider + leading max 1.4 + note outside form (OA-RC1-06, 07)
        page.goto(BASE_PRIVATE + "/rift/", wait_until="load")
        page.evaluate("document.fonts.ready")
        pair_font = page.evaluate("getComputedStyle(document.querySelector('.foundry-pair')).fontFamily")
        rift_variants = page.evaluate("document.querySelectorAll('.tester select[name=\"variant\"] option').length")
        rift_slider_exists = page.evaluate("!!document.querySelector('.tester input[name=\"rift\"]')")
        leading_max = page.evaluate("document.querySelector('.tester input[name=\"leading\"]').max")
        note_outside = page.evaluate("!document.querySelector('.tester .tester-note') && !!document.querySelector('.tester-note')")
        check(f"{engine_name}: OA-RC1-06 Opaque pair legible font", "f-be8af5a507bbce62042e" not in pair_font, pair_font)
        check(f"{engine_name}: OA-RC1-07 Rift tester single variant", rift_variants == 1, rift_variants)
        check(f"{engine_name}: OA-RC1-07 Rift slider hidden", not rift_slider_exists, rift_slider_exists)
        check(f"{engine_name}: OA-RC1-07 Leading max <= 1.4", float(leading_max) <= 1.4, leading_max)
        check(f"{engine_name}: OA-RC1-07 Note outside tester form", note_outside, note_outside)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-06-rift-hero-opaque.png"))
            page.locator("#probe").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT / "rc1-07-rift-tester.png"))

        # 7. Ulmer Fraktur tester: font-optical-sizing none (OA-RC1-17)
        page.goto(BASE_PRIVATE + "/ulmer-fraktur/#probe", wait_until="load")
        page.evaluate("document.fonts.ready")
        uf_os = page.evaluate("getComputedStyle(document.querySelector('.tester textarea')).fontOpticalSizing")
        check(f"{engine_name}: OA-RC1-17 Ulmer tester optical-sizing none", uf_os == "none", uf_os)
        if engine_name == "chromium":
            page.locator(".tester input[name='size']").fill("36")
            page.locator(".tester input[name='size']").dispatch_event("input")
            page.wait_for_timeout(100)
            page.screenshot(path=str(OUT / "rc1-17-ulmer-tester-36px.png"))
            page.locator(".tester input[name='size']").fill("140")
            page.locator(".tester input[name='size']").dispatch_event("input")
            page.wait_for_timeout(100)
            page.screenshot(path=str(OUT / "rc1-17-ulmer-tester-140px.png"))

        # 8. Fotografie: Text vor Bild + no visible "5 Serien" (OA-RC1-10, 19)
        page.goto(BASE_PRIVATE + "/fotografie/", wait_until="load")
        page.evaluate("document.fonts.ready")
        has_billboard = page.evaluate("!!document.querySelector('.intro .billboard img')")
        status_sr_only = page.evaluate("document.querySelector('[data-filter-status]').classList.contains('sr-only')")
        check(f"{engine_name}: OA-RC1-10 Fotografie Text vor Bild", has_billboard, has_billboard)
        check(f"{engine_name}: OA-RC1-19 5 Serien hidden visually", status_sr_only, status_sr_only)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-10-19-fotografie.png"))

        # 9. Architektur: "13 Fotografien ↓" + Masonry default (OA-RC1-08, 20)
        page.goto(BASE_PRIVATE + "/architektur/", wait_until="load")
        page.evaluate("document.fonts.ready")
        badge = page.locator(".plate-count").inner_text()
        gmode = page.evaluate("document.querySelector('.gallery').dataset.mode")
        check(f"{engine_name}: OA-RC1-20 13 Fotografien badge", badge == "13 Fotografien ↓", badge)
        check(f"{engine_name}: OA-RC1-08 Masonry default mode=1", gmode == "1", gmode)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-20-architektur-header.png"))
            page.locator("#strecke").scroll_into_view_if_needed()
            page.wait_for_timeout(200)
            page.screenshot(path=str(OUT / "rc1-08-architektur-masonry.png"))

        # 10. Software: First-Letter-Wide (OA-RC1-18)
        page.goto(BASE_PRIVATE + "/projects/", wait_until="load")
        page.evaluate("document.fonts.ready")
        if engine_name == "chromium":
            page.locator(".softindex a").first.hover()
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / "rc1-18-software-hover.png"))

        # 11. Profil layout + Footer signoff K fix (OA-RC1-12, 21)
        page.goto(BASE_PRIVATE + "/about/", wait_until="load")
        page.evaluate("document.fonts.ready")
        page.evaluate("Promise.race([Promise.all([...document.images].filter(i => i.loading !== 'lazy' || i.complete).map(i => i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 2000))])")
        prof_gap = page.evaluate("""(() => {
            const p = document.querySelector('.profile-intro').getBoundingClientRect();
            const n = document.querySelector('.profile-intro nav').getBoundingClientRect();
            return p.bottom - n.bottom;
        })()""")
        check(f"{engine_name}: OA-RC1-21 Profile buttons clear divider", prof_gap >= 32, round(prof_gap, 1))
        if engine_name == "chromium":
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT / "rc1-21-profile-desktop.png"))
            page.locator("footer .signoff").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT / "rc1-12-footer-kontakt-fixed.png"))

        # 12. Oase "App-Konzept" K fix (OA-RC1-22)
        page.goto(BASE_PRIVATE + "/oase/", wait_until="load")
        page.evaluate("document.fonts.ready")
        if engine_name == "chromium":
            page.locator("#kontext").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT / "rc1-22-oase-konzept-fixed.png"))

        # 13. Kontakt new minimalist stage + hover yellow + no footer signoff + no theme leak (OA-RC1-23)
        page.goto(BASE_PRIVATE + "/kontakt/", wait_until="load")
        page.evaluate("document.fonts.ready")
        has_signoff = page.evaluate("!!document.querySelector('footer .signoff')")
        pill_href = page.locator(".contact-pill").get_attribute("href")
        stored_before = page.evaluate("localStorage.getItem('shaye-theme')")
        check(f"{engine_name}: OA-RC1-23 No footer signoff on kontakt", not has_signoff, has_signoff)
        check(f"{engine_name}: OA-RC1-23 mailto href", pill_href == "mailto:mailme@shaye.de", pill_href)
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-23-kontakt-rest.png"))
        page.locator(".contact-pill").hover()
        page.wait_for_timeout(500)
        bg_hover = page.evaluate("getComputedStyle(document.body).backgroundColor")
        btn_bg_hover = page.evaluate("getComputedStyle(document.querySelector('.contact-pill')).backgroundColor")
        stored_after = page.evaluate("localStorage.getItem('shaye-theme')")
        check(f"{engine_name}: OA-RC1-23 Hover turns page yellow & pill black", "254, 219, 67" in bg_hover and "16, 16, 16" in btn_bg_hover, f"body={bg_hover}, btn={btn_bg_hover}")
        check(f"{engine_name}: OA-RC1-23 Hover does not leak theme", stored_before == stored_after, f"{stored_before} -> {stored_after}")
        if engine_name == "chromium":
            page.screenshot(path=str(OUT / "rc1-23-kontakt-hover-yellow.png"))

        # 14. Theme explicit only light / only dark meta sync
        page.goto(BASE_PRIVATE + "/", wait_until="load")
        page.click("#theme")
        page.wait_for_timeout(100)
        meta_content = page.evaluate("document.querySelector('meta[name=\"color-scheme\"]').content")
        check(f"{engine_name}: Theme meta color-scheme explicit", meta_content in ("only light", "only dark"), meta_content)

        # 15. Preview /system/#vergleich & #nachabnahme (OA-RC1-01, Section 55/56)
        if engine_name == "chromium":
            page.goto(BASE_PREVIEW + "/system/#vergleich", wait_until="load")
            page.evaluate("document.fonts.ready")
            page.locator(".hero-study-item").first.scroll_into_view_if_needed()
            page.wait_for_timeout(400)
            page.screenshot(path=str(OUT / "rc1-01-hero-studies.png"), full_page=False)
            page.goto(BASE_PREVIEW + "/system/#nachabnahme", wait_until="load")
            page.evaluate("document.fonts.ready")
            page.locator("#nachabnahme").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / "rc1-56-nachabnahme.png"))

            # Mobile screenshots
            mctx = browser.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark")
            mp = mctx.new_page()
            for slug, fname in [("/", "rc1-mobile-home.png"), ("/about/", "rc1-mobile-profile.png"), ("/kontakt/", "rc1-mobile-kontakt.png")]:
                mp.goto(BASE_PRIVATE + slug, wait_until="load")
                mp.evaluate("document.fonts.ready")
                mp.evaluate("Promise.race([Promise.all([...document.images].filter(i => i.loading !== 'lazy' || i.complete).map(i => i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 1500))])")
                mp.wait_for_timeout(150)
                mp.screenshot(path=str(OUT / fname))
            mctx.close()

        # 16. No-JS check on kontakt + architektur + home
        nj = browser.new_context(viewport={"width": 1440, "height": 900}, java_script_enabled=False)
        np = nj.new_page()
        np.goto(BASE_PRIVATE + "/kontakt/", wait_until="load")
        check(f"{engine_name}: NoJS kontakt pill usable", np.locator(".contact-pill").get_attribute("href") == "mailto:mailme@shaye.de")
        np.goto(BASE_PRIVATE + "/architektur/", wait_until="load")
        check(f"{engine_name}: NoJS architektur masonry default", np.evaluate("document.querySelector('.gallery').dataset.mode") == "1")
        nj.close()

        ctx.close()
    finally:
        browser.close()
    results["engines"][engine_name] = eng


with sync_playwright() as pw:
    for engine in ("chromium", "firefox", "webkit"):
        print(f"\n=== ENGINE: {engine} ===", flush=True)
        run_engine(pw, engine)

summary_path = OUT / "rc1-browser-report.json"
summary_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

failed = [a for a in results["assertions"] if not a["pass"]]
errs = [e for en in results["engines"].values() for e in en["page_errors"] + en["overflow_issues"]]
print(f"\nSUMMARY: {len(results['assertions']) - len(failed)}/{len(results['assertions'])} assertions PASS, {len(errs)} page/overflow errors")
if errs:
    print("ERRORS:", errs)
if failed or errs:
    sys.exit(1)
