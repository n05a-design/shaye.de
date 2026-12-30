"""Public-facing interactions on a private HTTP build. Edge and return focus."""

from focus_r06 import SITE, measure, rows, visit, zoom_context, THEMES
from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile, json

out = Path(".local/focus07.json")
out.write_text('{"status":"NOT_RUN"}')
with tempfile.TemporaryDirectory() as t, sync_playwright() as pw:
    ctx, w = zoom_context(t, pw)
    for mode in ["narrow", "text200", "zoom200"]:
        p = ctx.new_page()
        p.set_default_timeout(6000)
        if mode != "zoom200":
            p.set_viewport_size(
                dict(width=320 if mode == "narrow" else 768, height=430)
            )
        for theme in THEMES:
            for route, target, selector in [
                ("/#home-a", "Studien", ".edition a"),
                ("/suche/", "Suche", ".finder .row :is(input,select,button)"),
                ("/rift/", "Tester", ".tester :is(input,select,button)"),
                ("/architektur/", "Galerie", ".modes button"),
            ]:
                visit(p, SITE + route, w, mode, theme)
                p.locator(selector).last.wait_for()
                measure(p, target, p.locator(selector), mode, theme)
                if p.evaluate("document.documentElement.scrollWidth>innerWidth"):
                    rows[-1].update(ok=False, overflow=True)
            a = p.locator(".gallery figure a").first
            a.focus()
            p.keyboard.press("Enter")
            p.locator("dialog[open]").wait_for()
            measure(p, "Lightbox", p.locator("dialog button"), mode, theme)
            p.keyboard.press("Escape")
            p.locator("dialog").wait_for(state="hidden")
            if not a.evaluate("e=>document.activeElement===e"):
                rows[-1].update(ok=False, restore=False)
    ctx.close()
out.write_text(json.dumps(rows, indent=2))
if len(rows) != 30 or not all(r["ok"] for r in rows):
    raise RuntimeError("focus07 failed")
print("PASS 30 edge checks including gallery return")
