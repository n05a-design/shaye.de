"""No-JS HTTP smoke test over all built routes (R07, R08, D24)."""

from __future__ import annotations

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def require(cond: object, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def main() -> None:
    base = os.environ.get("SHAYE_PREVIEW_URL", "http://127.0.0.1:4327/")
    dist = Path("dist")
    expectations = json.loads(Path("tests/expectations.json").read_text(encoding="utf8"))
    results = []
    exclusions = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(
            java_script_enabled=False,
            viewport={"width": 375, "height": 812},
        )
        page = ctx.new_page()
        for f in sorted(dist.rglob("index.html")):
            route = "/" + f.relative_to(dist).as_posix().removesuffix("index.html")
            url = base.rstrip("/") + route
            resp = page.goto(url)
            require(resp is not None and resp.status == 200, f"HTTP != 200 on {route}")
            require(page.locator("h1").is_visible(), f"H1 not visible without JS on {route}")
            require(page.locator("header nav").is_visible(), f"Header nav not visible without JS on {route}")
            overflow = page.evaluate("document.documentElement.scrollWidth - innerWidth")
            require(overflow <= 0, f"Horizontal overflow ({overflow}px) without JS on {route}")
            results.append({"route": route, "status": resp.status, "overflow": overflow, "result": "PASS"})

        for priv_path in [
            ".local/raw.json",
            ".git/config",
            "package.json",
            "asset_matrix.csv",
            "src/catalog.ts",
        ]:
            resp = ctx.request.get(base.rstrip("/") + "/" + priv_path)
            require(resp.status == 404, f"Private path not excluded ({resp.status}): {priv_path}")
            exclusions.append({"path": priv_path, "status": resp.status, "result": "PASS"})
        browser.close()

    require(len(results) == expectations["htmlRoutes"], f"No-JS route count {len(results)} != {expectations['htmlRoutes']}")
    payload = {
        "engine": "chromium",
        "viewport": [375, 812],
        "javaScriptEnabled": False,
        "routesChecked": len(results),
        "allPassed": True,
        "routes": results,
        "privateExclusions": exclusions,
    }
    Path(".local/nojs.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf8")
    print(f"PASS {len(results)} routes JS off and {len(exclusions)} private path exclusions")


if __name__ == "__main__":
    main()
