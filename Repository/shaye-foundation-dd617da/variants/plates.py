"""PA01: inspect the painted, scrolled plates, not just network success."""
from io import BytesIO
import json
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from pathlib import Path
from capture import cases, sites, OUT
from check import require


def inspect_plate(el):
    el.evaluate("""async e => {
        e.scrollIntoView({block:'center'});
        await e.decode();
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""")
    hit, color = el.evaluate("""e => {
        const r=e.getBoundingClientRect();
        return [document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)===e,
                getComputedStyle(e).backgroundColor];
    }""")
    im = Image.open(BytesIO(el.screenshot(timeout=7000))).convert("RGB")
    im = im.crop((3, 3, im.width - 3, im.height - 3))  # exclude subpixel edges
    im.thumbnail((200, 160))
    # Diagnostic for the curated set only. No general art or WCAG threshold.
    return hit, color, round(sum(ImageStat.Stat(im).stddev), 2)


def qualified(result):
    hit, color, spread = result
    return hit and color == "rgb(18, 18, 18)" and spread > 8


def run():
    expected = {}
    for route in cases[:-1]:
        doc = BeautifulSoup((Path("dist") / route[1:] / "index.html").read_bytes(), "html.parser")
        images = {i["src"] for i in doc.select('img[data-canvas="dark"]')}
        if images:
            expected[route] = images
    require(len(set.union(*expected.values())) >= 52, "curated inventory missing")
    rows = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for study, port in sites.items():
            for width, height in [(390, 844), (1440, 900)]:
                for theme in ("light", "dark"):
                    p = browser.new_page(viewport=dict(width=width, height=height),
                                         color_scheme=theme, reduced_motion="reduce")
                    for route, images in sorted(expected.items()):
                        p.goto(f"http://127.0.0.1:{port}"+route)
                        p.evaluate("document.fonts.ready")
                        found = set()
                        for n, el in enumerate(p.locator("img[src]").all()):
                            src = el.get_attribute("src")
                            if src not in images:
                                continue
                            found.add(src)
                            result = inspect_plate(el)
                            rows.append([study, width, theme, route, n, src, *result])
                        require(images <= found, study, route, images-found)
                        if route == "/ulmer-fraktur/":
                            thumb = p.locator('.gallery a:has(img[data-canvas="dark"])').first
                            thumb.click()
                            require(qualified(inspect_plate(p.locator("dialog[open] img"))), "dialog")
                            p.keyboard.press("Escape")
                        if route == "/logos/":
                            el = p.locator('img[data-canvas="dark"]').nth(1)
                            el.evaluate("e=>e.style.setProperty('background','#bcbcbc','important')")
                            broken = inspect_plate(el)
                            require(not qualified(broken) and broken[2] < 15, "negative control", broken)
                    print(study, width, theme, len(rows), flush=True)
                    p.close()
                    (OUT/"plates-pa1.json").write_text(json.dumps(rows, indent=1))
        browser.close()
    failures = [r for r in rows if not qualified(r[6:])]
    require(not failures, len(failures), failures[:5])
    print("PASS", len(rows), "plates + 12 dialogs + 12 negative controls")


if __name__ == "__main__":
    run()
