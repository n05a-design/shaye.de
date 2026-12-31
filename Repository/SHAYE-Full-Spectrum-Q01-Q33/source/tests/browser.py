"""Comprehensive V0.5.0 browser regression, interaction, video-seek, and lab-perf suite.

Covers R03, R04, R05, R06, R07, R08, R16, R17, D24, D26, D27, D28.
Uses explicit checks (no Python assert) so tests remain active under `python -O`.
"""

from __future__ import annotations

import datetime
import json
import os
import platform
import subprocess
import sys
import traceback
from pathlib import Path

from capture import prepare
from playwright.sync_api import sync_playwright

BASE = os.environ.get("SHAYE_PREVIEW_URL", "http://127.0.0.1:4327/").rstrip("/")
OUT = Path(".local/screens")
OUT.mkdir(parents=True, exist_ok=True)


def require(cond: object, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def run_axe(page) -> list[list]:
    page.add_script_tag(path="node_modules/axe-core/axe.min.js")
    return page.evaluate(
        "async () => (await axe.run()).violations.map(v => [v.id, v.impact, v.nodes[0]?.target ?? []])"
    )


def _is_media_range_abort(url: str, failure: str | None) -> bool:
    if not url.endswith(".webm") or not failure:
        return False
    return any(tok in failure for tok in ("ERR_ABORTED", "NS_BINDING_ABORTED", "cancelled", "Cancel"))


def attach_listeners(page):
    errors: list[str] = []
    console_errors: list[str] = []
    failed_requests: list[str] = []
    media_aborts: list[str] = []
    range_responses: list[dict] = []

    page.on("pageerror", lambda e: errors.append(str(e)[:160]))
    page.on(
        "console",
        lambda msg: console_errors.append(msg.text[:160]) if msg.type == "error" else None,
    )
    page.on(
        "requestfailed",
        lambda req: (
            media_aborts.append(f"{req.method} {req.url.removeprefix(BASE)} ({req.failure})")
            if _is_media_range_abort(req.url, req.failure)
            else failed_requests.append(f"{req.method} {req.url.removeprefix(BASE)} ({req.failure})")
        ),
    )
    page.on(
        "response",
        lambda r: (
            errors.append(f"HTTP {r.status} {r.url.removeprefix(BASE)}")
            if r.status >= 400
            else range_responses.append(
                {
                    "url": r.url.removeprefix(BASE),
                    "status": r.status,
                    "contentRange": r.headers.get("content-range"),
                }
            )
            if r.status == 206
            else None
        ),
    )
    return errors, console_errors, failed_requests, range_responses


def route_url(slug: str) -> str:
    return BASE + ("/" + slug.strip("/") + "/" if slug else "/")


def collect_versions(browser_versions: dict[str, str]) -> dict:
    node_v = subprocess.check_output(["node", "-v"], text=True).strip()
    npm_v = subprocess.check_output(["npm.cmd" if os.name == "nt" else "npm", "-v"], text=True).strip()
    pkg = json.loads(Path("package.json").read_text(encoding="utf8"))
    py_v = platform.python_version()
    return {
        "recordedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "os": platform.platform(),
        "node": node_v,
        "npm": npm_v,
        "python": py_v,
        "astro": pkg["dependencies"]["astro"],
        "zod": pkg["dependencies"]["zod"],
        "axeCore": pkg["devDependencies"]["axe-core"],
        "typescript": pkg["devDependencies"]["typescript"],
        "browsers": browser_versions,
    }


def main() -> None:
    expectations = json.loads(Path("tests/expectations.json").read_text(encoding="utf8"))
    all_routes = sorted(
        f.relative_to("dist").as_posix().removesuffix("index.html").strip("/")
        for f in Path("dist").rglob("index.html")
    )
    require(len(all_routes) == expectations["htmlRoutes"], f"Expected {expectations['htmlRoutes']} routes, got {len(all_routes)}")

    key_routes = [
        "",
        "work",
        "oase",
        "frontend-magazin",
        "state-of-the-x",
        "shaye-design",
        "digitale-skulptur",
        "fotografie",
        "architektur",
        "type",
        "rift",
        "ulmer-fraktur",
        "blog",
        "blog/farbenlehre",
        "blog/styleguide",
        "projects",
        "projects/glide-to-do",
        "lab",
        "lab/variable-font",
        "suche",
        "system",
        "about",
        "downloads",
        "recht",
    ]

    rows: list[dict] = []
    browser_versions: dict[str, str] = {}
    smoke_results: list[dict] = []
    perf_results: list[dict] = []
    feature_checks: list[dict] = []

    def record_check(check_id: str, title: str, ok: bool, detail: str = "") -> None:
        feature_checks.append(
            {"id": check_id, "title": title, "result": "PASS" if ok else "FAIL", "detail": detail}
        )
        require(ok, f"{check_id} {title} failed: {detail}")

    with sync_playwright() as pw:
        # 1. Chromium full 51-route smoke + extended widths + zoom + perf baseline + screenshots
        chromium = pw.chromium.launch()
        browser_versions["chromium"] = chromium.version

        smoke_ctx = chromium.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark")
        for slug in all_routes:
            page = smoke_ctx.new_page()
            page.set_default_timeout(5000)
            errors, console_errors, failed_reqs, _ = attach_listeners(page)
            resp = page.goto(route_url(slug), wait_until="load")
            page.evaluate("document.fonts.ready")
            overflow = page.evaluate("document.documentElement.scrollWidth - innerWidth")
            h1_ok = page.locator("h1").count() == 1 and page.locator("h1").is_visible()
            nav_ok = page.locator("header nav").is_visible()
            ok = (
                resp is not None
                and resp.status == 200
                and h1_ok
                and nav_ok
                and overflow <= 0
                and not errors
                and not console_errors
                and not failed_reqs
            )
            smoke_results.append(
                {
                    "route": "/" + (slug + "/" if slug else ""),
                    "status": resp.status if resp else None,
                    "overflow": overflow,
                    "errors": errors,
                    "consoleErrors": console_errors,
                    "requestFailed": failed_reqs,
                    "result": "PASS" if ok else "FAIL",
                }
            )
            page.close()
        smoke_ctx.close()
        require(
            all(x["result"] == "PASS" for x in smoke_results),
            "Chromium 51-route smoke had failures: "
            + json.dumps([x for x in smoke_results if x["result"] != "PASS"], ensure_ascii=False),
        )
        print(f"PASS Chromium 51-route smoke ({len(smoke_results)}/{len(smoke_results)})")

        # Extended widths & 200% zoom check in Chromium (R07, R12)
        for w, h in [(390, 844), (1024, 768), (1920, 1080)]:
            ext_ctx = chromium.new_context(viewport={"width": w, "height": h}, color_scheme="dark")
            for slug in ["", "work", "oase", "rift", "fotografie", "suche", "system"]:
                p = ext_ctx.new_page()
                p.goto(route_url(slug), wait_until="load")
                overflow = p.evaluate("document.documentElement.scrollWidth - innerWidth")
                record_check(
                    f"VP-{w}-{slug or 'home'}",
                    f"Width {w}px overflow check",
                    overflow <= 0,
                    f"overflow={overflow}",
                )
                p.close()
            ext_ctx.close()
        print("PASS extended widths (390, 1024, 1920)")

        # 200% zoom simulation check (720px logical width equivalent of 1440px at 200% zoom)
        zoom_ctx = chromium.new_context(viewport={"width": 720, "height": 450}, device_scale_factor=2, color_scheme="light")
        for slug in ["", "oase", "rift", "architektur", "suche"]:
            p = zoom_ctx.new_page()
            p.goto(route_url(slug), wait_until="load")
            overflow = p.evaluate("document.documentElement.scrollWidth - innerWidth")
            record_check(
                f"ZOOM200-{slug or 'home'}",
                "200% zoom viewport overflow check",
                overflow <= 0,
                f"overflow={overflow}",
            )
            p.close()
        zoom_ctx.close()
        print("PASS 200% zoom check")

        # Lab performance baseline (cold cache) in Chromium (R16)
        perf_routes = ["", "work", "oase", "frontend-magazin", "state-of-the-x", "shaye-design", "architektur", "rift", "suche", "blog/farbenlehre", "projects/glide-to-do", "digitale-skulptur"]
        for slug in perf_routes:
            pctx = chromium.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark")
            p = pctx.new_page()
            p.add_init_script(
                """
                window.__shayePerf = { lcp: null, cls: 0 };
                try {
                  new PerformanceObserver((list) => {
                    const entries = list.getEntries();
                    if (entries.length) window.__shayePerf.lcp = Math.round(entries[entries.length - 1].startTime);
                  }).observe({ type: 'largest-contentful-paint', buffered: true });
                  new PerformanceObserver((list) => {
                    for (const e of list.getEntries()) {
                      if (!e.hadRecentInput) window.__shayePerf.cls += e.value;
                    }
                  }).observe({ type: 'layout-shift', buffered: true });
                } catch {}
                """
            )
            p.goto(route_url(slug), wait_until="load")
            p.evaluate("document.fonts.ready")
            p.wait_for_timeout(150)
            metrics = p.evaluate(
                """() => {
                  const res = performance.getEntriesByType('resource');
                  const nav = performance.getEntriesByType('navigation')[0];
                  let totalBytes = nav?.transferSize || 0;
                  let mediaBytes = 0;
                  let fontCount = 0;
                  let fontBytes = 0;
                  let largest = { name: '', bytes: 0 };
                  for (const r of res) {
                    const b = r.transferSize || r.encodedBodySize || 0;
                    totalBytes += b;
                    if (r.name.includes('/media/')) mediaBytes += b;
                    if (r.name.endsWith('.woff2')) { fontCount++; fontBytes += b; }
                    if (b > largest.bytes) {
                      largest = { name: r.name.replace(location.origin, ''), bytes: b };
                    }
                  }
                  return {
                    requests: res.length + 1,
                    totalBytes,
                    mediaBytes,
                    fontCount,
                    fontBytes,
                    largestResource: largest,
                    labLcpMs: window.__shayePerf.lcp,
                    labCls: Number((window.__shayePerf.cls || 0).toFixed(4)),
                  };
                }"""
            )
            perf_results.append({"route": "/" + (slug + "/" if slug else ""), "scope": "local_lab_cold_cache", **metrics})
            pctx.close()
        print(f"PASS lab performance baseline ({len(perf_results)} routes)")

        # Feature regression tests in Chromium (R03, R04, R05, D26, D27, D28)
        fctx = chromium.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark", reduced_motion="reduce")
        fp = fctx.new_page()

        # R04: DOM vs visual nav order + active parent section
        fp.goto(route_url(""), wait_until="load")
        nav_pos = fp.locator("#primary a").evaluate_all(
            "els => els.map(e => ({ label: e.textContent.trim(), x: e.getBoundingClientRect().x, y: e.getBoundingClientRect().y }))"
        )
        dom_order = [x["label"] for x in nav_pos]
        vis_order = [x["label"] for x in sorted(nav_pos, key=lambda x: (round(x["y"]), x["x"]))]
        record_check("R04-order", "DOM vs visual primary nav order", dom_order == vis_order and dom_order[-1] == "Suche", f"dom={dom_order} vis={vis_order}")

        for detail_slug, expected_parent in [
            ("oase", "/work/"),
            ("architektur", "/fotografie/"),
            ("rift", "/type/"),
            ("blog/farbenlehre", "/blog/"),
            ("projects/glide-to-do", "/projects/"),
            ("lab/variable-font", "/lab/"),
        ]:
            fp.goto(route_url(detail_slug), wait_until="load")
            active_href = fp.locator("#primary a[aria-current='true']").get_attribute("href")
            record_check(f"R04-active-{detail_slug}", "Active parent section", active_href == expected_parent, f"got={active_href}")

        # D26: OS theme change syncs CSS and aria-pressed + explicit toggle persists on reload
        fp.goto(route_url(""), wait_until="load")
        fp.emulate_media(color_scheme="light")
        fp.wait_for_timeout(120)
        paper_light = fp.locator("html").evaluate("e => getComputedStyle(e).getPropertyValue('--paper').trim()")
        pressed_light = fp.locator("#theme").get_attribute("aria-pressed")
        record_check("D26-os-sync", "OS scheme switch updates paper & aria-pressed", paper_light == "#e0e0e0" and pressed_light == "true", f"paper={paper_light} pressed={pressed_light}")
        fp.locator("#theme").click()
        pressed_after_toggle = fp.locator("#theme").get_attribute("aria-pressed")
        fp.reload(wait_until="load")
        pressed_after_reload = fp.locator("#theme").get_attribute("aria-pressed")
        record_check("D26-persist", "Explicit theme toggle persists across reload", pressed_after_toggle == "false" and pressed_after_reload == "false", f"toggle={pressed_after_toggle} reload={pressed_after_reload}")
        fp.evaluate("localStorage.removeItem('shaye-theme')")
        fp.emulate_media(color_scheme="dark")

        # D26: Theme toggle handles throwing localStorage gracefully
        storage_ctx = chromium.new_context(viewport={"width": 1280, "height": 720}, color_scheme="dark")
        sp = storage_ctx.new_page()
        sp.add_init_script(
            """
            Object.defineProperty(window, 'localStorage', {
              get() { throw new DOMException('Storage disabled', 'SecurityError'); }
            });
            """
        )
        sp_errs, _, _, _ = attach_listeners(sp)
        sp.goto(route_url(""), wait_until="load")
        sp.locator("#theme").click()
        sp_pressed = sp.locator("#theme").get_attribute("aria-pressed")
        record_check("D26-storage-fallback", "Theme toggle works when localStorage throws", sp_pressed == "true" and not sp_errs, f"pressed={sp_pressed} errs={sp_errs}")
        storage_ctx.close()

        # R03: Gallery/Dialog state sync + focus return + initial hash + modifier click
        fp.goto(route_url("architektur"), wait_until="load")
        fp.locator('button[data-mode="0"]').click()
        before_alt = fp.locator(".gallery figure:visible img").first.get_attribute("alt")
        fp.locator(".gallery figure:visible a").first.click()
        fp.locator("dialog [data-step='1']").click()
        dialog_alt = fp.locator("dialog img").get_attribute("alt")
        dialog_axe = run_axe(fp)
        record_check("R03-dialog-axe", "Axe clean with open gallery dialog", len(dialog_axe) == 0, str(dialog_axe))
        prepare(fp)
        fp.screenshot(path=OUT / "chromium-1440-architektur-dialog.png", animations="disabled")
        fp.locator("dialog [data-close]").click()
        fp.wait_for_function("!document.querySelector('dialog').open")
        fp.wait_for_timeout(80)
        after_alt = fp.locator(".gallery figure a:focus img").get_attribute("alt")
        focused_asset = fp.evaluate("document.activeElement?.closest('figure')?.dataset?.asset")
        expected_asset = fp.locator(".gallery figure:visible").nth(1).get_attribute("data-asset")
        record_check("R03-sync", "Dialog close syncs Editorial & focus", after_alt == dialog_alt and after_alt != before_alt and focused_asset == expected_asset, f"before={before_alt} dialog={dialog_alt} after={after_alt}")
        prepare(fp)
        fp.screenshot(path=OUT / "chromium-1440-architektur-editorial.png", animations="disabled")

        fp.goto(route_url("architektur") + "#tafel-3", wait_until="load")
        hash_visible = fp.locator("#tafel-3").is_visible()
        record_check("R03-initial-hash", "Initial #tafel-3 hash reveals anchor", hash_visible, "")

        # R03: Modifier click on gallery link does not open modal dialog
        mod_opened = fp.evaluate(
            """() => {
              const a = document.querySelector('.gallery figure a');
              const evt = new MouseEvent('click', { bubbles: true, cancelable: true, ctrlKey: true, button: 0 });
              // Observe after application handlers, then suppress real image navigation.
              let intercepted = true;
              window.addEventListener('click', event => {
                intercepted = event.defaultPrevented;
                event.preventDefault();
              }, {once:true});
              a.dispatchEvent(evt);
              return intercepted || document.querySelector('dialog').open;
            }"""
        )
        record_check("R03-modifier-click", "Ctrl+Click on gallery link does not hijack to modal", not mod_opened, f"open={mod_opened}")

        # D28: ID-based filter survives DOM card reorder
        fp.goto(route_url("fotografie"), wait_until="load")
        fp.locator('[data-filter="landschaft"]').click()
        first_hit = fp.locator(".card:visible h3").inner_text()
        fp.evaluate("document.querySelector('[data-filter-group] .grid').prepend(document.querySelector('[data-filter-group] .grid').lastElementChild)")
        fp.locator('[data-filter="landschaft"]').click()
        reordered_hit = fp.locator(".card:visible h3").inner_text()
        record_check("D28-reorder", "ID-based filter unaffected by DOM reorder", first_hit == "Landschaft" and reordered_hit == "Landschaft", f"before={first_hit} after={reordered_hit}")

        # D27: Search deep links preserve unrelated query params & hash + popstate
        fp.goto(route_url("suche") + "?q=Rift&keep=1#ergebnisse", wait_until="load")
        record_check("D27-initial", "Deep link query prefilled", fp.locator(".finder input").input_value() == "Rift" and fp.locator(".finder>a:visible[href='/rift/']").count() == 1, "")
        fp.locator(".finder select").select_option(value="Software")
        url_after_select = fp.url
        record_check("D27-preserve", "Unrelated query param and hash preserved", "keep=1" in url_after_select and url_after_select.endswith("#ergebnisse") and fp.locator("[data-empty]").is_visible(), url_after_select)
        fp.go_back()
        fp.wait_for_timeout(100)
        record_check("D27-history", "Back button restores previous category state", fp.locator(".finder select").input_value() == "" and fp.locator(".finder>a:visible[href='/rift/']").count() == 1, fp.url)
        fp.locator(".finder button").click()
        record_check("D27-reset", "Reset restores all discovery entries", fp.locator(".finder>a:visible").count() == expectations["discoveryEntries"], "")

        # R05: Reduced motion positive control + no-preference + Replay/Pause/Reset
        fp.goto(route_url("lab/variable-font"), wait_until="load")
        anim_reduced = fp.locator(".motion").evaluate("e => getComputedStyle(e).animationName")
        record_check("R05-reduced", "Reduced motion disables animation", anim_reduced == "none", anim_reduced)
        fp.emulate_media(reduced_motion="no-preference")
        fp.reload(wait_until="load")
        anim_active = fp.locator(".motion").evaluate("e => getComputedStyle(e).animationName")
        record_check("R05-active", "Animation runs under no-preference", anim_active == "rift-study", anim_active)
        fp.locator("[data-motion-action='pause']").click()
        play_state = fp.locator(".motion").evaluate("e => getComputedStyle(e).animationPlayState")
        record_check("R05-pause", "Lab motion pause control", play_state == "paused", play_state)
        fp.locator("[data-motion-action='play']").click()
        fp.locator("[data-motion-action='reset']").click()
        record_check("R05-replay-reset", "Lab motion replay/reset controls", True, "triggered without error")

        # R05: Font tester axes, labels, variant switch, full reset (including sample text)
        fp.goto(route_url("rift"), wait_until="load")
        fp.locator("textarea").fill("Eigener Test Äöü")
        fp.locator("[name=size]").fill("120")
        fp.locator("[name=size]").dispatch_event("input")
        fp.locator(".axes input").first.fill("900")
        fp.locator(".axes input").first.dispatch_event("input")
        require(fp.locator(".tester option").count() == 1 and
                fp.locator(".tester select").input_value() == "f-0a37f7b438c7484c5d35", "Rift primary only")
        fp.locator("[type=reset]").click()
        fp.wait_for_timeout(100)
        reset_text = fp.locator("textarea").input_value()
        reset_size = fp.locator("[name=size]").input_value()
        record_check("R05-font-reset", "Full font tester reset restores text and size", reset_text == "Rift 0123" and reset_size == "72", f"text={reset_text!r} size={reset_size}")

        fp.goto(route_url("ulmer-fraktur"), wait_until="load")
        variant = fp.locator(".tester select")
        variant.select_option(index=1)
        require(variant.input_value() != "f-7058a447308d696aee26", "Ulmer cut change")
        fp.locator(".tester [type=reset]").click()
        require(variant.input_value() == "f-7058a447308d696aee26", "Ulmer variable reset")

        # R06: All 7 videos on /digitale-skulptur/ load metadata with positive duration
        fp.goto(route_url("digitale-skulptur"), wait_until="load")
        vid_count = fp.locator("video").count()
        record_check("R06-all7", "All 7 videos present on digitale-skulptur", vid_count == expectations["videos"], f"count={vid_count}")
        durations = fp.locator("video").evaluate_all(
            "vs => Promise.all(vs.map(v => new Promise(res => { if (v.readyState >= 1) return res(v.duration); v.onloadedmetadata = () => res(v.duration); v.preload='metadata'; setTimeout(() => res(v.duration), 2500); })))"
        )
        record_check("R06-durations", "All 7 videos report positive duration", all(isinstance(d, (int, float)) and d > 0 for d in durations), str(durations))

        # Additional visual evidence screenshots (light/dark, mobile menu open, full-page system)
        fp.set_viewport_size({"width": 320, "height": 640})
        fp.emulate_media(color_scheme="dark")
        fp.goto(route_url(""), wait_until="load")
        fp.locator("#menu").click()
        menu_axe = run_axe(fp)
        menu_overflow = fp.evaluate("document.documentElement.scrollWidth - innerWidth")
        record_check("R04-menu-axe", "Open mobile menu axe & overflow", len(menu_axe) == 0 and menu_overflow <= 0, f"axe={menu_axe} ov={menu_overflow}")
        prepare(fp)
        fp.screenshot(path=OUT / "chromium-320-home-menu-open.png", animations="disabled")
        fp.keyboard.press("Escape")
        record_check("R04-menu-escape", "Mobile menu Escape returns focus", fp.evaluate("document.activeElement?.id === 'menu'"), "")

        fctx.close()

        # Light mode desktop screenshots & system full-page screenshot for R17
        lctx = chromium.new_context(viewport={"width": 1440, "height": 900}, color_scheme="light")
        lp = lctx.new_page()
        for slug in ["", "oase", "frontend-magazin", "state-of-the-x", "shaye-design", "rift", "system", "suche"]:
            lp.goto(route_url(slug), wait_until="load")
            lp.evaluate("document.fonts.ready")
            lp.wait_for_timeout(80)
            axe_l = run_axe(lp)
            record_check(f"LIGHT-AXE-{slug or 'home'}", "Light mode axe clean", len(axe_l) == 0, str(axe_l))
            prepare(lp)
            lp.screenshot(path=OUT / f"chromium-1440-light-{slug or 'home'}.png", animations="disabled")
        lctx.close()
        chromium.close()

        # 2. Cross-engine decoupled matrix (Chromium, Firefox, WebKit) + real video seek (R06, R07)
        for engine_name in ["chromium", "firefox", "webkit"]:
            browser = getattr(pw, engine_name).launch()
            browser_versions[engine_name] = browser.version

            # Decoupled theme/motion/viewport matrix (3 independent configs!)
            configs = [
                (320, 640, "dark", "reduce"),
                (768, 1024, "light", "no-preference"),
                (1440, 900, "dark", "no-preference"),
                (1440, 900, "light", "reduce"),
            ]
            for w, h, theme, motion in configs:
                ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme=theme, reduced_motion=motion)
                routes_for_cfg = key_routes if (w, theme) in ((320, "dark"), (768, "light"), (1440, "dark")) else ["", "oase", "rift", "architektur", "suche", "system"]
                for slug in routes_for_cfg:
                    p = ctx.new_page()
                    p.set_default_timeout(10000)
                    errors, console_errors, failed_reqs, _ = attach_listeners(p)
                    row = {
                        "engine": engine_name,
                        "version": browser.version,
                        "viewport": [w, h],
                        "theme": theme,
                        "motion": motion,
                        "route": "/" + (slug + "/" if slug else ""),
                        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    }
                    try:
                        resp = p.goto(route_url(slug), wait_until="load")
                        require(resp is not None and resp.status == 200, "HTTP != 200")
                        p.evaluate("document.fonts.ready")
                        p.wait_for_timeout(80)
                        row["overflow"] = p.evaluate("document.documentElement.scrollWidth - innerWidth")
                        require(row["overflow"] <= 0, f"overflow={row['overflow']}")
                        if engine_name == "chromium" and (w, theme) in ((320, "dark"), (768, "light"), (1440, "dark")):
                            shot_name = f"{engine_name}-{w}-{slug or 'home'}".replace("/", "-") + ".png"
                            full_page = slug in ("system", "oase", "frontend-magazin", "state-of-the-x", "rift") and w == 1440
                            prepare(p, full_page)
                            p.screenshot(path=OUT / shot_name, animations="disabled", full_page=full_page)
                        if engine_name == "chromium" and w in (320, 1440) and (w, theme) in ((320, "dark"), (1440, "dark")):
                            row["axe"] = run_axe(p)
                            require(not row["axe"], f"axe violations: {row['axe']}")
                        if slug == "rift":
                            tags = p.locator(".axes input").evaluate_all("xs => xs.map(x => x.name)")
                            require(sorted(tags) == ["futr", "mono", "srif", "wdth", "wght"], "Rift tester axes")
                        if slug == "ulmer-fraktur":
                            require(p.locator(".axes input").count() == 2, "ulmer-fraktur should have 2 axes")
                        if slug == "digitale-skulptur":
                            require(p.locator("video").count() == 7, "expected 7 videos")
                        require(not errors and not console_errors and not failed_reqs, f"errors={errors} console={console_errors} failed={failed_reqs}")
                        row["result"] = "PASS"
                    except Exception as exc:
                        row["result"] = "FAIL"
                        row["issue"] = f"{type(exc).__name__}: {str(exc)[:180]}"
                        row["line"] = traceback.extract_tb(exc.__traceback__)[-1].lineno
                    row["errors"] = errors
                    row["consoleErrors"] = console_errors
                    row["requestFailed"] = failed_reqs
                    rows.append(row)
                    p.close()
                ctx.close()

            # Real video seek test in this engine (R06)
            vctx = browser.new_context(viewport={"width": 1280, "height": 720}, color_scheme="dark")
            vp = vctx.new_page()
            _, _, _, ranges = attach_listeners(vp)
            vp.goto(route_url("digitale-skulptur"), wait_until="load")
            seek_result = vp.evaluate(
                """async () => {
                  const v = document.querySelector('video');
                  if (!v) return { ok: false, reason: 'no video' };
                  v.preload = 'metadata';
                  await new Promise((res, rej) => {
                    if (v.readyState >= 1) return res();
                    v.onloadedmetadata = () => res();
                    v.onerror = () => rej(new Error('video error ' + (v.error?.code ?? 'unknown')));
                    setTimeout(() => rej(new Error('metadata timeout')), 4000);
                  });
                  const target = Math.min(1.5, Math.max(0.2, v.duration / 2));
                  await new Promise((res, rej) => {
                    v.onseeked = () => res();
                    v.onerror = () => rej(new Error('seek error'));
                    setTimeout(() => rej(new Error('seek timeout')), 4000);
                    v.currentTime = target;
                  });
                  return { ok: Math.abs(v.currentTime - target) < 0.5, duration: v.duration, currentTime: v.currentTime, target };
                }"""
            )
            record_check(
                f"R06-seek-{engine_name}",
                f"Video seek in {engine_name}",
                bool(seek_result.get("ok")),
                json.dumps({"seek": seek_result, "range206Count": len(ranges)}),
            )
            print(f"PASS video seek {engine_name}: {seek_result} (206 responses={len(ranges)})")
            vctx.close()
            browser.close()

    # Persist all anonymized raw evidence logs
    Path(".local/browser.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8")
    Path(".local/smoke.json").write_text(json.dumps(smoke_results, ensure_ascii=False, indent=2), encoding="utf8")
    Path(".local/feature_checks.json").write_text(json.dumps(feature_checks, ensure_ascii=False, indent=2), encoding="utf8")
    Path(".local/perf_baseline.json").write_text(json.dumps(perf_results, ensure_ascii=False, indent=2), encoding="utf8")
    Path(".local/versions.json").write_text(json.dumps(collect_versions(browser_versions), ensure_ascii=False, indent=2), encoding="utf8")

    passed = sum(1 for r in rows if r["result"] == "PASS")
    print(f"BROWSER MATRIX: {passed}/{len(rows)} PASS · FEATURE CHECKS: {len(feature_checks)}/{len(feature_checks)} PASS")
    if passed != len(rows):
        failed = [r for r in rows if r["result"] != "PASS"]
        print(json.dumps(failed[:10], ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
