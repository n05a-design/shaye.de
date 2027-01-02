"""Capture only the freeze delta from two running E builds. Preserve VR4 provenance."""

import json
import shutil
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

root, old = (Path(x).resolve() for x in sys.argv[1:3])
commit = sys.argv[3]
assert __debug__ and old != root and not root.is_relative_to(Path.cwd())
proof = root / "proof"
proof.mkdir(exist_ok=True)
previous = json.loads((old / "proof/reference.json").read_bytes())
manifest = json.loads((root / "private-manifest.json").read_bytes())
baseline = json.loads((old / "private-manifest.json").read_bytes())
assert manifest["release"] == "HOLD"
assert manifest["outputs"].keys() == baseline["outputs"].keys()
assert all(
    k.endswith(".html") or v == baseline["outputs"][k]
    for k, v in manifest["outputs"].items()
)
assert {
    k for k in baseline["source"] if manifest["source"][k] != baseline["source"][k]
} <= {"snapshot"}
origin = "http://127.0.0.1:4386"
rows, links = [], {}
groups = {"DF-01": "Schriftfamilien", "DF-02": "Landing", "DF-03": "Header"}
style = """e=>{
 const t=e.querySelector('.callout-word,span[data-family]:not(.sample)')||e,s=getComputedStyle(t);
 return [e.getAttribute("href"),s.fontFamily,s.fontVariationSettings,s.color,getComputedStyle(e).outlineStyle]
}"""
clean = """a=>[a,...a.querySelectorAll(':not(.callout-meta)')].every(e=>
 [null,'::before','::after'].every(key=>{
 const s=getComputedStyle(e,key);
 return s.textDecorationLine==='none' && (!key || ['none','normal'].includes(s.content)
   || (s.content.includes('Aa') && s.borderBottomWidth==='0px' && s.backgroundImage==='none'))
 }))"""


def visit(page, url):
    page.mouse.move(1, 1)
    assert page.goto(url).ok
    page.evaluate("document.fonts.ready")


def record(key, name, route, theme):
    if theme == "dark":
        rows.append({"group": key + " · " + groups[key], "name": name, "route": route})
    row = next(r for r in rows if r["name"] == name)
    row[theme] = {}
    return row[theme]


def shot(page, files, state, area):
    file = f"df-{sum(len(r.get(t, {})) for r in rows for t in ('dark', 'light'))}.png"
    page.screenshot(path=proof / file, clip=area)
    files[state] = file


def evidence(key, files, after):
    links.setdefault(key, {"VR4": files["VR4"], "Neu": files[after]})


def samples(p, before, route, count, theme):
    for page, base in ((p, origin), (before, previous["origin"])):
        visit(page, base + route)
        assert page.locator("[data-ui=sample]").count() == count
    for i in range(count):
        targets = [page.locator("[data-ui=sample]").nth(i) for page in (before, p)]
        old_link, link = targets
        for page, node in zip((before, p), targets, strict=True):
            page.mouse.move(1, 1)
            page.evaluate("document.activeElement.blur()")
            node.evaluate("e=>e.scrollIntoView({block:'center'})")
        name = (
            ("Übersicht" if route == "/type/" else "Startseite")
            + " · "
            + link.inner_text().split("→")[0].strip()
        )
        files = record(
            "DF-01", name, route if route != "/" else "/#home-foundry", theme
        )
        rect = link.bounding_box()
        area = {
            "x": 0,
            "y": rect["y"] - 12,
            "width": 1366,
            "height": rect["height"] + 24,
        }
        normal = link.evaluate(style)
        assert normal[:4] == old_link.evaluate(style)[:4] and link.evaluate(clean)
        old_link.hover()
        shot(before, files, "VR4", area)
        shot(p, files, "Normal", area)
        for state in ("Hover", "Fokus"):
            if state == "Hover":
                link.hover()
            else:
                p.mouse.move(1, 1)
                p.keyboard.press("Tab")
                link.evaluate(
                    "e=>{e.focus({preventScroll:true});e.scrollIntoView({block:'center'})}"
                )
                assert link.evaluate(
                    "e=>e.matches(':focus-visible') && getComputedStyle(e).outlineStyle!=='none'"
                )
            action = link.evaluate(style)
            assert (
                action[:4] == old_link.evaluate(style)[:4] and normal[3] != action[3]
            ), (name, action, normal)
            assert link.evaluate(clean), name
            if link.locator(".callout-meta").count():
                assert link.locator(".callout-meta").evaluate(
                    "e=>getComputedStyle(e).textDecorationLine==='underline'"
                )
            shot(p, files, state, area)
        evidence("DF-01", files, "Hover")


