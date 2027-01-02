#!/usr/bin/env python3
"""Permanent performance budget and static HTML-contract gate for SHAYE E distributions."""

from __future__ import annotations

import gzip
import json
import os
import sys
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
BUDGETS_PATH = ROOT / "tests/perf_budgets.json"


def require(cond: object, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def classify_route(route: str, body_page: str) -> str:
    if route == "/":
        return "home"
    if route == "/404.html":
        return "error"
    if route == "/suche/":
        return "suche"
    if body_page in {"case", "series", "family", "post"}:
        return body_page
    return "standard"


def check_distribution(site: Path, budgets_path: Path = BUDGETS_PATH) -> dict:
    budgets = json.loads(budgets_path.read_text(encoding="utf-8"))
    g = budgets["global"]
    rtypes = budgets["routeTypes"]

    sys.path.insert(0, str(ROOT / "scripts"))
    from synthetic10 import graph, sha
    receipt = site.parent / "manifest.json"
    require(not receipt.is_symlink() and receipt.stat().st_nlink == 1, "manifest alias")
    require(not (site.parent.parent / "PENDING").exists(), "pending")
    manifest = json.loads(receipt.read_bytes())
    private = manifest["profile"] == "PRIVATE_STATIC"
    routes = manifest["snapshot"]["routes"]
    require("/" in routes and len(set(routes)) == len(routes) and "/404.html" not in routes, "route set")
    require(manifest["design"] == "E", "design")
    if private:
        require(manifest["release"] == "HOLD" and manifest["source"]["snapshot"] == sha(manifest["snapshot"]), "receipt")
        checked = graph(site, set(routes), private_static=True, receipt_chunks=manifest["chunks"])
        require(all(manifest[k] == v for k,v in checked.items()), "manifest mismatch")
    else:
        from public_release import verify_public
        verify_public(site)
    referenced = {ref.lstrip("/") for refs in manifest["edges"].values() for ref in refs}
    expected = {r[1:] + "index.html" for r in routes} | {"404.html", "robots.txt", "sitemap.xml"}
    for key in manifest["outputs"]:
        require(key in expected or (key in referenced and key.startswith(("media/", "_astro/", "downloads/"))),
                "orphan or unexpected " + key)
    astro_dir = site / "_astro"
    require(astro_dir.is_dir(), "Missing _astro directory")
    comp_css = sorted(astro_dir.glob("composition.*.css"))
    require(len(comp_css) >= g["minExternalCompositionCssFiles"], "Missing external composition.*.css")
    for f in comp_css:
        raw = f.read_bytes()
        gz = gzip.compress(raw, 9)
        require(len(raw) <= g["maxExternalCompositionCssRawBytes"], f"{f.name} raw {len(raw)} > {g['maxExternalCompositionCssRawBytes']}")
        require(len(gz) <= g["maxExternalCompositionCssGzipBytes"], f"{f.name} gzip {len(gz)} > {g['maxExternalCompositionCssGzipBytes']}")

    base_css = set(astro_dir.glob("*.css")) - set(comp_css)
    require(base_css and sum(f.stat().st_size for f in base_css) <= g["maxExternalBaseCssRawBytes"], "base CSS budget")
    js_files = sorted(astro_dir.glob("*.js"))
    require(js_files, "Missing _astro/*.js")
    for f in js_files:
        require(f.stat().st_size <= g["maxExternalJsRawBytes"], f"{f.name} raw {f.stat().st_size} > {g['maxExternalJsRawBytes']}")

    checked_routes = 0
    for html_file in sorted(site.rglob("*.html")):
        rel = html_file.relative_to(site).as_posix()
        route = "/404.html" if rel == "404.html" else "/" + rel.removesuffix("index.html")
        raw = html_file.read_bytes()
        gz = gzip.compress(raw, 9)
        soup = BeautifulSoup(raw, "html.parser")
        body_page = soup.body.get("data-page", "") if soup.body else ""
        rtype = classify_route(route, body_page)
        lim = rtypes[rtype]

        require(len(raw) <= lim["maxHtmlRawBytes"], f"{route} ({rtype}) raw {len(raw)} > {lim['maxHtmlRawBytes']}")
        require(len(gz) <= lim["maxHtmlGzipBytes"], f"{route} ({rtype}) gzip {len(gz)} > {lim['maxHtmlGzipBytes']}")

        comp_inline = sum(len(s.text.encode("utf-8")) for s in soup.select("style.composition"))
        require(comp_inline <= g["maxInlineCompositionStyleBytes"], f"{route} has inline style.composition ({comp_inline} B)")
        require(soup.select_one('link.composition[rel="stylesheet"]'), f"{route} missing external link.composition")

        sheets = soup.select('link[rel~="stylesheet"]')
        for link in sheets:
            file = site / link["href"].removeprefix("/")
            require(file in (comp_css if "composition" in link.get("class", []) else base_css),
                    f"{route} unknown stylesheet")
            require(not link.has_attr("disabled") and link.get("media", "all") == "all", "inactive CSS")
        require(any("composition" not in el.get("class", []) for el in sheets), "missing base CSS")
        require(all(img.get("loading") != "lazy" for img in soup.select('img[fetchpriority="high"]')), "lazy priority")
        inline_style = sum(len(s.text.encode("utf-8")) for s in soup.select("style"))
        require(inline_style <= lim["maxInlineStyleBytes"], f"{route} ({rtype}) inline style {inline_style} > {lim['maxInlineStyleBytes']}")

        ids = [el["id"] for el in soup.select("[id]")]
        require(len(ids) - len(set(ids)) <= g["maxDuplicateIds"], f"{route} duplicate IDs")

        if g["requireVideoPreloadNone"]:
            for v in soup.select("video"):
                require(v.get("preload") == "none", f"{route} video missing preload='none'")

        fp_high = sum(1 for img in soup.select("img") if img.get("fetchpriority") == "high")
        if lim["requireFetchPriorityHigh"]:
            require(fp_high >= lim["requireFetchPriorityHigh"], f"{route} ({rtype}) fetchpriority='high' count {fp_high} < {lim['requireFetchPriorityHigh']}")
        require(fp_high <= 1, f"{route} has {fp_high} fetchpriority='high' images (expected <= 1)")

        if not private:
            require("HOLD" not in soup.get_text(), "public HOLD")
        elif g["requireHoldMarker"]:
            require("HOLD" in (soup.footer.text if soup.footer else ""), f"{route} missing HOLD footer marker")

        checked_routes += 1

    require(checked_routes == len(routes) + 1, "incomplete site")
    return {"status": "PASS", "routesChecked": checked_routes, "compositionCss": [f.name for f in comp_css]}


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SHAYE_VERIFY_DIST", str(Path.home() / "SHAYE-Perf-RC1/site-private")))
    print(json.dumps(check_distribution(target), indent=2))
