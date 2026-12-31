"""Full E accessibility, previews, gallery switches, no-script navigation and typography."""

import json
import sys
from pathlib import Path

from browser import run_axe
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1])
base = sys.argv[2]
routes = json.loads((root / "private-manifest.json").read_bytes())["snapshot"]["routes"]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    result = {}
    for theme in ("dark", "light", "nojs"):
        page = browser.new_page(
            color_scheme="light" if theme == "light" else "dark",
            reduced_motion="reduce",
            java_script_enabled=theme != "nojs",
            viewport={"width": 390 if theme == "light" else 1440, "height": 900},
        )
        page.set_default_timeout(6000)
        result[theme] = {}
        for path in routes:
            assert page.goto(base + path).ok
            page.evaluate("document.fonts.ready")
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            ), path
            if theme == "nojs":
                assert (
                    page.locator("#primary a:visible").count()
                    and page.locator("main").is_visible()
                )
                result[theme][path] = True
                continue
            violations = run_axe(page)
            if violations:
                print(path, theme, violations, flush=True)
            data = result[theme][path] = {"axe": violations}
            if page.locator(".modes button").count():
                for mode in ("0", "1"):
                    page.locator(f'.modes [data-mode="{mode}"]').press("Enter")
                    assert page.locator(".gallery").get_attribute("data-mode") == mode
                    assert (
                        page.locator(".modes [aria-pressed=true]").get_attribute(
                            "data-mode"
                        )
                        == mode
                    )
                data["gallery"] = True
            data["previews"] = page.eval_on_selector_all(
                ".finder>a>img,.card .picture img,.frames img",
                """async imgs=>Promise.all(imgs.map(async img=>{
                img.loading='eager';await img.decode();
                let r=img.getBoundingClientRect(),box=img.parentElement.getBoundingClientRect(),s=getComputedStyle(img);
                return [img.currentSrc.split('/').pop(),img.naturalWidth,img.naturalHeight,s.objectFit,
                    Math.abs(r.width-box.width),img.closest('.frames')?0:Math.abs(r.height-box.height),s.objectPosition]
            }))""",
            )
            for image in data["previews"]:
                assert image[3] == "cover" and max(image[4:6]) < 1, (path, image)
        page.close()
    browser.close()
(root / "pages.json").write_text(json.dumps(result, indent=2))
assert len(routes) == 44 and all(
    sum(x.get("gallery", False) for x in result[k].values()) == 26
    for k in ("dark", "light")
)
assert not any(x["axe"] for k in ("dark", "light") for x in result[k].values())
