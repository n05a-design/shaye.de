"""Verify actual header geometry on every E route, plus reduced motion and keyboard states."""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

if not __debug__:
    raise RuntimeError("Run without -O")
root, base = sys.argv[1:]
manifest = json.loads((Path(root) / "private-manifest.json").read_bytes())
routes = manifest["snapshot"]["routes"]
assert len(routes) == 44
report = {}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in (320, 768, 1440):
        page = browser.new_page(
            viewport={"width": width, "height": 900}, reduced_motion="reduce"
        )
        page.set_default_timeout(5000)
        for route in routes:
            page.mouse.move(1, 1)
            assert page.goto(base + route).ok
            page.evaluate("document.fonts.ready")
            logo = page.locator("header .brand")
            measure = """e=>{
              const s=getComputedStyle(e), r=document.createRange();r.selectNodeContents(e);
              const rect=r.getBoundingClientRect();
              const others=[...document.querySelectorAll('header :is(.channel,.direct,#menu,#theme)')]
                  .filter(x=>x.offsetWidth).map(x=>x.getBoundingClientRect());
              return {f:s.fontVariationSettings,family:s.fontFamily,tracking:parseFloat(s.letterSpacing)/parseFloat(s.fontSize),
               left:rect.left,right:rect.right,layout:others.map(b=>[b.x,b.y]),animations:e.getAnimations().length,
               fits:rect.left>=0 && rect.right<=innerWidth && others.every(b=>b.left>=rect.right && b.right<=innerWidth)}
            }"""
            rest = logo.evaluate(measure)
            assert (
                "0a37f7b438c7484c5d35" in rest["family"]
                and abs(rest["tracking"] - 0.01) < 0.00001
            )
            assert (
                '"wdth" 50' in rest["f"] and '"wght" 450' in rest["f"] and rest["fits"]
            )
            logo.hover()
            active = logo.evaluate(measure)
            assert (
                active["fits"]
                and abs(active["right"] - rest["right"]) < 1
                and active["left"] > rest["left"]
                and rest["layout"] == active["layout"]
            ), (route, width, active)
            assert '"wdth" 0' in active["f"] and not active["animations"]
            report[f"{width}-{route}"] = [rest, active]
        page.close()
    for path, hit, target, key in [
        ("/", ".switch button", ".word", '"wdth" 0'),
        ("/", ".manifest-futur", ".manifest-futur", '"futr" 100'),
        ("/oase/", ".signature", ".signature-name .flw-cap", '"wdth" 90'),
        ("/oase/", ".signoff", ".signoff-word", '"mono" 100'),
        ("/kontakt/", ".contact-pill", ".contact-pill", '"mono" 100'),
    ]:
        page = browser.new_page(
            reduced_motion="reduce", viewport={"width": 320, "height": 700}
        )
        page.goto(base + path)
        page.keyboard.press("Tab")
        page.locator(hit).first.focus()
        assert page.locator(target).evaluate(
            """(e,key)=>getComputedStyle(e).fontVariationSettings.includes(key) && e.getAnimations().length===0""",
            key,
        ), target
        page.close()
    browser.close()
print(json.dumps(report))
