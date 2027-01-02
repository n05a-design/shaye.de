"""Keyboard edge checks on synthetic studio data and the local portfolio."""

import json
import os
import sys
import tempfile
import argparse
from pathlib import Path
from studio_browser import server, sync_playwright

SITE = os.environ.get("SHAYE_PREVIEW_URL", "http://127.0.0.1:4328").rstrip("/")
TARGETS = ["Website", "Sidebar", "Modulindex", "Module", "Journal", "Dialog"]
MODES = ["compact", "text200", "zoom200"]
THEMES = ["light", "dark"]
rows = []


def measure(page, target, locator, mode, theme, reverse=False):
    # Tab into the boundary control. Do not repair its scroll position from the test.
    last = locator.last
    previous = locator.nth(-2)
    if reverse:
        last, previous = locator.first, locator.nth(1)
    previous.focus()
    page.keyboard.press("Shift+Tab" if reverse else "Tab")
    page.evaluate("document.fonts.ready")
    page.evaluate(
        "new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))"
    )
    result = last.evaluate("""e=>{
        const s=getComputedStyle(e), r=e.getBoundingClientRect();
        const ring=parseFloat(s.outlineWidth)+parseFloat(s.outlineOffset);
        let x=0,y=0,w=innerWidth,h=innerHeight;
        for(let a=e.parentElement;a&&a!==document.documentElement;a=a.parentElement){
          const q=a.getBoundingClientRect(), c=getComputedStyle(a);
          if(c.overflowY!=='visible'){y=Math.max(y,q.top+a.clientTop);h=Math.min(h,q.top+a.clientTop+a.clientHeight)}
          if(c.overflowX!=='visible'){x=Math.max(x,q.left+a.clientLeft);w=Math.min(w,q.left+a.clientLeft+a.clientWidth)}
        }
        let clear=true;
        for(const node of document.querySelectorAll('header,footer,#bar,nav')){
          if(node.contains(e)||!['sticky','fixed'].includes(getComputedStyle(node).position))continue;
          const b=node.getBoundingClientRect();
          if(b.bottom>r.top-ring&&b.top<r.bottom+ring&&b.right>r.left-ring&&b.left<r.right+ring)clear=false;
        }
        for(const a of [r.left+10,r.right-10])for(const b of [r.top+10,r.bottom-10])
          clear=clear&&e.contains(document.elementFromPoint(a,b));
        return {focus:e===document.activeElement&&e.matches(':focus-visible'),ring,clear,
          gaps:[r.left-x,w-r.right,r.top-y,h-r.bottom].map(v=>Math.floor(v-ring)),
          viewport:[innerWidth,innerHeight], dpr:devicePixelRatio,root:getComputedStyle(document.documentElement).fontSize,
          theme:getComputedStyle(document.documentElement.classList.contains("studio-root")?document.documentElement:document.body).backgroundColor}
    }""")
    ok = (
        result["focus"]
        and result["clear"]
        and result["ring"] > 0
        and min(result["gaps"]) >= 0
    )
    ok = ok and result["theme"] == (
        "rgb(224, 224, 224)" if theme == "light" else "rgb(18, 18, 18)"
    )
    rows.append(
        dict(mode=mode, theme=theme, target=target, ok=ok, **{"geometry": result})
    )
    if not ok:
        print(rows[-1], flush=True)


def wait_geometry(page, expression):
    # Direct evaluation avoids Playwright's eval-based polling under the preview CSP.
    for _ in range(100):
        if page.evaluate(expression):
            return
        page.wait_for_timeout(50)
    raise RuntimeError("Geometry not reached: " + expression)


def visit(page, url, worker, mode, theme):
    page.goto(url)
    page.emulate_media(color_scheme=theme, reduced_motion="reduce")
    if mode == "zoom200":
        zoom = worker.evaluate("""async()=>{const [tab]=await chrome.tabs.query({active:true});
          await chrome.tabs.setZoom(tab.id,2);return chrome.tabs.getZoom(tab.id)}""")
        wait_geometry(page,"devicePixelRatio===2 && innerWidth===640")
        if zoom != 2:
            raise RuntimeError("Zoom not confirmed")
    if mode == "text200":
        page.evaluate("document.documentElement.style.fontSize='200%'")
        wait_geometry(page,
            "getComputedStyle(document.documentElement).fontSize==='32px'"
        )
    page.evaluate("document.fonts.ready")


