"""Measure server markup vs enhanced gallery in a browser with and without scripts."""

from pathlib import Path
import json, sys
from playwright.sync_api import sync_playwright

stage = sys.argv[1]
if stage not in ["before", "after"]:
    raise ValueError(stage)
out = Path(".local")
rows = []
with sync_playwright() as pw:
    for engine in ("chromium", "firefox", "webkit"):
        b = getattr(pw, engine).launch()
        for width in [320, 768, 1440]:
            states = {}
            for state in ("initial", "ready", "nojs"):
                page = b.new_page(
                    viewport=dict(width=width, height=900),
                    java_script_enabled=state != "nojs",
                    reduced_motion="reduce",
                )
                if state == "initial":
                    page.route("**/*.js", lambda r: r.abort())
                page.goto("http://127.0.0.1:4328/architektur/")
                page.wait_for_timeout(300) if state == "nojs" else page.evaluate(
                    "document.fonts.ready.then(()=>true)"
                )
                if state == "ready":
                    page.wait_for_selector(".modes button")
                bar = page.locator(".modes").first
                gallery = page.locator(".gallery").first
                y = gallery.bounding_box()["y"]
                if bar.is_visible() != (state == "ready") or not gallery.is_visible():
                    raise RuntimeError("controls")
                states[state] = dict(
                    y=y, barHeight=bar.evaluate("e=>e.getBoundingClientRect().height")
                )
                if engine == "chromium" and width == 1440:
                    page.screenshot(path=out / f"gallery-{stage}-{state}.png")
                page.close()
            shift = states["ready"]["y"] - states["initial"]["y"]
            rows.append(dict(engine=engine, width=width, shift=shift, states=states))
            print(engine, width, shift, flush=True)
        b.close()
(out / f"gallery-{stage}.json").write_text(json.dumps(rows, indent=2))
if stage == "after" and any(abs(r["shift"]) > 1 for r in rows):
    raise ValueError("layout movement")
