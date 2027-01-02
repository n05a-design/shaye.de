"""Loopback qualification of the closed Astro release. No remote adapter."""

import sys, tempfile, shutil, secrets, gzip, os, re, threading, json, base64, hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.client import HTTPConnection
from pathlib import Path
from playwright.sync_api import sync_playwright, Error

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from public08 import transport_gzip, PROFILE, build, verify, PIN, ROOT, PATHS, need, JS, CSS, safe, digest
from bs4 import BeautifulSoup

report = {"playback": {}, "gzipProfile": PROFILE, "denied": [], "browser": []}


def deny(label, fn):
    try:
        fn()
    except (ValueError, ConnectionError):
        report["denied"].append(label)
        return
    raise RuntimeError(label)


def mutations():
    for name in [
        "private.txt",
        "SYSTEM/index.html",
        "Index.html",
        "é.txt",
        "é.txt",
        "symlink",
        "hardlink",
        "missing",
        "font",
        "video",
        "home",
        "search",
        "footer",
        "css",
        "chunk",
        "foreign",
        "fragment",
        "query",
        "encoded",
        "sitemap",
    ]:
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / "site"
            shutil.copytree(site, path)
            target = path / "index.html"
            if name == "symlink":
                (path / "link").symlink_to(target)
            elif name == "hardlink":
                os.link(target, path / "alias")
            elif name == "missing":
                (path / CSS).unlink()
            elif name in ["video", "font", "css", "chunk", "sitemap"]:
                f = (
                    path
                    / dict(
                        video="clip.webm",
                        font="sample.woff2",
                        css=CSS,
                        chunk=JS,
                        sitemap="sitemap.xml",
                    )[name]
                )
                f.write_bytes(f.read_bytes() + b'import("/private")')
            elif name in ["home", "footer", "foreign", "fragment", "query", "encoded"]:
                target.write_text(
                    target.read_text()
                    + '<a href="'
                    + dict(
                        home="/private/",
                        footer="/studio/",
                        foreign="https://other.invalid/",
                        fragment="#no",
                        query="/?secret",
                        encoded="/%2f",
                    )[name]
                    + '">X</a>'
                )
            else:
                (path / name).parent.mkdir(exist_ok=True)
                (path / name).write_text("private")
            deny(name, lambda *, path=path: verify(path))


def rollout(root):
    # The only target is created inside a fresh temporary directory.
    slots = root / "versions"
    slots.mkdir()
    live = root / "active"
    sentinel = root / "unmanaged"
    sentinel.write_text("leave")

    previous = b"User-agent: *\nDisallow: /\n"

    def validate(directory, name):
        if name == "B":
            verify(directory)
            return
        need(
            not directory.is_symlink()
            and not any(p.is_symlink() for p in directory.rglob("*")),
            "previous links",
        )
        expected = {**PIN, "robots.txt": digest(previous)}
        need(
            {
                p.relative_to(directory).as_posix(): digest(safe(p))
                for p in directory.rglob("*")
                if p.is_file()
            }
            == expected,
            "previous release",
        )

    def preview(src, dst):
        need(
            dst.parent == slots
            and dst.name in ("A", "B")
            and not dst.exists()
            and not dst.is_symlink()
            and not slots.is_symlink(),
            "root",
        )
        verify(src)
        return [
            k for k in PIN if not live.exists() or safe(active() / k) != safe(src / k)
        ]

    def active():
        return slots / live.read_text()

    def switch(name, maintenance=False):
        need(name in ["A", "B"], "release")
        validate(slots / name, name)
        if maintenance:
            live.write_text("maintenance")
            need(read("index.html") is None, "fail closed")
            live.write_text(name)
        else:
            (root / "next").write_text(name)
            os.replace(root / "next", live)

    def read(key):
        if live.read_text() not in ("A", "B"):
            return None
        return safe(active() / key)

    def install(name, fault=None):
        dst = slots / name
        preview(site, dst)
        tmp = Path(tempfile.mkdtemp(dir=slots))
        for i, key in enumerate(PIN):
            out = tmp / key
            out.parent.mkdir(exist_ok=True)
            out.write_bytes(
                previous if name == "A" and key == "robots.txt" else safe(site / key)
            )
            if i == 2 and fault == "connection":
                raise ConnectionError()
            if i == 3 and fault == "partial":
                break
        if fault == "manifest":
            (tmp / "robots.txt").write_text("invalid")
        validate(tmp, name)
        tmp.rename(dst)

    initial = preview(site, slots / "A")
    install("A")
    switch("A")
    backup = root / "backup"
    shutil.copytree(active(), backup)
    validate(backup, "A")
    deny("traversal", lambda: preview(site, slots / ".." / "A"))
    deny("wrong-root", lambda: preview(site, root / "B"))
    deny("overwrite", lambda: install("A"))
    for f in ("connection", "partial", "manifest"):
        deny(f, lambda *, f=f: install("B", f))
        need(active() == slots / "A" and not (slots / "B").exists(), "active changed")
    delta = preview(site, slots / "B")
    install("B")
    switch("B")
    need(active() == slots / "B", "activation")
    switch("A")
    need(active() == slots / "A", "rollback")
    switch("B", True)
    switch("A", True)
    shutil.copytree(backup, root / "restore")
    validate(root / "restore", "A")
    need(sentinel.read_text() == "leave" and active() == slots / "A", "restore")
    report["plan"] = dict(
        version=1,
        allow=initial,
        diff=delta,
        slots=["A", "B", "A"],
        samePayload=False,
        maintenance=True,
        restore=True,
    )
    need(delta == ["robots.txt"] and read("robots.txt") == previous, "rollback bytes")
    return slots / "B"