def marks(p, before, width, theme):
    for page, base in ((p, origin), (before, previous["origin"])):
        page.set_viewport_size({"width": width, "height": 900})
        visit(page, base + "/")
        page.locator(".slide:visible img").evaluate("e=>e.decode()")
    for key, label, selector in (
        ("DF-02", "Fotobühne", ".switch button"),
        ("DF-03", "Raster", ".brand"),
    ):
        files = record(key, f"{label} · {width} px", "/", theme)
        button = p.locator(selector).first
        if key == "DF-02":
            b = p.locator(".word").bounding_box()
            area = {
                "x": 0,
                "y": b["y"] - 16,
                "width": width,
                "height": b["height"] + 32,
            }
        else:
            area = {"x": 0, "y": 0, "width": min(width, 550), "height": 180}
        shot(before, files, "VR4", area)
        shot(p, files, "Normal", area)
        button.hover()
        shot(p, files, "Hover", area)
        p.mouse.move(1, 1)
        shot(p, files, "Rückkehr", area)
        evidence(key, files, "Normal")
    if width == 1366:
        p.emulate_media(reduced_motion="no-preference")
        files = record("DF-02", "Verlauf · echte CSS-Transition", "/", theme)
        word = p.locator(".word")
        b = word.bounding_box()
        area = {"x": 0, "y": b["y"] - 16, "width": width, "height": b["height"] + 32}
        p.locator(".switch button").last.hover()
        for fraction in (0.06, 0.16, 0.32, 0.55):
            value = word.evaluate(
                """(e,t)=>{
              const a=e.getAnimations().find(a=>a.transitionProperty==='font-variation-settings');
              a.pause();a.currentTime=t*a.effect.getTiming().duration;
              return getComputedStyle(e).fontVariationSettings.match(/"wdth" ([0-9.]+)/)[1]
            }""",
                fraction,
            )
            shot(p, files, "Breite " + str(round(float(value), 1)), area)
        word.evaluate("e=>e.getAnimations().forEach(a=>a.finish())")
        p.mouse.move(1, 1)
        p.emulate_media(reduced_motion="reduce")


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for theme in ("dark", "light"):
        p, before = [
            browser.new_page(
                viewport={"width": 1366, "height": 900},
                reduced_motion="reduce",
                color_scheme=theme,
            )
            for _ in range(2)
        ]
        samples(p, before, "/", 5, theme)
        samples(p, before, "/type/", 4, theme)
        for width in (1366, 320, 768):
            marks(p, before, width, theme)
        p.close()
        before.close()
    browser.close()

rows.sort(key=lambda r: r["group"])
for row in previous["matrix"]:
    if row["name"] in ("SHAYE · Header", "SHAYE · Bühne"):
        continue
    for theme in ("dark", "light"):
        for file in row[theme].values():
            shutil.copyfile(old / "proof" / file, proof / file)
    row["source"] = previous["commit"]
    rows.append(row)
dimensions = {}
for r in rows:
    for theme in ("dark", "light"):
        for name in r[theme].values():
            with Image.open(proof / name) as im:
                dimensions[name] = im.size
ref = {
    "version": "1.0.0-RC1 · Design Freeze",
    "commit": commit,
    "origin": origin,
    "snapshot": manifest["source"]["snapshot"],
    "belege": links,
    "matrix": rows,
    "dimensions": dimensions,
}
(proof / "reference.json").write_text(json.dumps(ref, ensure_ascii=False, indent=2))
print(len(rows), len(dimensions), "images", links)
