"""DF-03/04: compare every persistent control and the text range across index states."""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

root, out = (Path(s).resolve() for s in sys.argv[1:3])
assert __debug__ and not out.is_relative_to(Path.cwd())
out.mkdir(exist_ok=True)
manifests = [root / n for n in ("manifest.json", "private-manifest.json") if (root / n).is_file()]
assert len(manifests) == 1
routes = json.loads(manifests[0].read_bytes())["snapshot"]["routes"]
assert len(routes) == 44
base = sys.argv[3]
widths = {320, 390, 768, 1024, 1366, 1920}
for edge in (487, 720, 768, 960, 1056):
    widths.update((edge - 1, edge, edge + 1))

read = """() => {
 const get=s=>document.querySelector(s), box=e=>{
   const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]
 };
 const range=document.createRange();range.selectNodeContents(get('.brand'));
 const fixed=Object.fromEntries(['.brand','.channel','.direct','#menu','#theme'].map(s=>[s,box(get(s))]));
 const c=getComputedStyle(get('.channel'),'::before');
 const m=get('#menu'), t=get('#theme'), n=get('#primary');
 return {fixed, indicator:[c.width,c.height,c.margin], word:box(range),
    index:m.getAttribute('aria-expanded'), visible:!!n.offsetHeight,
    top:box(n)[1], glyph:getComputedStyle(m,'::after').content,
    light:t.getAttribute('aria-pressed'), label:t.getAttribute('aria-label'),
    overflow:document.documentElement.scrollWidth>innerWidth};
}"""


def state(page, opened, light):
    v = page.evaluate(read)
    assert v["visible"] == opened and v["index"] == str(opened).lower(), v
    assert v["glyph"].strip('"') == ("−" if opened else "+")
    assert v["light"] == str(light).lower()
    assert v["label"] == ("Dunkles" if light else "Helles") + " Design aktivieren"
    m, t = v["fixed"]["#menu"], v["fixed"]["#theme"]
    assert m[0] + m[2] < t[0] and abs(t[1] - m[1]) < 2 and not v["overflow"], v
    if opened:
        assert v["top"] >= max(y + h for x, y, w, h in v["fixed"].values())
    return v


def stable(a, b):
    return a["indicator"] == b["indicator"] and all(
        abs(x - y) < 0.02
        for k in a["fixed"]
        for x, y in zip(a["fixed"][k], b["fixed"][k], strict=True)
    )


def cycle(page, light, full):
    menu = page.locator("#menu")
    theme = page.locator("#theme")
    assert theme.count() == 1 and menu.get_attribute("aria-controls") == "primary"
    page.mouse.move(1, 1)
    first = state(page, False, light)
    menu.press("Enter")
    opened = state(page, True, light)
    samples = [first, opened]
    if full:
        page.locator(".brand").hover()
        narrow = state(page, True, light)
        x, _, w, _ = narrow["word"]
        left, _, width, _ = first["word"]
        assert x > left + 20 and abs(x + w - left - width) < 1
        page.mouse.move(1, 1)
        theme.press("Space")
        switched = state(page, True, not light)
        assert theme.evaluate(
            "e=>e===document.activeElement && e.matches(':focus-visible')"
        )
        theme.press("Space")
        restored = state(page, True, light)
        samples.extend([switched, restored])
        assert stable(first, narrow)
        page.keyboard.press("Escape")
        assert menu.evaluate("e=>e===document.activeElement")
    else:
        menu.press("Space")
    samples.append(state(page, False, light))
    for sample in samples:
        assert stable(first, sample) and first["word"] == sample["word"], (
            first,
            sample,
        )
    if full:
        samples.append(narrow)
    return samples


with sync_playwright() as pw:
    for name in ("chromium", "firefox", "webkit"):
        browser = getattr(pw, name).launch()
        for theme in ("dark", "light"):
            p = browser.new_page(color_scheme=theme, reduced_motion="reduce")
            p.set_default_timeout(6000)
            results = {}
            for path in routes if name == "chromium" else ["/", "/kontakt/", "/type/"]:
                assert p.goto(base + path).ok
                p.evaluate("document.fonts.ready")
                for width in sorted(widths) if path == "/" else [320, 1366]:
                    p.set_viewport_size({"width": width, "height": 820})
                    print(name, theme, path, width, flush=True)
                    samples = cycle(
                        p, theme == "light", path in ("/", "/kontakt/", "/type/")
                    )
                    results[f"{path} {width}"] = samples
                    if path == "/" and width == 1366:
                        p.locator("#menu").click()
                        for css in [
                            "#theme{order:6!important}",
                            "#menu{transform:translateY(2px)}",
                        ]:
                            style = p.add_style_tag(content=css)
                            assert not stable(samples[0], p.evaluate(read))
                            style.evaluate("e=>e.remove()")
                        p.keyboard.press("Escape")
            (out / f"{name}-{theme}.json").write_text(json.dumps(results))
            p.close()
        browser.close()
