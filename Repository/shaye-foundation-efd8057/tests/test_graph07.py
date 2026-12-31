import copy
import sys, json, shutil, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from graph07 import build, verify, require, ROOT, POLICY

site, actual = build()
policy = json.loads(POLICY.read_bytes())
require(
    len(actual["nodes"]) == 15 and len(actual["nodes"]["/sitemap.xml"]["uses"]) == 2,
    "missing nodes",
)
require(
    "/clip.webm" in actual["closure"]["/studie/index.html"]
    and "/clip.webm" not in actual["closure"]["/index.html"],
    "incorrect usage",
)
print("PASS multi-route closure")
tests = []


def deny(name, mutation):
    with tempfile.TemporaryDirectory(dir=ROOT / ".local") as tmp:
        folder = Path(tmp) / "site"
        shutil.copytree(site, folder)
        p = copy.deepcopy(policy)
        mutation(folder, p)
        try:
            verify(folder, p)
        except ValueError:
            tests.append(name)
            return
        raise RuntimeError(name)


deny("extra", lambda d, p: (d / "extra.json").touch())
deny("missing", lambda d, p: (d / "wide.webp").rename(Path(d.parent) / "missing"))
deny("hash", lambda d, p: (d / "blue.webp").write_bytes(b"changed"))
deny("usage", lambda d, p: p["nodes"]["/index.html"]["uses"].pop())
deny("font", lambda d, p: p["nodes"].pop("/sample.woff2"))
deny("video", lambda d, p: p["closure"]["/studie/index.html"].remove("/clip.webm"))
deny("empty", lambda d, p: p.clear())
deny("contradiction", lambda d, p: p.update(profile="HOLD"))
deny("link", lambda d, p: (d / "link").symlink_to("index.html"))
for path, src, target in [
    ("index.html", 'href="/"', 'href="/studio/"'),
    ("main.css", "/font.css", "/secret.css"),
    ("main.js", '"/interaction.js"', "variable"),
    ("sitemap.xml", "/studie/", "/private/"),
    ("mark.svg", "/blue.webp", "/secret.webp"),
    ("routes.json", "/studie/", "/draft/"),
    ("robots.txt", "portfolio.invalid", "external.invalid"),
    ("base.js", "/routes.json", "/hidden.json"),
    ("studie/index.html", 'poster="/blue.webp"', 'poster="/wide.webp"'),
]:

    def leak(d, p, *, path=path, src=src, target=target):
        f = d / path
        text = f.read_text()
        require(src in text, "invalid mutation")
        f.write_text(text.replace(src, target, 1))

    deny(path, leak)
require(len(tests) == 18, "missing cases")
print("PASS 18 blocked mutations", tests)
(ROOT / ".local/graph07.json").write_text(
    json.dumps(dict(actual=actual, blocked=tests), indent=2)
)

# Compare actual HTTP requests with the per-route closure, including JS chunks.
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import threading
from functools import partial


class Synthetic(SimpleHTTPRequestHandler):
    def list_directory(self, path):
        self.send_error(403)

    def log_message(self, *args):
        pass


with (
    ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(Synthetic, directory=str(site))
    ) as srv,
    sync_playwright() as pw,
):
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{srv.server_port}"
    b = pw.chromium.launch()
    for path in ["/", "/studie/"]:
        page = b.new_page()
        urls = set()
        failures = []

        def intercept(route, *, failures=failures, urls=urls):
            url = route.request.url
            urls.add(url.removeprefix(origin))
            if not url.startswith(origin + "/"):
                failures.append("external")
                route.abort()
            else:
                route.continue_()

        page.route("**/*", intercept)
        page.on("pageerror", lambda e, *, failures=failures: failures.append(str(e)))
        page.on(
            "response",
            lambda r, *, failures=failures: failures.append(str(r.status)) if r.status >= 400 else None,
        )
        page.goto(origin + path)
        page.wait_for_selector('body[data-ready=yes][data-count="2"]', timeout=5000)
        page.evaluate("document.fonts.ready")
        page.wait_for_load_state("networkidle")
        require(
            not failures
            and {
                "/interaction.js",
                "/base.js",
                "/routes.json",
                "/main.css",
                "/font.css",
                "/sample.woff2",
            }
            <= urls,
            "runtime dependencies",
        )
        require(
            urls - {path} <= set(actual["closure"][path + "index.html"]),
            "unapproved request",
        )
        page.context.close()
    b.close()
    srv.shutdown()
print("PASS two isolated pages, dynamic import, font and route data")
