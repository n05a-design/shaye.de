"""Counterexamples and independent interaction checks on the assembled local package."""

import json
import sys
from pathlib import Path

from browser import run_axe
from playwright.sync_api import sync_playwright

if not __debug__:
    raise RuntimeError("Run without -O")
root = Path(sys.argv[1])
ref = json.loads((root / "proof/reference.json").read_bytes())
origin = ref["origin"]
system = sys.argv[2] + "/system/"
assert (
    ref["snapshot"]
    == json.loads((root / "private-manifest.json").read_bytes())["source"]["snapshot"]
)
assert set(ref["belege"]) == {"DF-01", "DF-02", "DF-03", "DF-04"}
for key, links in ref["belege"].items():
    assert {"Vorher" if key == "DF-04" else "VR4", "Neu"} <= links.keys()
    assert all((root / "proof" / file).is_file() for file in links.values())
for r in ref["matrix"]:
    for theme in ("light", "dark"):
        for f in r[theme].values():
            assert (root / "proof" / f).stat().st_size > 100
        if "Hover" in r[theme]:
            assert (root / "proof" / r[theme]["Hover"]).read_bytes() != (
                root / "proof" / r[theme]["Normal"]
            ).read_bytes(), r
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(
        viewport={"width": 1366, "height": 900}, reduced_motion="reduce"
    )
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(origin + "/")
    page.evaluate("document.fonts.ready")
    assert not page.locator("main").get_by_text("Selected Work").count()
    assert page.locator('.opening-links a[href="/work/"]').count() == 1
    measure = """e=>{let r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().width}"""
    for selector, hit in [
        (".word", '[data-slide="1"]'),
        (".word", '[data-slide="-1"]'),
        (".brand", ".brand"),
    ]:
        word = page.locator(selector)
        for invert in (False, True):
            page.mouse.move(1, 1)
            if invert:
                scope = selector if selector == ".brand" else ".switch:hover ~ .word"
                style = page.add_style_tag(
                    content=f'{selector}{{font-variation-settings:"wght" 450,"wdth" 0!important}} {scope}:is(.word,:hover){{font-variation-settings:"wght" 450,"wdth" 50!important}}'
                )
            start = word.evaluate(measure)
            page.locator(hit).hover()
            end = word.evaluate(measure)
            assert end > start if invert else end < start, (selector, start, end)
            print("reversed rejected" if invert else "actual", hit, start, end)
            if invert:
                style.evaluate("e=>e.remove()")
    page.mouse.move(1, 1)
    for route in json.loads((root / "private-manifest.json").read_bytes())["snapshot"][
        "routes"
    ]:
        page.goto(origin + route)
        page.evaluate("document.fonts.ready")
        page.locator("#menu").press("Enter")
        current = page.locator("#primary a[aria-current]")
        if current.count():
            cap = current.locator(".flw-cap")
            before = cap.evaluate("e=>getComputedStyle(e).color")
            current.hover()
            assert cap.evaluate("e=>getComputedStyle(e).color") != before
        page.keyboard.press("Escape")
        page.mouse.move(1, 1)
        if page.locator(".signature").count():
            assert page.locator('#mehr a[href="/about/"]').count() == 1
            assert not page.locator('#mehr a[href="/kontakt/"]').count()
            assert page.locator('footer .signoff[href="/kontakt/"]').count() == 1
            assert page.locator(".lead").evaluate(
                "e=>getComputedStyle(e,'::after').display!=='none'"
            )
        if page.locator(".gallery figure").count():
            page.locator(".gallery a").first.press("Enter")
            assert page.locator("dialog[open]").is_visible()
            page.keyboard.press("Escape")
    assert page.request.get(origin + "/proof/reference.json").status == 404
    assert page.request.get(origin + "/system/").status == 404
    page.goto(system + "#konsistenz")
    page.wait_for_selector(".matrix-row")
    assert page.locator(".matrix-row").count() == len(ref["matrix"])
    assert page.locator(".reacceptance-card").count() == 4
    page.evaluate("document.fonts.ready")
    page.locator("#konsistenz").evaluate("e=>e.scrollIntoView()")
    page.screenshot(path=root / "system-matrix.png")
    page.select_option("#matrix-theme", "light")
    page.select_option("#matrix-role", "Titel")
    assert page.locator(".matrix-row").count() >= 8
    for w in (1366, 320):
        page.set_viewport_size({"width": w, "height": 900})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), w
        page.evaluate(
            "Promise.all([...document.querySelectorAll('.matrix-row img')].map(e=>{e.loading='eager';return e.decode()}))"
        )
        page.screenshot(path=root / f"system-{w}.png")
    page.set_viewport_size({"width": 1366, "height": 900})
    field = page.locator("[data-finding=DF-04] select")
    field.select_option("korrektur")
    page.reload()
    page.wait_for_selector(".matrix-row")
    assert field.input_value() == "korrektur"
    with page.expect_download() as downloaded:
        page.get_by_text("Protokoll sichern", exact=False).first.click()
    data = json.loads(downloaded.value.path().read_bytes())
    assert len(data["punkte"]) == 4 and data["commit"] == ref["commit"]
    assert (
        next(x for x in data["punkte"] if x["id"] == "DF-04")["status"] == "KORREKTUR"
    )
    for theme in ("light", "dark"):
        page.emulate_media(color_scheme=theme)
        issues = run_axe(page)
        print("system axe", theme, issues)
        assert not issues
    assert not errors, errors
    browser.close()
    print("PASS private controls, reversal, gallery, signature, matrix and export")
