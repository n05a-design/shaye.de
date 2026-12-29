"""Isolated synthetic exclusion test. Never creates or authorizes a real export."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import json
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from synthetic10 import ROUTES, graph, inputs, need, render
from projection09 import inventory


def test():
    files = inputs()
    studies = json.loads(files["content/studies.json"])
    need(studies, "Missing negative control")
    routes = ROUTES
    content = {Path(key).stem: json.loads(value) for key, value in files.items() if key.startswith("content/")}
    uses = inventory(json.loads(files["catalog.json"]), content)
    need({use["route"] for use in uses.values()} == routes, "inventory route scope")
    need(not any("/lab/" in json.dumps(use) for use in uses.values()), "internal inventory")
    with TemporaryDirectory(dir=Path(__file__).resolve().parents[1] / ".local") as work:
        site = render(files, Path(work) / "fixture")
        result = graph(site, routes)
        home = BeautifulSoup((site / "index.html").read_bytes(), "html.parser")
        need([a["href"] for a in home.select(".slide a")] == ["/architektur/", "/oase/"], "slide sequence")
        need(len(home.select(".frames a")) == 1, "photography strip")
        need(len([u for u in uses.values() if u["role"].startswith("hero.asset.")]) == 2, "slide usage")
        for key in ["index.html","oase/index.html"]:
            page = site / key
            original = page.read_bytes()
            for broken in (original.replace(b'data-design="E"', b'data-design="R"'),
                           original.replace(b'</main>', b'<a href="/lab/">Lab</a></main>')):
                page.write_bytes(broken)
                try:
                    graph(site, routes)
                except ValueError:
                    pass
                else:
                    raise RuntimeError("accepted wrong design or internal link")
                finally:
                    page.write_bytes(original)
        for file in result["outputs"]:
            need(not any(part in {"lab", "system", "variants", "studio"} for part in Path(file).parts), file)
            if file.endswith((".html", ".js", ".xml")):
                text = (site / file).read_text()
                need(not any(link in text for link in ("/lab/", "/system/", "/variants/", "/studio/")), file)
                need(not any(s["title"] in text for s in studies.values()), file)
        search = BeautifulSoup((site / "suche/index.html").read_bytes(), "html.parser")
        need(search.select(".finder a") and not search.select('[data-kind="Lab"]'), "search")
        need(len(search.select("#primary a")) == 8, "navigation")
        media = {"/" + name for name in result["outputs"] if name.startswith("media/")}
        referenced = {ref for refs in result["edges"].values() for ref in refs}
        need(media <= referenced, "orphan media")
        print("PASS synthetic only", len(routes), "routes,", len(media), "referenced media")


if __name__ == "__main__":
    test()
