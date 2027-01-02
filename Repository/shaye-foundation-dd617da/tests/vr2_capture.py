"""Private paired captures. Run against a sealed reference or the candidate."""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

base, label, directory = sys.argv[1:]
out = Path(directory).resolve()
if out.is_relative_to(Path(__file__).resolve().parents[1]) or label not in (
    "vorher",
    "nachher",
):
    raise ValueError("Private captures only, use vorher or nachher")
out.mkdir(parents=True, exist_ok=True)
targets = [
    ("/", ".hero", ".switch button"),
    ("/", "header", ".brand"),
    ("/", ".manifest-kinetic", "[data-axis-demo]:nth-child(2)"),
    ("/rift/", ".tester", ""),
    ("/", "#home-foundry", "#home-foundry h2"),
    ("/fotografie/", "main", ""),
    ("/suche/", ".finder", ""),
    ("/architektur/", ".gallery-widget", ""),
    ("/about/", ".profile-index", ""),
    ("/blog/", ".intro", ""),
    ("/oase/", ".signature", ".signature"),
    ("/oase/", "footer", ".signoff"),
    ("/kontakt/", "main", ".contact-pill"),
    ("/", ".hero", ""),
    ("/about/", ".profile-intro", ""),
    ("/", ".manifest-kinetic", ".manifest-weight"),
    ("/", ".manifest-kinetic", ".manifest-mono"),
    ("/oase/", ".project-story .lead", ""),
    ("/kontakt/", "main", ""),
]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(
        viewport={"width": 1320, "height": 900}, color_scheme="dark"
    )
    page.set_default_timeout(5000)
    metrics = {}
    for i, (path, selector, hover) in enumerate(targets, 1):
        page.mouse.move(0, 0)
        page.goto(base + path)
        page.evaluate("document.fonts.ready")
        node = page.locator(selector).first
        node.evaluate("e=>e.scrollIntoView({block:'start'})")
        if i == 4:
            page.locator(".tester input[name=wght]").first.evaluate(
                "e=>{e.value=477.9163;e.dispatchEvent(new Event('input',{bubbles:true}))}"
            )
        if i == 8:
            page.locator('button[data-mode="0"]').first.click()
        if hover:
            page.locator(hover).first.hover()
        page.wait_for_timeout(850)
        box = node.bounding_box()
        metrics[i] = page.locator(
            ".word,.brand,.signature a:first-child,.signature .flw-cap,.signature .flw-wrap,.signature-name,.signoff,.contact-pill,.manifest-word"
        ).evaluate_all("""els=>els.map(e=>{
          const s=getComputedStyle(e), r=document.createRange();r.selectNodeContents(e);
          return [e.className,s.fontFamily,s.fontVariationSettings,r.getBoundingClientRect().width,s.letterSpacing]
        })""")
        page.screenshot(
            path=out / f"{label}-{i:02}.png",
            clip={
                "x": 0,
                "y": max(0, box["y"]),
                "width": 1320,
                "height": min(900, box["height"]),
            },
        )
    (out / f"{label}.json").write_text(json.dumps(metrics, indent=2))