def serve(folder):
    token = secrets.token_urlsafe(32)
    inline = BeautifulSoup((folder / "index.html").read_text(), "html.parser").select(
        "script:not([src])"
    )
    hashes = " ".join(
        "'sha256-"
        + base64.b64encode(hashlib.sha256(t.text.encode()).digest()).decode()
        + "'"
        for t in inline
    )

    requests = set()
    transfers = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            if self.headers.get("Host") != host or not secrets.compare_digest(
                self.headers.get(
                    "X-Review", self.headers.get("Cookie", "").removeprefix("review=")
                ),
                token,
            ):
                return self.send_error(403)
            if (
                self.path
                not in PATHS + ["/" + k for k in PIN if not k.endswith(".html")]
                or self.path == "/sitemap.xml"
            ):
                return self.send_error(404)
            requests.add(self.path)
            key = self.path[1:] + ("index.html" if self.path in PATHS else "")
            body = safe(folder / key)
            need(digest(body) == PIN[key], "drift")
            kind = key.split(".")[-1]
            if key == "robots.txt":
                body = b"User-agent: *\nDisallow: /\n"
            if kind == "html":
                body = body.replace(
                    b"https://portfolio.invalid", b"https://stage.invalid"
                )
            typ = dict(
                html="text/html",
                css="text/css",
                js="text/javascript",
                woff2="font/woff2",
                webm="video/webm",
                webp="image/webp",
                txt="text/plain",
            )[kind]
            encoding = "identity"
            if "Range" in self.headers:
                m = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers["Range"])
                if not m or int(m[1]) >= len(body):
                    return self.send_error(416)
                first = int(m[1])
                last = min(len(body) - 1, int(m[2] or len(body) - 1))
                if first > last:
                    return self.send_error(416)
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {first}-{last}/{len(body)}")
                body = body[first : last + 1]
            else:
                self.send_response(200)
                if typ.startswith("text/") and "gzip" in self.headers.get(
                    "Accept-Encoding", ""
                ):
                    encoding = "gzip"
                    body = transport_gzip(body)
                    self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Cache-Control", "private, no-store")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                f"default-src 'self'; script-src 'self' {hashes}; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
            )
            transfers.append(
                dict(
                    path=self.path,
                    status=206 if "Range" in self.headers else 200,
                    range=self.headers.get("Range"),
                    size=len(body),
                    responseHash=digest(body),
                    encoding=encoding,
                    cache="private, no-store",
                    sourceHash=PIN[key],
                )
            )
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        host = "127.0.0.1:" + str(server.server_port)
        origin = "http://" + host
        threading.Thread(target=server.serve_forever, daemon=True).start()

        def get(path, status=200, **headers):
            c = HTTPConnection(host)
            c.request("GET", path, headers={"X-Review": token, **headers})
            r = c.getresponse()
            data = r.read()
            c.close()
            need(r.status == status, path)
            return r, data

        get("/", 403, **{"X-Review": ""})
        get("/", 403, Host="other.invalid")
        for path in [
            "/studio/",
            "/sitemap.xml",
            "/search.json",
            "/%2e%2e/",
            "/?x",
            "/Journal/",
        ]:
            get(path, 404)
        r, data = get("/clip.webm", 206, Range="bytes=0-7")
        need(
            r.getheader("Content-Type") == "video/webm"
            and data == safe(site / "clip.webm")[:8],
            "range",
        )
        get("/clip.webm", 416, Range="bytes=7-1")
        r, data = get("/", **{"Accept-Encoding": "gzip"})
        need(
            b"stage.invalid" in gzip.decompress(data)
            and "noindex" in r.getheader("X-Robots-Tag")
            and "no-store" in r.getheader("Cache-Control"),
            "stage",
        )
        need(
            get("/sample.woff2")[0].getheader("Content-Type") == "font/woff2"
            and b"Disallow: /" in get("/robots.txt")[1],
            "headers",
        )
        report["http"] = dict(
            access=403, range=206, invalidRange=416, headers=dict(r.getheaders())
        )
        report["responsive"] = []
        with sync_playwright() as pw:
            for engine in ("chromium", "firefox", "webkit"):
                browser = getattr(pw, engine).launch()
                for path in PATHS:
                    page = browser.new_page(service_workers="block")
                    page.set_default_timeout(5000)
                    seen = set()
                    bad = []

                    def intercept(route, *, bad=bad, path=path, seen=seen):
                        url = route.request.url
                        key = url.removeprefix(origin)
                        if key not in [path] + graph["closure"][path]:
                            bad.append(url)
                            route.abort()
                            return
                        seen.add(key)
                        route.continue_(
                            headers={**route.request.headers, "X-Review": token}
                        )

                    requests.clear()
                    transfers.clear()
                    blobs = []

                    def observe(req, *, bad=bad, blobs=blobs, path=path):
                        if (
                            req.url.startswith("blob:" + origin + "/")
                            and path == "/studie/"
                        ):
                            blobs.append(req.resource_type)
                        elif not req.url.startswith(origin + "/") or req.url[
                            len(origin) :
                        ] not in {path, *graph["closure"][path]}:
                            bad.append(req.url)

                    if engine == "webkit":
                        page.context.add_cookies(
                            [
                                dict(
                                    url=origin,
                                    name="review",
                                    value=token,
                                    httpOnly=True,
                                    sameSite="Strict",
                                )
                            ]
                        )
                        page.on("request", observe)
                    else:
                        page.route("**/*", intercept)
                    page.on("pageerror", lambda e, *, bad=bad: bad.append(str(e)))
                    page.on(
                        "response",
                        lambda r, *, bad=bad: bad.append(r.status) if r.status >= 400 else None,
                    )
                    page.goto(origin + path)
                    page.click("#theme")
                    if path in ["/galerie/", "/journal/", "/studie/"]:
                        if path == "/journal/":
                            page.click(".reading a")
                        page.click(".gallery a")
                        page.wait_for_selector("dialog[open]")
                        page.keyboard.press("Escape")
                    if path == "/schrift/":
                        page.fill("textarea", "Test")
                        page.press("[name=size]", "ArrowRight")
                        need(
                            page.locator("textarea").evaluate("e=>e.style.fontSize")
                            == "73px",
                            "tester",
                        )
                        page.evaluate(
                            "document.fonts.load('16px Probe').then(f=>f.length)"
                        )
                    playable = path == "/studie/" and page.evaluate("!!document.createElement('video').canPlayType('video/webm; codecs=\"vp8\"')")
                    if path == "/studie/":
                        if playable:
                            try:
                                page.evaluate("(()=>{const v=document.querySelector('video');v.preload='auto';v.load();return v.play()})()")
                            except Error as exc:
                                if "NotSupportedError" not in str(exc):
                                    raise
                                playable = False
                        report["playback"][engine] = "PASS" if playable else "BLOCKED"
                        if not playable:
                            print("BLOCKED WebM playback", engine, flush=True)
                            page.evaluate("fetch('/clip.webm').then(r=>r.arrayBuffer())")
                    page.wait_for_load_state("networkidle")
                    seen.update(requests)
                    if path == "/studie/" and playable:
                        need(
                            page.locator("video").evaluate(
                                "v=>v.currentSrc===location.origin+'/clip.webm' && v.videoWidth>0 && v.duration>0"
                            ),
                            "media origin",
                        )
                        need(
                            any(
                                r["path"] == "/clip.webm" and r["size"] > 0
                                for r in transfers
                            ),
                            "no video bytes",
                        )
                    need(
                        {r["path"] for r in transfers} == requests,
                        "unverified transfer",
                    )
                    need(seen <= {path, *graph["closure"][path]}, str(seen))
                    required = {path, "/" + JS, "/" + CSS}
                    if path == "/schrift/":
                        required.add("/sample.woff2")
                    if path == "/studie/":
                        required.add("/clip.webm")
                    if path in ["/studie/", "/journal/", "/galerie/"]:
                        required.add("/wide.webp")
                    need(
                        not bad and required <= requests, str((engine, path, bad, seen))
                    )
                    report["browser"].append(
                        dict(
                            engine=engine,
                            path=path,
                            requests=sorted(requests),
                            transfers=list(transfers),
                            internalBlobs=blobs,
                            unseen=sorted(set(graph["closure"][path]) - seen),
                        )
                    )
                    page.close()
                for path in ["/galerie/", "/journal/"]:
                    for dpr in [1, 2]:
                        requests.clear()
                        transfers.clear()
                        page = browser.new_page(
                            viewport=dict(width=360, height=800),
                            device_scale_factor=dpr,
                            service_workers="block",
                        )
                        page.context.add_cookies(
                            [
                                dict(
                                    url=origin,
                                    name="review",
                                    value=token,
                                    httpOnly=True,
                                    sameSite="Strict",
                                )
                            ]
                        )
                        failures = []
                        page.on(
                            "request",
                            lambda r, *, failures=failures: (
                                failures.append(r.url)
                                if not r.url.startswith(origin + "/")
                                else None
                            ),
                        )
                        page.on(
                            "response",
                            lambda r, *, failures=failures: (
                                failures.append(r.status) if r.status >= 400 else None
                            ),
                        )
                        page.goto(origin + path, wait_until="networkidle")
                        img = page.locator(".gallery img").first
                        img.scroll_into_view_if_needed()
                        info = img.evaluate(
                            "async e=>{await e.decode();return [new URL(e.currentSrc).pathname,e.naturalWidth,devicePixelRatio]}"
                        )
                        need(
                            not failures
                            and info[2] == dpr
                            and set(requests) <= {path, *graph["closure"][path]},
                            "DPR boundary",
                        )
                        report["responsive"].append(
                            dict(
                                engine=engine,
                                path=path,
                                dpr=dpr,
                                width=360,
                                selected=info[0],
                                pixels=info[1],
                                transfers=list(transfers),
                            )
                        )
                        page.close()
                browser.close()
        server.shutdown()


site, graph = build()
mutations()
with tempfile.TemporaryDirectory() as tmp:
    serve(rollout(Path(tmp)))
report["graph"] = graph
out = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT / ".local"
(out / "distribution08.json").write_text(json.dumps(report, indent=2))
(out / "qualified08").write_text(str(site))
need(set(report["playback"].values()) == {"PASS"}, "transport only, missing WebM playback")
print("PASS", len(report["browser"]), len(report["denied"]), len(graph["edges"]))
