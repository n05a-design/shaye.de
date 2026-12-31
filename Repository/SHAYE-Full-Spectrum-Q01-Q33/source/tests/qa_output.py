"""Cross-check rendered social metadata, semantic extraction, browser request priorities."""
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from qa_checks_runtime import StaticServer, all_routes
from qa_product import identity


def verify(site, out):
    errors = []
    rows = {}
    origin = "https://preview.invalid"
    with StaticServer(site) as url, sync_playwright() as pw:
        browser = pw.chromium.launch()
        for route in all_routes(site):
            file = site / (route.lstrip("/") + ("index.html" if route.endswith("/") else ""))
            soup = BeautifulSoup(file.read_bytes(), "html.parser")
            meta = {}
            for tag in soup.select("meta[property], meta[name]"):
                name = tag.get("property", tag.get("name"))
                if name in meta and name != "theme-color":
                    errors.append([route, "duplicate", name])
                meta[name] = tag.get("content")
            for key in ("title", "description"):
                if not meta.get("og:"+key) or meta["og:"+key] != meta.get("twitter:"+key):
                    errors.append([route, "social mismatch", key])
            if meta.get("description") != meta.get("og:description"):
                errors.append([route, "description"])
            image = meta.get("og:image")
            if image != meta.get("twitter:image"):
                errors.append([route, "image mismatch"])
            if image:
                if not image.startswith(origin + "/media/") or not meta.get("og:image:alt"):
                    errors.append([route, "image scope/alt"])
                else:
                    with Image.open(site / image.removeprefix(origin + "/")) as picture:
                        if picture.size != tuple(int(meta["og:image:"+k]) for k in ("width","height")):
                            errors.append([route, "image dimensions"])
            nodes = []
            for script in soup.select('script[type="application/ld+json"]'):
                obj = json.loads(script.string)
                nodes.extend(obj if isinstance(obj, list) else [obj])
            for obj in nodes:
                if not isinstance(obj.get("@type"), str) or obj.get("@context") != "https://schema.org":
                    errors.append([route,"schema"])
                if obj.get("@type") == "BreadcrumbList":
                    items = obj.get("itemListElement", [])
                    if not items or [i["position"] for i in items] != list(range(1, len(items)+1)):
                        errors.append([route,"breadcrumb"])
            page = browser.new_page(viewport={"width":1440,"height":900})
            session = page.context.new_cdp_session(page)
            session.send("Network.enable")
            requests = {}
            def capture(event, target=requests):
                req = event["request"]
                if event["type"] in ("Image","Script","Stylesheet","Font","Media"):
                    target[urlsplit(req["url"]).path] = req.get("initialPriority")
            session.on("Network.requestWillBeSent", capture)
            page.goto(url + route, wait_until="networkidle")
            high = page.locator('img[fetchpriority="high"]').evaluate_all("els=>els.map(e=>new URL(e.currentSrc).pathname)")
            for path in high:
                if requests.get(path) not in ("High","VeryHigh"):
                    errors.append([route, "request priority", path, requests.get(path)])
            rows[route] = dict(metadata=meta, jsonld=nodes,
                headings=[" ".join(h.get_text().split()) for h in soup.select("main h1,main h2,main h3")],
                navigation=[" ".join(a.get_text().split()) for a in soup.select("#primary a")],
                requests=requests, high=high)
            page.close()
        browser.close()
    report = dict(identity=identity(site), status="PASS" if rows and not errors else "FAIL",
                  rows=rows, errors=errors)
    out.write_text(json.dumps(report,indent=2,ensure_ascii=False))
    return report["status"] == "PASS"


if __name__ == "__main__":
    sys.exit(not verify(Path(sys.argv[1]), Path(sys.argv[2])))
