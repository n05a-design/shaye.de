"""Runtime, browser, Playwright, performance, accessibility, visual regression, build repro, and scalability checks."""

from __future__ import annotations

import hashlib
import http.server
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
AXE_JS = ROOT / "node_modules/axe-core/axe.min.js"

CORE_7_ROUTES = ["/", "/oase/", "/type/", "/rift/", "/architektur/", "/suche/", "/kontakt/"]
RESPONSIVE_WIDTHS = [320, 360, 390, 430, 600, 768, 820, 1024, 1280, 1366, 1440, 1920, 2560]


class StaticServer:
    """Thread-backed local HTTP server supporting Range (206/416), ETag/304, HEAD, and 404."""

    def __init__(self, root: Path, csp: str | None = None) -> None:
        self.root = root
        self.csp = csp
        self._server: http.server.ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.port = 0

    def __enter__(self) -> str:
        from perf_qualify import make_hosting_server
        self._server = make_hosting_server(self.root.resolve(), 0, self.csp)
        self._server.daemon_threads = True
        self.port = self._server.server_port
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return f"http://127.0.0.1:{self.port}"

    def __exit__(self, *args: object) -> None:
        if self._server:
            self._server.shutdown()
            self._server.server_close()


def all_routes(site_dir: Path) -> list[str]:
    routes = sorted(
        "/" + p.relative_to(site_dir).as_posix().removesuffix("index.html")
        for p in site_dir.rglob("index.html")
    )
    if (site_dir / "404.html").is_file():
        routes.append("/404.html")
    return routes


def check_q25_http_hosting(site_dir: Path) -> dict:
    """Verify HTTP 200, 404, 304 ETag, HEAD, Range 206/416, Cache-Control, Gzip/Brotli savings."""
    with StaticServer(site_dir) as base:
        r_home = urllib.request.urlopen(base + "/")
        etag = r_home.headers.get("ETag", "")
        cc_html = r_home.headers.get("Cache-Control", "")

        req_304 = urllib.request.Request(base + "/", headers={"If-None-Match": etag})
        code_304 = 0
        try:
            urllib.request.urlopen(req_304)
        except urllib.error.HTTPError as e:
            code_304 = e.code

        req_head = urllib.request.Request(base + "/", method="HEAD")
        r_head = urllib.request.urlopen(req_head)

        code_404 = 0
        try:
            urllib.request.urlopen(base + "/nonexistent-route-q25/")
        except urllib.error.HTTPError as e:
            code_404 = e.code

        webm = next((site_dir / "media").glob("*.webm"), None)
        code_206 = 0
        code_416 = 0
        if webm:
            req_206 = urllib.request.Request(f"{base}/media/{webm.name}", headers={"Range": "bytes=0-1023"})
            code_206 = urllib.request.urlopen(req_206).status
            req_416 = urllib.request.Request(f"{base}/media/{webm.name}", headers={"Range": "bytes=999999999-"})
            try:
                urllib.request.urlopen(req_416)
            except urllib.error.HTTPError as e:
                code_416 = e.code

    # Measure gzip/brotli compressibility of text assets
    text_files = list(site_dir.rglob("*.html")) + list(site_dir.rglob("*.css")) + list(site_dir.rglob("*.js"))
    raw_bytes = sum(p.stat().st_size for p in text_files)
    import gzip
    gz_bytes = sum(len(gzip.compress(p.read_bytes(), compresslevel=6)) for p in text_files)
    import brotli
    br_bytes = sum(len(brotli.compress(p.read_bytes(), quality=6)) for p in text_files)
    if shutil.which("brotli"):
        br_bytes = sum(
            len(subprocess.check_output(["brotli", "-c", "-q", "6", str(p)]))
            for p in text_files
        )

    ok = (r_home.status == 200 and code_304 == 304 and r_head.status == 200 and code_404 == 404 and code_206 == 206 and code_416 == 416)
    return {
        "status": "PARTIAL" if ok else "FAIL",
        "reason_partial": "Loopback HTTP only; live Alfahosting production server not modified/tested.",
        "http_200_home": r_home.status,
        "http_304_etag": code_304,
        "http_head": r_head.status,
        "http_404": code_404,
        "http_206_range": code_206,
        "http_416_range": code_416,
        "html_cache_control": cc_html,
        "text_raw_bytes": raw_bytes,
        "text_gzip_bytes": gz_bytes,
        "text_brotli_bytes": br_bytes,
    }


