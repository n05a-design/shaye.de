"""Measure the yellow ink on decoded hero photos with and without the stroke."""

import json
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

base, folder = sys.argv[1:]
out = Path(folder).resolve()
assert __debug__ and not out.is_relative_to(Path.cwd())
out.mkdir(exist_ok=True)


def ink(page, area, name):
    data = page.screenshot(clip=area)
    (out / f"{name}.png").write_bytes(data)
    image = Image.open(BytesIO(data)).convert("RGB")
    delta = ImageChops.difference(image, Image.new("RGB", image.size, (254, 219, 67)))
    mask = delta.convert("L").point(lambda x: 255 if x < 12 else 0)
    return mask.histogram()[255]


results = {}
with sync_playwright() as pw:
    for engine in ("chromium", "firefox", "webkit"):
        browser = getattr(pw, engine).launch()
        for width in (320, 768, 1366):
            page = browser.new_page(
                viewport={"width": width, "height": 820}, reduced_motion="reduce"
            )
            page.goto(base + "/")
            page.evaluate("document.fonts.ready")
            word = page.locator(".word")
            for idx in range(4 if width == 1366 else 1):
                page.wait_for_function(
                    """() => {
                    let i=document.querySelector('.hero .slide:not([hidden]) img');
                    return i.complete && i.naturalWidth>0
                }""",
                    timeout=6000,
                )
                page.locator(".slide:visible img").evaluate("e=>e.decode()")
                page.mouse.move(1, 1)
                page.evaluate("document.activeElement.blur()")
                name = f"{engine}-{width}-{idx}"
                b = word.bounding_box()
                area = {
                    "x": 0,
                    "y": b["y"] - 10,
                    "width": width,
                    "height": b["height"] + 20,
                }
                settings = word.evaluate(
                    """e=>{let s=getComputedStyle(e);return [s.fontVariationSettings,parseFloat(s.webkitTextStrokeWidth)/parseFloat(s.fontSize),s.color,s.webkitTextStrokeColor]}"""
                )
                print(name, settings, flush=True)
                assert '"wght" 450' in settings[0] and '"wdth" 50' in settings[0]
                assert (
                    abs(settings[1] - (0.02 if idx < 3 else 0)) < 0.0001
                    and settings[2] == settings[3]
                )
                new = ink(page, area, name)
                if idx < 3:
                    old = page.add_style_tag(
                        content=".hero .word{-webkit-text-stroke-width:0!important}"
                    )
                    plain = ink(page, area, name + "-plain")
                    old.evaluate("e=>e.remove()")
                    assert new > plain, (name, new, plain)
                    results[name] = [plain, new]
                    for button in page.locator(".switch button").all():
                        button.hover()
                        assert word.bounding_box()["width"] < b["width"] * 0.9
                        page.mouse.move(1, 1)
                        assert word.bounding_box()["width"] == b["width"]
                    page.locator('[data-slide="1"]').click()
            page.close()
        browser.close()
(out / "coverage.json").write_text(json.dumps(results, indent=2))
