"""Compare selected E bytes, DOM, routes and the interactive search/tester contracts."""

import json
import sys
from pathlib import Path

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

if not __debug__:
    raise RuntimeError("Run without -O for assertion coverage")

old, new = map(Path, sys.argv[1:3])
base, preview = sys.argv[3:5]
before, after = [
    json.loads((root / "private-manifest.json").read_bytes()) for root in (old, new)
]
assert (
    before["source"]["snapshot"]
    == "0844e39d4c2f2f73bc6cf7532de0dd113c68a90e5c989e9552c439fb51049d60"
)
assert after["release"] == "HOLD" and after["profile"] == "PRIVATE_STATIC"
assert {k for k in before["source"] if before["source"][k] != after["source"][k]} == {
    "snapshot"
}
routes = after["snapshot"]["routes"]
assert routes == before["snapshot"]["routes"] and len(routes) == 44
report = {
    "routes": routes,
    "anchors": 0,
    "galleries": 0,
    "images": 0,
    "studies": [],
    "engines": {},
}
for route in routes:
    a, b = [
        BeautifulSoup(
            (d / "site-private" / route[1:] / "index.html").read_bytes(), "html.parser"
        )
        for d in (old, new)
    ]
    assert b.select_one('a.brand[href="/"]').text == "SHAYE"
    assert bool(b.select_one(".signoff-word")) == (route != "/kontakt/")
    ids = lambda d: [e["id"] for e in d.select('[id^="tafel-"]')]
    assert ids(a) == ids(b), route
    report["anchors"] += len(ids(b))
    assert [str(i) for i in a.select("img")] == [str(i) for i in b.select("img")], route
    for target in b.select(".gallery figure a"):
        assert target.attrs.pop("data-ui") == "media"
    assert a.select(".gallery figure") == b.select(".gallery figure"), route
    for gallery in b.select(".gallery-widget:has(figure)"):
        report["galleries"] += 1
        assert [x["data-mode"] for x in gallery.select(".modes button")] == ["1", "0"]
        assert not gallery.select(".single")
        assert [x.text.strip() for x in gallery.select(".modes button")] == [
            "Standard",
            "Vollbild",
        ]
    if a.select_one(".signature"):
        assert len(b.select('a.signature[href="/about/"]')) == 1
        assert (
            not b.select(".signature a")
            and b.select_one(".signature .action").text == "Profil ↗"
        )
    if route == "/suche/":
        links = b.select(".finder>a")
        assert [(x["href"], x.get_text(strip=True)) for x in a.select(".finder>a")] == [
            (x["href"], x.get_text(strip=True)) for x in links
        ]
        report["images"] = sum(bool(x.img) for x in links)
        report["results"] = len(links)
        for link in links:
            if link.img:
                assert link.img["alt"] == "" and link.img["loading"] == "lazy"
                assert link.img["src"] in after["edges"][route]
    if route == "/":
        assert {x["href"] for x in b.select("main .category-link")} == {
            "/work/",
            "/about/",
            "/projects/",
            "/fotografie/",
            "/type/",
        }
    if route == "/fotografie/":
        assert not b.select(".intro p")
    if route == "/blog/":
        assert "Gedanken zu Design" in b.select_one(".intro p").text
    if route == "/about/":
        assert len(b.select('.profile-index a[href="/blog/"]')) == 1
        assert b.select_one('.profile-index p a[href="/blog/"]')
assert report["anchors"] == 276 and report["galleries"] == 26
assert report["images"] == 30 and report["results"] == 32
with sync_playwright() as pw:
    for eng in ("chromium", "firefox", "webkit"):
        browser = getattr(pw, eng).launch()
        page = browser.new_page(
            viewport={"width": 768, "height": 950},
            color_scheme="light",
            reduced_motion="reduce",
        )
        page.set_default_timeout(5000)
        page.goto(base + "/suche/?q=Oase")
        search = page.locator(".finder input")
        assert search.input_value() == "Oase"
        search.fill("fArBe")
        select = page.locator(".finder select")
        select.select_option(label="Journal")
        assert "kind=Journal" in page.url
        page.go_back()
        assert select.input_value() == "" and search.input_value() == "fArBe"
        page.go_forward()
        assert select.input_value() == "Journal"
        search.fill("zzzzxyz")
        assert page.locator("[data-empty]").is_visible()
        page.locator(".finder button").press("Enter")
        assert page.locator(".finder>a:visible").count() == report["results"]
        assert (
            page.locator(".finder output").inner_text()
            == str(report["results"]) + " Treffer"
        )
        for img in page.locator(".finder img").all():
            img.scroll_into_view_if_needed()
            page.wait_for_function(
                "e=>e.complete && e.naturalWidth>0", arg=img.element_handle()
            )
            img.evaluate("e=>e.decode()")
        page.goto(base + "/architektur/")
        page.locator('button[data-mode="0"]').press("Enter")
        assert page.evaluate(
            """()=>[...document.querySelectorAll('.gallery figure')].every(e=>e.clientWidth>=e.parentElement.clientWidth-1)"""
        )
        page.locator(".gallery a").first.press("Enter")
        page.keyboard.press("ArrowRight")
        page.keyboard.press("Escape")
        page.wait_for_function(
            'document.activeElement.closest("figure")?.id==="tafel-2"'
        )
        page.goto(base + "/")
        page.locator(".manifest-futur").press("Enter")
        assert page.locator(".manifest-futur").get_attribute("data-active") == "true"
        page.locator(".manifest-futur").press("Space")
        assert not page.locator(".manifest-futur").get_attribute("data-active")
        touch = browser.new_page(
            has_touch=True,
            viewport={"width": 320, "height": 700},
            reduced_motion="reduce",
        )
        touch.goto(base + "/")
        touch.locator(".manifest-futur").tap()
        assert touch.locator(".manifest-futur").get_attribute("data-active") == "true"
        touch.locator('[data-slide="1"]').tap()
        assert touch.locator("[data-slide-count]").inner_text().startswith("2")
        touch.goto(base + "/kontakt/")
        touch.locator(".contact-pill").evaluate(
            "e=>e.addEventListener('click',ev=>ev.preventDefault())"
        )
        touch.locator(".contact-pill").tap()
        assert "100" in touch.locator(".contact-pill").evaluate(
            "e=>getComputedStyle(e).fontVariationSettings"
        )
        for path in (new / "preview/E").rglob("index.html"):
            if 'class="tester' not in path.read_text():
                continue
            route = "/" + path.relative_to(new / "preview/E").as_posix().removesuffix(
                "index.html"
            )
            page.goto(preview + route)
            for form in page.locator("form.tester").all():
                if eng == "chromium":
                    report["studies"].append(route)
                options = form.locator("select option").count()
                for idx in range(options):
                    form.locator("select").evaluate(
                        '(e,i)=>{e.selectedIndex=i;e.dispatchEvent(new Event("change"))}',
                        idx,
                    )
                    for slider in form.locator("input:visible").all():
                        slider.press("ArrowRight")
                        assert slider.evaluate("""e=>{const val=e.parentElement.querySelector('output').textContent;
                            return +val===e.valueAsNumber&&e.getAttribute('aria-valuetext').split(' ')[0]===val&&
                            (['tracking','leading'].includes(e.name)||Number.isInteger(+val))}""")
                form.locator("button[type=reset]").click()
                page.wait_for_function(
                    "document.querySelector('.tester input[name=size]').value==='72'"
                )
        report["engines"][eng] = browser.version
        browser.close()
assert report["studies"]
print(json.dumps(report, indent=2))