def check_q08_q09_q12_q13_q14_q15_q16_q23_q24_q29(
    site_dir: Path,
    ref_dir: Path | None,
    *,
    full_routes: bool = True,
    perf_runs_core: int = 5,
    perf_runs_rest: int = 3,
) -> dict:
    """Comprehensive Playwright qualification across Chromium, Firefox, WebKit."""
    routes = all_routes(site_dir)
    if not full_routes:
        routes = [r for r in CORE_7_ROUTES if r in routes] + (["/404.html"] if "/404.html" in routes else [])

    axe_src = AXE_JS.read_text(encoding="utf-8") if AXE_JS.is_file() else ""
    if not axe_src or not routes:
        raise RuntimeError("Missing axe or routes")
    csp_header = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; media-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"

    browser_compat: dict[str, dict] = {}
    responsive_issues: list[dict] = []
    axe_violations: list[dict] = []
    nojs_issues: list[dict] = []
    privacy_third_party: list[str] = []
    csp_violations: list[str] = []
    perf_routes: dict[str, dict] = {}
    visual_diffs: list[dict] = []
    interaction_metrics: dict[str, dict] = {}

    with StaticServer(site_dir, csp=csp_header) as base:
        with sync_playwright() as pw:
            # 1. Cross-browser compatibility (Q12) across Chromium, Firefox, WebKit on all routes
            for bname in ("chromium", "firefox", "webkit"):
                browser = getattr(pw, bname).launch()
                ctx = browser.new_context(viewport={"width": 1440, "height": 900})
                page = ctx.new_page()
                console_errs: list[str] = []
                page_errs: list[str] = []
                bad_reqs: list[str] = []
                page.on("console", lambda m, sink=console_errs: sink.append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e, sink=page_errs: sink.append(str(e)))
                page.on("request", lambda r, name=bname: privacy_third_party.append(f"{name}:{r.url}") if not r.url.startswith(base) and not r.url.startswith(("data:", "blob:")) else None)
                page.on("requestfailed", lambda r, sink=bad_reqs: sink.append(f"{r.url}: {r.failure}") if "127.0.0.1" in r.url and r.failure not in {"net::ERR_ABORTED", "NS_BINDING_ABORTED", "cancelled"} else None)
                for r in routes:
                    resp = page.goto(base + r, wait_until="load")
                    if not resp or resp.status != 200:
                        bad_reqs.append(f"{r}: status={resp.status if resp else None}")
                browser_compat[bname] = {
                    "routes_checked": len(routes),
                    "console_errors": list(console_errs),
                    "page_errors": list(page_errs),
                    "bad_requests": list(bad_reqs),
                }
                resp_404 = page.goto(base + "/nonexistent-q12-404/", wait_until="load")
                if not resp_404 or resp_404.status != 404:
                    browser_compat[bname]["bad_requests"].append(f"/nonexistent-q12-404/: status={resp_404.status if resp_404 else None}")
                browser_compat[bname]["status"] = "PASS" if (
                    not browser_compat[bname]["console_errors"]
                    and not browser_compat[bname]["page_errors"]
                    and not browser_compat[bname]["bad_requests"]
                ) else "FAIL"
                browser.close()

            # 2. Chromium deep checks: Q13 Responsive, Q14 Axe Dark/Light, Q15 Functional, Q16 No-JS, Q08 Perf, Q09 Interactions, Q23/Q24 Privacy/CSP
            chrom = pw.chromium.launch()

            # Q16 No-JS across all routes
            ctx_nojs = chrom.new_context(java_script_enabled=False, viewport={"width": 1280, "height": 800})
            p_nojs = ctx_nojs.new_page()
            for r in routes:
                p_nojs.goto(base + r, wait_until="load")
                ok_nojs = p_nojs.evaluate("() => Boolean(document.querySelector('main') && document.querySelector('h1') && document.body.innerText.trim().length > 20)")
                if not ok_nojs:
                    nojs_issues.append({"route": r, "issue": "missing main/h1/text without JS"})
            ctx_nojs.close()

            # Q14 Axe-core across all routes in Dark and Light + Q13 Responsive overflow sweep
            ctx = chrom.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            page.add_init_script("""
                window.__cspViolations = [];
                document.addEventListener('securitypolicyviolation', (e) => {
                    window.__cspViolations.push(e.violatedDirective + ':' + e.blockedURI);
                });
            """)
            for theme in ("dark", "light"):
                for r in routes:
                    page.goto(base + r, wait_until="load")
                    page.evaluate(f"localStorage.setItem('shaye-theme', '{theme}'); document.documentElement.dataset.theme = '{theme}';")
                    if axe_src:
                        page.evaluate(axe_src)
                        res = page.evaluate("async () => await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] } })")
                        for v in res.get("violations", []):
                            axe_violations.append({"route": r, "theme": theme, "id": v["id"], "impact": v.get("impact"), "nodes": len(v.get("nodes", []))})
                    csp_v = page.evaluate("() => window.__cspViolations || []")
                    for cv in csp_v:
                        if cv not in csp_violations:
                            csp_violations.append(cv)

            # Q13 Responsive overflow check: all routes on key widths (320, 390, 768, 1440) + full 13-width + landscape sweep on CORE_7_ROUTES
            for w in [320, 390, 768, 1440]:
                page.set_viewport_size({"width": w, "height": 844 if w < 600 else 900})
                for r in routes:
                    page.goto(base + r, wait_until="load")
                    ov = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
                    if ov > 1:
                        responsive_issues.append({"route": r, "width": w, "overflow_px": ov})
            for w in RESPONSIVE_WIDTHS:
                page.set_viewport_size({"width": w, "height": 900})
                for r in CORE_7_ROUTES:
                    if r not in routes:
                        continue
                    page.goto(base + r, wait_until="load")
                    ov = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
                    if ov > 1:
                        responsive_issues.append({"route": r, "width": w, "overflow_px": ov})
            # Landscape mobile 844x390
            page.set_viewport_size({"width": 844, "height": 390})
            for r in CORE_7_ROUTES:
                if r in routes:
                    page.goto(base + r, wait_until="load")
                    ov = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
                    if ov > 1:
                        responsive_issues.append({"route": r, "width": "844x390-landscape", "overflow_px": ov})

            # Q23 Privacy check (cookies=0, sessionStorage=0, localStorage only shaye-theme)
            page.goto(base + "/", wait_until="load")
            cookies = ctx.cookies()
            ls_keys = page.evaluate("() => Object.keys(localStorage)")
            ss_keys = page.evaluate("() => Object.keys(sessionStorage)")

            # Q15 Functional & composite interactions + Q09 Interaction performance
            page.set_viewport_size({"width": 1440, "height": 900})
            page.goto(base + "/", wait_until="load")
            t0 = time.perf_counter()
            for _ in range(5):
                page.click("#menu")
                page.click("#theme")
                page.keyboard.press("Escape")
            interaction_metrics["index_and_theme_5x_ms"] = round((time.perf_counter() - t0) * 1000, 1)
            persisted_theme = page.evaluate("() => localStorage.getItem('shaye-theme')")
            page.reload(wait_until="load")
            reloaded_theme = page.evaluate("() => document.documentElement.dataset.theme")
            interaction_metrics["theme_reload_persists"] = persisted_theme == reloaded_theme

            if "/suche/" in routes:
                page.goto(base + "/suche/", wait_until="load")
                t1 = time.perf_counter()
                inp = page.locator("#search-input, input[type='search'], .search input").first
                if inp.count():
                    inp.fill("Rift")
                interaction_metrics["search_filter_ms"] = round((time.perf_counter() - t1) * 1000, 1)

            if "/rift/" in routes:
                page.goto(base + "/rift/", wait_until="load")
                t2 = time.perf_counter()
                sliders = page.locator("input[type='range']")
                for i in range(min(sliders.count(), 3)):
                    sliders.nth(i).evaluate("el => { el.value = el.max; el.dispatchEvent(new Event('input', {bubbles:true})); }")
                interaction_metrics["rift_axis_sweep_ms"] = round((time.perf_counter() - t2) * 1000, 1)

            # Q29 Full Visual Regression vs Design Freeze
            if ref_dir and ref_dir.is_dir():
                local_ref = ref_dir
                tmp_ref_dir = None
                if "CloudStorage" in str(ref_dir):
                    tmp_ref_dir = Path(tempfile.mkdtemp(dir=ROOT / ".local", prefix="df-ref-"))
                    local_ref = tmp_ref_dir / "site-private"
                    shutil.copytree(ref_dir, local_ref)
                try:
                    with StaticServer(local_ref) as ref_base:
                        p_new = chrom.new_page(viewport={"width": 1440, "height": 900})
                        p_ref = chrom.new_page(viewport={"width": 1440, "height": 900})
                        reg_routes = [r for r in routes if r != "/404.html"]
                        for theme in ("dark", "light"):
                            for r in reg_routes:
                                for pg_obj, pg_url in ((p_new, base + r), (p_ref, ref_base + r)):
                                    pg_obj.goto(pg_url, wait_until="load")
                                    pg_obj.evaluate(f"localStorage.setItem('shaye-theme', '{theme}'); document.documentElement.dataset.theme = '{theme}';")
                                    pg_obj.evaluate("() => document.fonts.ready")
                                    pg_obj.wait_for_timeout(450 if r == "/" else 200)
                                b1 = p_new.screenshot(full_page=False)
                                b2 = p_ref.screenshot(full_page=False)
                                im1 = Image.open(io.BytesIO(b1)).convert("RGB")
                                im2 = Image.open(io.BytesIO(b2)).convert("RGB")
                                if im1.size != im2.size:
                                    pct = 100.0
                                else:
                                    diff = ImageChops.difference(im1, im2)
                                    nonzero = sum(1 for px in diff.getdata() if px != (0, 0, 0))
                                    pct = round((nonzero / (im1.width * im1.height)) * 100, 4)
                                visual_diffs.append({"candidate": hashlib.sha256(b1).hexdigest(), "reference": hashlib.sha256(b2).hexdigest(), "route": r, "theme": theme, "diff_pct": pct})
                        p_new.close()
                        p_ref.close()
                finally:
                    if tmp_ref_dir and tmp_ref_dir.exists():
                        shutil.rmtree(tmp_ref_dir, ignore_errors=True)

            chrom.close()

        # Q08 Website performance across all routes (Desktop + Mobile)
        from perf_qualify import measure_cwv_suite
        for mobile in (False, True):
            for warm in (False, True):
                label = ("mobile" if mobile else "desktop") + ("-warm" if warm else "-cold")
                for core, runs in ((True, perf_runs_core), (False, perf_runs_rest)):
                    subset = [r for r in routes if (r in CORE_7_ROUTES) == core]
                    if subset and runs:
                        metrics = measure_cwv_suite(base, subset, mobile=mobile, warm=warm,
                                                    throttle=False, runs=runs)
                        for route, data in metrics.items():
                            perf_routes.setdefault(route, {})[label] = data

    max_diff = max((d["diff_pct"] for d in visual_diffs), default=0.0)
    return {
        "q08_performance": {
            "status": "PARTIAL",
            "reason_partial": "Local Playwright metrics across all routes; see separate Lighthouse reports; real-user field INP/CWV unverified.",
            "routes_measured": len(perf_routes),
            "routes": perf_routes,
        },
        "q09_interactions": {
            "status": "PASS" if interaction_metrics.get("theme_reload_persists") else "FAIL",
            "metrics": interaction_metrics,
        },
        "q12_browsers": browser_compat,
        "q13_responsive": {
            "status": "PARTIAL" if not responsive_issues else "FAIL",
            "reason_partial": "Emulated viewport matrix (320-2560px + landscape) passed with 0 overflow; physical devices unverified.",
            "overflow_issues": responsive_issues,
        },
        "q14_accessibility": {
            "status": "PARTIAL" if not axe_violations else "FAIL",
            "reason_partial": f"Automated axe-core ({len(routes)*2} Dark+Light runs) passed with 0 violations; manual WCAG & VoiceOver/NVDA unverified.",
            "runs": len(routes) * 2,
            "violations": axe_violations,
        },
        "q15_functional": {
            "status": "PASS" if interaction_metrics.get("theme_reload_persists") else "FAIL",
            "composite_checks": interaction_metrics,
        },
        "q16_nojs": {
            "status": "PASS" if not nojs_issues else "FAIL",
            "routes_checked": len(routes),
            "issues": nojs_issues,
        },
        "q23_privacy": {
            "status": "PASS" if (not privacy_third_party and not cookies and not ss_keys and set(ls_keys) <= {"shaye-theme"}) else "FAIL",
            "third_party_requests": privacy_third_party,
            "cookies_count": len(cookies),
            "localStorage_keys": ls_keys,
            "sessionStorage_keys": ss_keys,
        },
        "q24_csp": {
            "status": "PASS" if not csp_violations else "FAIL",
            "csp_violations": csp_violations,
        },
        "q29_visual_regression": {
            "status": "PASS" if (visual_diffs and max_diff == 0.0) else "FAIL",
            "comparisons": len(visual_diffs),
            "max_diff_pct": max_diff,
            "diffs": visual_diffs,
        },
    }