def navigation(p, label):
    if not p.locator("#nav").is_visible():
        p.locator("#menu").click()
    p.locator("#nav").get_by_text(label, exact=True).click()


def run(p, url, worker, mode, theme):
    visit(p, SITE, worker, mode, theme)
    if not p.locator("#primary").is_visible():
        p.locator("#menu").click()
    measure(p, "Website", p.locator("#primary a"), mode, theme)
    visit(p, url, worker, mode, theme)
    p.locator(".feature").wait_for()
    if mode == "compact":
        p.locator("#bar.pinned").wait_for()
    if not p.locator("#nav").is_visible():
        p.locator("#menu").click()
    p.locator("#nav button").last.evaluate(
        "e=>e.textContent='Komponenten und redaktionelle Gestaltungsmöglichkeiten'"
    )
    measure(p, "Sidebar", p.locator("#nav button"), mode, theme)
    p.locator(".wide .line").first.click()
    p.locator("summary").click()
    measure(p, "Modulindex", p.locator("fieldset details button"), mode, theme)
    measure(
        p,
        "Module",
        p.locator("fieldset .panel :is(button,select):enabled"),
        mode,
        theme,
    )
    navigation(p, "Journal")
    p.locator(".line").first.click()
    p.locator("textarea").first.fill(
        "Eine ausführliche deutsche Kapitelbezeichnung für die redaktionelle Prüfung"
    )
    measure(p, "Journal", p.locator("#view>button, fieldset textarea"), mode, theme)
    p.locator("#discard").click()
    measure(p, "Dialog", p.locator("dialog button"), mode, theme)
    p.keyboard.press("Escape")


def zoom_context(t, pw):
    d = Path(t) / "zoom"
    d.mkdir()
    (d / "manifest.json").write_text(
        json.dumps(
            dict(
                manifest_version=3,
                name="Focus QA",
                version="1.0",
                background=dict(service_worker="worker.js"),
            )
        )
    )
    (d / "worker.js").write_text("chrome.runtime.onInstalled.addListener(()=>{})")
    ctx = pw.chromium.launch_persistent_context(
        str(d.parent / "profile"),
        channel="chromium",
        headless=True,
        no_viewport=True,
        args=[
            f"--disable-extensions-except={d}",
            f"--load-extension={d}",
            "--window-size=1296,720" if sys.platform == "win32" else "--window-size=1280,720",
            "--force-device-scale-factor=1",
        ],
    )
    worker = (
        ctx.service_workers[0]
        if ctx.service_workers
        else ctx.wait_for_event("serviceworker", timeout=5000)
    )
    return ctx, worker


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--private-copy",
        action="store_true",
        help="Use local catalog in isolated test server",
    )
    private = parser.parse_args().private_copy
    out = Path(".local/focus-r06-private.json" if private else ".local/focus-r06.json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(status="NOT_RUN", expected=36)))
    expected = {(m, t, k) for m in MODES for t in THEMES for k in TARGETS}
    with (
        tempfile.TemporaryDirectory() as t,
        server(*([] if private else ["--fixture"])) as url,
        sync_playwright() as pw,
    ):
        ctx, worker = zoom_context(t, pw)
        p = ctx.pages[0]
        p.set_default_timeout(5000)
        for mode in MODES:
            if mode != "zoom200":
                p.set_viewport_size(
                    dict(width=1280 if mode == "compact" else 768, height=360)
                )
            else:
                p = ctx.new_page()
                p.set_default_timeout(5000)
            for theme in THEMES:
                run(p, url, worker, mode, theme)
        version = ctx.browser.version
        ctx.close()
    out.write_text(
        json.dumps(
            dict(
                scope="private-copy" if private else "fixture",
                expected=len(expected),
                executed=len(rows),
                chromium=version,
                rows=rows,
            ),
            indent=2,
        )
    )
    if (
        len(expected) != 36
        or len(rows) != len(expected)
        or {(r["mode"], r["theme"], r["target"]) for r in rows} != expected
        or not all(r["ok"] for r in rows)
    ):
        raise SystemExit("Focus gate incomplete or failed")
    print("PASS", len(rows), "keyboard checks")


if __name__ == "__main__":
    main()
