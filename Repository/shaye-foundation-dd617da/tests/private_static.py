"""Independent HTTP check. This runner reads only the external manifest and a static server."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup


def require(condition, label):
    if not condition:
        raise ValueError(label)


def verify(manifest, origin):
    require(manifest["profile"] == "PRIVATE_STATIC" and manifest["release"] == "HOLD", "scope")
    require(origin.startswith("http://127.0.0.1:"), "loopback only")
    output = manifest["outputs"]
    mime = {".html": "text/html", ".css": "text/css", ".js": "javascript",
            ".woff2": "font/woff2", ".webp": "image/webp", ".webm": "video/webm",
            ".xml": "xml", ".txt": "text/plain"}
    for name, digest in output.items():
        with urlopen(origin + "/" + name, timeout=10) as response:
            data = response.read()
            require(hashlib.sha256(data).hexdigest() == digest, name)
            require(mime[Path(name).suffix] in response.headers["Content-Type"], name)
            if name.endswith(".webm"):
                req = Request(origin + "/" + name, headers={"Range": "bytes=32-95"})
                with urlopen(req, timeout=10) as part:
                    require(part.status == 206 and part.read() == data[32:96], name)
                    require(part.headers["Content-Range"] == f"bytes 32-95/{len(data)}", name)
    routes = manifest["snapshot"]["routes"]
    for route in routes:
        with urlopen(origin + route, timeout=10) as response:
            data = response.read()
            require(hashlib.sha256(data).hexdigest() == output[route[1:] + "index.html"], route)
            doc = BeautifulSoup(data, "html.parser")
            require(doc.html["data-design"] == "E" and doc.html["data-scope"] == "private-static", route)
            require(doc.select_one('meta[name=robots][content="noindex,nofollow"]'), route)
            require("HOLD" in doc.footer.text and not doc.select("[data-study],.owner-comparison"), route)
    for path in ("/unknown/", "/lab/", "/system/", "/studio/", "/.local/catalog.json",
                 "/variants/", "/audit/", "/review/", "/media/unknown.woff2"):
        try:
            urlopen(origin + path, timeout=10)
        except HTTPError as error:
            require(error.code == 404 and hashlib.sha256(error.read()).hexdigest() == output["404.html"], path)
        else:
            raise ValueError(path)
    for path in ("/%77ork/", "/work", "/blog/design-thinking/index.html"):
        with urlopen(origin + path, timeout=10) as response:
            require(response.status == 200 and response.geturl().startswith(origin + "/"), path)
            print(path, response.geturl())
    print("PASS", len(output), "files,", len(routes), "routes, 9 error responses, 7 ranges")


if __name__ == "__main__":
    verify(json.loads(Path(sys.argv[1]).read_bytes()), sys.argv[2])