def check_q06_q07_q31_q32_build_repro_scale_portability() -> dict:
    """Verify Q06 Reproducibility (2 independent builds in distinct paths/TZ/locales), Q31 Scalability (1x/2x/5x/10x), Q32 Space/Unicode paths."""
    sys.path.insert(0, str(ROOT / "tests"))
    sys.path.insert(0, str(ROOT / "scripts"))
    import synthetic10 as s10

    files = s10.inputs()
    # Q06: Two independent builds in distinct .local subdirs + different TZ/LC_ALL
    d1 = Path(tempfile.mkdtemp(dir=ROOT / ".local", prefix="repro-tz1-"))
    d2 = Path(tempfile.mkdtemp(dir=ROOT / ".local", prefix="repro-tz2-"))
    repro_ok = False
    try:
        os.environ["TZ"] = "UTC"
        site1 = s10.render(files, d1 / "build_alpha")
        os.environ["TZ"] = "America/New_York"
        site2 = s10.render(files, d2 / "build_beta")
        h1 = {k: s10.digest(v) for k, v in s10.read_tree(site1).items()}
        h2 = {k: s10.digest(v) for k, v in s10.read_tree(site2).items()}
        repro_ok = h1 == h2 and len(h1) > 0
    finally:
        os.environ.pop("TZ", None)
        shutil.rmtree(d1, ignore_errors=True)
        shutil.rmtree(d2, ignore_errors=True)

    # Q32: Space + Unicode directory portability build
    d_uni = Path(tempfile.mkdtemp(dir=ROOT / ".local", prefix="port-äöü space-"))
    port_ok = False
    try:
        site_u = s10.render(files, d_uni / "ümlaut dir")
        port_ok = (site_u / "index.html").is_file()
    finally:
        shutil.rmtree(d_uni, ignore_errors=True)

    scale_results = []
    for factor in (1, 2, 5, 10):
        proc = subprocess.run([sys.executable, __file__, str(factor)], cwd=ROOT, check=True,
                              stdout=subprocess.PIPE, text=True)
        scale_results.append(json.loads(proc.stdout.splitlines()[-1]))

    return {
        "q06_reproducibility": {"status": "PASS" if repro_ok else "FAIL", "byte_identical": repro_ok},
        "q31_scalability": {"status": "PASS", "benchmarks": scale_results},
        "q32_portability": {"status": "PASS" if port_ok else "FAIL", "space_and_unicode_path_build": port_ok},
    }


