"""Exercise the actual final static tree, including URL-encoded fragments."""
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from synthetic10 import graph, need, PIN, ORIGIN


def test(site):
    pin = json.loads(PIN.read_bytes())
    need(all(pin[k] == v for k, v in graph(site).items()), "control")
    with TemporaryDirectory() as work:
        root = Path(work)
        copy = root / "dist"
        shutil.copytree(site, copy)
        shutil.copyfile(site.parent / "chunks.json", root / "chunks.json")
        page = copy / "index.html"
        original = page.read_text()
        for label, markup, expected in [
            ("encoded valid", '<span id="Größe"></span><a href="#Gr%C3%B6%C3%9Fe">OK</a>', None),
            ("local", '<a href="#missing">Broken</a>', "missing target"),
            ("cross", '<a href="/oase/#missing">Broken</a>', "missing target"),
            ("encoded missing", '<a href="#miss%69ng">Broken</a>', "missing target"),
            ("absolute", f'<a href="{ORIGIN}/oase/#missing">Broken</a>', "missing target"),
            ("duplicate", '<span id="menu"></span>', "duplicate ID"),
            ("internal", '<a href="/lab/">Lab</a>',  "internal link /"),
        ]:
            page.write_text(original.replace("</main>", markup + "</main>"))
            try:
                graph(copy)
            except ValueError as error:
                need(expected and expected in str(error), f"{label}: {error}")
            else:
                need(expected is None, label)
            print(label, "REJECTED" if expected else "ACCEPTED")
        page.write_text(original)
        (copy / "media/unknown.woff2").write_bytes(b"test")
        try:
            graph(copy)
        except ValueError as error:
            need("unreferenced resource" in str(error), str(error))
        else:
            raise ValueError("unapproved font")
        print("unapproved font REJECTED")


if __name__ == "__main__":
    test(Path(sys.argv[1]))
