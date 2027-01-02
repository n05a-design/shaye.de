"""Rendered transition paths, including intermediate and return frames."""

import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

if not __debug__:
    raise RuntimeError("Run without -O for assertion coverage")

base, folder, *selected = sys.argv[1:]
out = Path(folder).resolve()
assert not out.is_relative_to(Path.cwd())
out.mkdir(parents=True, exist_ok=True)
roles = [
    ("landing", "/", ".switch button", ".word", "wdth", 50, 0),
    ("header", "/", ".brand", ".brand", "wdth", 50, 0),
    ("showcase", "/", ".manifest-futur", ".manifest-futur", "futr", 0, 100),
    (
        "signature",
        "/oase/",
        ".signature",
        ".signature-name .flw-cap",
        "wdth",
        0,
        90,
    ),
    ("footer", "/oase/", ".signoff", ".signoff-word", "mono", 0, 100),
    ("mail", "/kontakt/", ".contact-pill", ".contact-pill", "mono", 0, 100),
]
if selected:
    assert set(selected) <= {r[0] for r in roles}
    roles = [r for r in roles if r[0] in selected]
observe = """e=>{
  const s=getComputedStyle(e), r=document.createRange();r.selectNodeContents(e);
  const b=r.getBoundingClientRect();
  return [s.fontVariationSettings,b.x,b.right,b.width,s.fontFamily,s.letterSpacing,
          parseFloat(s.webkitTextStrokeWidth)/parseFloat(s.fontSize),s.webkitTextStrokeColor===s.color]
}"""


def axis(row, tag):
    return float(re.search('"' + tag + r'"\s+([0-9.eE+-]+)', row[0])[1])


def track(node):
    node.evaluate(
        """e=>{
        window.series=[];
        const sample=() => {
          window.series.push((OBSERVE)(e));
          window.frame=requestAnimationFrame(sample)
        };
        sample()
    }""".replace("OBSERVE", observe)
    )


def finish(page, node, key, start, end):
    page.wait_for_function(
        """([key, end]) => series.length > 2 &&
      series.at(-1)[0].includes('"'+key+'" '+end) &&
      !document.getAnimations().some(a=>a.transitionProperty==='font-variation-settings' && a.playState==='running')""",
        arg=[key, end],
        timeout=5000,
    )
    rows = page.evaluate("()=>{cancelAnimationFrame(frame);return series}")
    values = [axis(row, key) for row in rows]
    assert values[0] == start and values[-1] == end, (key, values)
    assert any(0.15 < (v - start) / (end - start) < 0.85 for v in values), values
    for row in rows:
        assert (
            row[1] >= 0
            and row[2] <= page.viewport_size["width"]
            and "0a37f7b438c7484c5d35" in row[4]
        ), row
    return rows


with sync_playwright() as pw:
    for engine in ("chromium", "firefox", "webkit"):
        browser = getattr(pw, engine).launch()
        report = {}
        for width in (320, 1366):
            page = browser.new_page(viewport={"width": width, "height": 820})
            page.set_default_timeout(5000)
            for role, path, trigger, selector, tag, lo, hi in roles:
                print(engine, width, role, flush=True)
                page.mouse.move(1, 1)
                page.goto(base + path)
                page.evaluate("document.fonts.ready")
                button = page.locator(trigger).first
                node = page.locator(selector).first
                button.evaluate("e=>e.scrollIntoView({block:'center'})")
                page.wait_for_timeout(240)
                # Commit a painted rest frame before interacting with scrolled content.
                page.screenshot(path=out / f"{engine}-{width}-{role}-rest.png")
                track(node)
                button.hover()
                forward = finish(page, node, tag, lo, hi)
                if role == "header":
                    assert (
                        abs(
                            float(forward[0][5][:-2])
                            / node.evaluate(
                                "e=>parseFloat(getComputedStyle(e).fontSize)"
                            )
                            - 0.01
                        )
                        < 0.00001
                    )
                page.screenshot(path=out / f"{engine}-{width}-{role}-active.png")
                track(node)
                page.mouse.move(1, 1)
                back = finish(page, node, tag, hi, lo)
                if role in ("landing", "header"):
                    assert forward[-1][3] < forward[0][3] * 0.93
                    assert back[-1][3] > back[0][3] * 1.07
                    assert all(axis(row, "wght") == 450 for row in forward + back)
                    stroke = .020 if role == "landing" else 0
                    assert all(abs(row[6] - stroke) < .0001 and row[7] for row in forward + back)
                    if role == "header":
                        assert all(
                            abs(row[2] - forward[0][2]) < 1 for row in forward + back
                        )
                if role == "showcase":
                    assert all(axis(row, "wdth") == 0 for row in forward + back)
                fixed = {
                    re.sub('"' + tag + r'"\s+[0-9.eE+-]+', "", row[0])
                    for row in forward + back
                }
                assert len(fixed) == 1, fixed
                if role == "signature":
                    assert forward[-1][3] > forward[0][3] * 1.07
                if role == "mail":
                    assert all("futr" not in row[0] for row in forward + back)
                if role == "signature":
                    assert node.evaluate("e=>e.getClientRects().length") == 1
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth"
                )
                report[f"{width}-{role}"] = {"forward": forward, "back": back}
                if engine == "chromium":
                    page.screenshot()
                    button.hover()
                    mid = node.evaluate("""e=>{
                      const a=e.getAnimations().find(a=>a.transitionProperty==='font-variation-settings');
                      a.pause();a.currentTime=a.effect.getTiming().duration*.17;
                      return getComputedStyle(e).fontVariationSettings
                    }""")
                    assert min(lo, hi) < axis([mid], tag) < max(lo, hi)
                    report[f"{width}-{role}"]["captured"] = mid
                    page.screenshot(path=out / f"{role}-{width}.png")
                    node.evaluate("e=>e.getAnimations().forEach(a=>a.play())")
                if role == "header":
                    button.hover()
                    page.wait_for_timeout(450)
                    page.mouse.down()
                    page.wait_for_timeout(450)
                    assert axis(node.evaluate(observe), tag) == 0
                    with page.expect_navigation():
                        page.mouse.up()
                    page.wait_for_load_state("load")
                    page.mouse.move(2, 180)
                    page.wait_for_timeout(500)
                    assert axis(node.evaluate(observe), tag) == 50
            page.close()
        (out / f"{engine}.json").write_text(json.dumps(report))
        browser.close()