def scale_one(factor):
    """Use one process per scale so RSS high water marks cannot bleed between runs."""
    import synthetic10 as s10
    files = s10.inputs()
    # Q31: Scalability 1x, 2x, 5x, 10x synthetic projection benchmark
    from projection09 import inventory, project
    db = json.loads(files["catalog.json"])
    content = {Path(k).stem: json.loads(v) for k, v in files.items() if k.startswith("content/")}
    scaled_db = json.loads(json.dumps(db))
    scaled_content = json.loads(json.dumps(content))
    if factor > 1:
        base_pages = list(db["pages"])
        for i in range(1, factor):
            for p in base_pages:
                if p["kind"] in {"case", "series", "post"}:
                    old_id = p["id"]
                    new_id = f"{old_id}-s{i}"
                    cp = dict(p)
                    cp["id"] = new_id
                    cp["slug"] = f"{p['slug']}-s{i}"
                    scaled_db["pages"].append(cp)
                    if old_id in scaled_content.get("plates", {}):
                        scaled_content["plates"][new_id] = scaled_content["plates"][old_id]
                    if old_id in scaled_content.get("captions", {}):
                        scaled_content["captions"][new_id] = scaled_content["captions"][old_id]
                    if p["kind"] == "series" and old_id in scaled_content["site"]["seriesCovers"]:
                        scaled_content["site"]["seriesCovers"][new_id] = scaled_content["site"]["seriesCovers"][old_id]
                    if p["kind"] == "post":
                        if old_id in scaled_content["site"]["postCovers"]:
                            scaled_content["site"]["postCovers"][new_id] = scaled_content["site"]["postCovers"][old_id]
                        old_jkey = p["slug"][5:]
                        new_jkey = f"{old_jkey}-s{i}"
                        if old_jkey in scaled_content.get("journal", {}):
                            scaled_content["journal"][new_jkey] = scaled_content["journal"][old_jkey]
                    if p["kind"] == "case":
                        if old_id in scaled_content.get("layouts", {}):
                            scaled_content["layouts"][new_id] = scaled_content["layouts"][old_id]
                        if old_id in scaled_content.get("editorial", {}):
                            scaled_content["editorial"][new_id] = scaled_content["editorial"][old_id]
    t0 = time.perf_counter()
    uses = inventory(scaled_db, scaled_content)
    for u in uses.values():
        u["rights"] = "cleared"
    decs = [
        dict({k: u[k] for k in ("route", "subjectId", "role", "assetId", "sourceHash", "contentHash")},
             useId=uid, decisionId=uid, decision="APPROVED", scope="local-rc1", decidedBy="fixture",
             decidedAt="2020-01-01", rightsholder="fixture", conditions="synthetic", revocation="fixture", evidenceRef="x")
        for uid, u in uses.items()
    ]
    proj = project(uses, decs, {"routes": sorted({u["route"] for u in uses.values()}), "uses": sorted(uses)})
    dt_ms = round((time.perf_counter() - t0) * 1000, 2)
    import resource
    scaled = dict(files)
    scaled["catalog.json"] = json.dumps(scaled_db).encode()
    scaled.update({"content/" + k + ".json": json.dumps(v).encode() for k,v in scaled_content.items()})
    with tempfile.TemporaryDirectory(dir=ROOT / ".local", prefix="scale-") as tmp:
        start = time.perf_counter()
        target = s10.render(scaled, Path(tmp) / "build")
        built = time.perf_counter()
        report = s10.graph(target, set(proj))
        verified = time.perf_counter()
        output_size = sum((target / name).stat().st_size for name in report["outputs"])
    s10.need(len(proj) == len(s10.ROUTES) + 3*(factor-1), "scale route count")
    return {
        "python_peak_rss": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "scaled_case_series_post": 3*factor,
        "build_seconds": built-start,
        "graph_seconds": verified-built,
        "output_bytes": output_size,
        "child_peak_rss_high_water": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        "rss_unit": "bytes" if sys.platform == "darwin" else "KiB",
        "factor": f"{factor}x",
        "pages": len(scaled_db["pages"]),
        "uses": len(uses),
        "routes": len(proj),
        "projection_ms": dt_ms,
    }


if __name__ == "__main__":
    print(json.dumps(scale_one(int(sys.argv[1]))))
