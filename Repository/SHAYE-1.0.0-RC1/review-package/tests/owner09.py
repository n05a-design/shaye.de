from pathlib import Path
import json
from playwright.sync_api import sync_playwright

counts = json.loads(Path(".local/scope09.json").read_text())
with sync_playwright() as pw:
    for engine in ("chromium", "firefox", "webkit"):
        b = getattr(pw, engine).launch()
        p = b.new_page(viewport=dict(width=360, height=800))
        p.set_default_timeout(6000)
        p.goto(Path(".local/Owner-Decision-Center.html").resolve().as_uri())
        if not p.locator("output").inner_text().startswith(str(counts["register"])):
            raise RuntimeError("missing register")
        p.fill("#filter", "/oase/")
        if (
            not 0
            < int(p.locator("output").inner_text().split()[0])
            < counts["register"]
        ):
            raise RuntimeError("filter")
        if not p.evaluate("document.documentElement.scrollWidth<=innerWidth"):
            raise RuntimeError("overflow")
        p.select_option("[name=home]", "A")
        with p.expect_download() as save:
            p.click("button")
        result = json.loads(save.value.path().read_bytes())
        if (
            result["status"] != "DRAFT"
            or result["release"] != "HOLD"
            or result["choices"]["home"] != "A"
        ):
            raise RuntimeError("gate")
        b.close()
        print("PASS owner draft, filter, HOLD", engine)
