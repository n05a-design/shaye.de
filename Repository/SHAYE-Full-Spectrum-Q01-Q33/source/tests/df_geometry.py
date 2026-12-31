"""Measure painted S/E boundaries against real hero content at 3x resolution."""

import json
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

base, folder, *options = sys.argv[1:]
assert options in ([], ["--open-index"])
out = Path(folder).resolve()
assert __debug__ and not out.is_relative_to(Path.cwd())
out.mkdir(exist_ok=True)
widths = {320, 390, 768, 1024, 1366, 1920}
for edge in (720, 768, 960, 1056):
    widths.update((edge - 1, edge, edge + 1))


def painted(page, logo):
    box = logo.bounding_box()
    shot = page.screenshot(
        clip={
            "x": 0,
            "y": box["y"],
            "width": box["x"] + box["width"] + 5,
            "height": box["height"],
        }
    )
    # The only light pixels in this dark header crop belong to the wordmark.
    bounds = (
        Image.open(BytesIO(shot))
        .convert("L")
        .point(lambda x: 255 if x > 125 else 0)
        .getbbox()
    )
    nav = page.locator("header :is(.channel,.direct,#menu,#theme)").evaluate_all(
        "els=>els.filter(e=>e.offsetWidth).map(e=>{let b=e.getBoundingClientRect();return [b.x,b.y]})"
    )
    return [bounds[0] / 3, bounds[2] / 3, nav]


def aligned(left, edge):
    return abs(left - edge) <= 0.75


with sync_playwright() as pw:
    for engine in ("chromium", "firefox", "webkit"):
        browser = getattr(pw, engine).launch()
        page = browser.new_page(
            color_scheme="dark", reduced_motion="reduce", device_scale_factor=3
        )
        page.goto(base + "/")
        page.evaluate("document.fonts.ready")
        if options:
            page.locator("#menu").click()
            page.mouse.move(1, 1)
        logo = page.get_by_role("link", name="SHAYE", exact=True).first
        results = {}
        for width in sorted(widths):
            page.set_viewport_size({"width": width, "height": 800})
            if options:
                assert page.locator("#primary").is_visible()
            edge = page.locator(".hero .credit").bounding_box()["x"]
            assert (
                abs(edge - page.locator(".hero .slide:visible a").bounding_box()["x"])
                < 0.1
            )
            rest = painted(page, logo)
            logo.hover()
            active = painted(page, logo)
            page.mouse.move(1, 1)
            back = painted(page, logo)
            print(engine, width, edge, rest[:2], active[:2], back[:2], flush=True)
            assert aligned(rest[0], edge) and aligned(back[0], edge)
            assert active[0] > rest[0] + 20
            assert max(abs(rest[1] - x[1]) for x in (active, back)) <= 0.75
            assert rest[2] == active[2] == back[2]
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            negative = page.add_style_tag(content="body header .brand{flex-basis:4em}")
            shifted = painted(page, logo)[0]
            assert not aligned(shifted, edge)
            negative.evaluate("e=>e.remove()")
            results[width] = {
                "edge": edge,
                "normal": rest,
                "hover": active,
                "back": back,
                "rejected": shifted,
            }
        (out / (engine + ".json")).write_text(json.dumps(results, indent=2))
        browser.close()
