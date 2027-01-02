"""Append DF-04 to the sealed three-item review without recapturing unaffected evidence."""

import json
import shutil
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

old, root = (Path(p).resolve() for p in sys.argv[1:3])
assert __debug__ and old != root and not root.is_relative_to(Path.cwd())
proof = root / "proof"
proof.mkdir(exist_ok=True)
ref = json.loads((old / "proof/reference.json").read_bytes())
prior = ref["origin"]
assert set(ref["belege"]) == {"DF-01", "DF-02", "DF-03"}
for file in ref["dimensions"]:
    shutil.copyfile(old / "proof" / file, proof / file)
for row in ref["matrix"]:
    row.setdefault("source", ref["commit"])
ref.update(
    commit=sys.argv[3],
    origin="http://127.0.0.1:4396",
    snapshot=json.loads((root / "private-manifest.json").read_bytes())["source"][
        "snapshot"
    ],
)
group = "DF-04 · Index"
rows = []


def capture(page, label, files, area):
    file = f"index-{width}-{theme}-{len(ref['dimensions'])}.png"
    page.screenshot(path=proof / file, clip=area)
    with Image.open(proof / file) as im:
        ref["dimensions"][file] = im.size
    files[label] = file


with sync_playwright() as pw:
    b = pw.chromium.launch()
    for width in (1366, 768, 320):
        row = {"group": group, "name": f"Index · {width} px", "route": "/"}
        brand = {
            "group": group,
            "name": f"SHAYE bei offenem Index · {width} px",
            "route": "/",
        }
        rows.extend([row, brand])
        for theme in ("dark", "light"):
            p = b.new_page(viewport={"width": width, "height": 900}, color_scheme=theme)
            files = row[theme] = {}
            menu = p.locator("#menu")
            p.goto(prior + "/")
            p.evaluate("document.fonts.ready")
            menu.click()
            p.mouse.move(1, 1)
            area = {
                "x": 0,
                "y": 0,
                "width": width,
                "height": int(p.locator("header").bounding_box()["height"]),
            }
            capture(p, "Vorher", files, area)
            p.goto(ref["origin"] + "/")
            p.evaluate("document.fonts.ready")
            p.locator(".slide:visible img").evaluate("e=>e.decode()")
            capture(p, "Geschlossen", files, area)
            menu.click()
            p.mouse.move(1, 1)
            capture(p, "Offen", files, area)
            head = {"x": 0, "y": 0, "width": min(width, 550), "height": 137}
            images = brand[theme] = {}
            capture(p, "Normal", images, head)
            p.locator(".brand").hover()
            p.wait_for_timeout(450)
            capture(p, "Hover", images, head)
            p.mouse.move(1, 1)
            p.wait_for_timeout(450)
            capture(p, "Rückkehr", images, head)
            p.locator("#theme").click()
            p.mouse.move(1, 1)
            assert menu.get_attribute("aria-expanded") == "true"
            capture(p, "Theme gewechselt", files, area)
            menu.click()
            assert p.locator("#primary").is_hidden()
            p.close()
        if width == 1366:
            ref["belege"]["DF-04"] = {
                "Vorher": row["dark"]["Vorher"],
                "Neu": row["dark"]["Offen"],
                "Theme gewechselt": row["dark"]["Theme gewechselt"],
            }
    b.close()
files = [file for row in rows for t in ("dark", "light") for file in row[t].values()]
assert len(files) == len(set(files)) == 42
spot = next(
    i for i, row in enumerate(ref["matrix"]) if not row["group"].startswith("DF-")
)
ref["matrix"][spot:spot] = rows
(proof / "reference.json").write_text(json.dumps(ref, ensure_ascii=False, indent=2))
print(len(ref["matrix"]), len(ref["dimensions"]), ref["commit"])
