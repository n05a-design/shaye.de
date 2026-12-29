"""Synthetic release. No private catalog, environment, public directory or dist."""

import base64, hashlib, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
import struct
import zlib
from bs4 import BeautifulSoup

HEADER = bytes.fromhex("1f8b08000000000002ff")
PROFILE = "gzip-v1/deflate-9/mtime-0/os-255/zlib-" + zlib.ZLIB_RUNTIME_VERSION


def transport_gzip(data: bytes) -> bytes:
    codec = zlib.compressobj(9, zlib.DEFLATED, -15, 8, zlib.Z_DEFAULT_STRATEGY)
    payload = codec.compress(data) + codec.flush()
    trailer = struct.pack("<II", zlib.crc32(data), len(data) & 0xffffffff)
    return HEADER + payload + trailer


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://portfolio.invalid"
ROUTES = {
    "": "Formen",
    "studie": "Bewegung",
    "galerie": "Galerie",
    "journal": "Journal",
    "schrift": "Schrift",
}
ASSETS = {
    "sample.woff2": "3ea0992915af6235549b4404b17ff59c194e1b7c9354e71f6b780784b40ecf63",
    "blue.webp": "1ccb3169dca95c55502a9fee9ceec76787cffab5b22a3f78da49b0b51dfabe0e",
    "clip.webm": "5421191754e8634f613d229b7c00a5cc61f29f3210e34209a980f693e41be7eb",
    "wide.webp": "f217f986b44118e3f3e93217bb4401876b4604e396e584d8178af5c1287a58e0",
}
PATHS = ["/" + (s + "/" if s else "") for s in ROUTES]


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def safe(p):
    need(p.is_file() and not p.is_symlink() and p.stat().st_nlink == 1, str(p))
    return p.read_bytes()


def render(work):
    work.mkdir()
    src = work / "src"
    public = work / "public"
    public.mkdir()
    inputs = json.loads(safe(ROOT / "tests/synthetic07.json"))
    need(
        set(inputs["assets"]) == {"/" + k for k in ASSETS}
        and inputs["routes"] == {"/": "Formen", "/studie/": "Bewegung"},
        "projection",
    )
    for k, h in ASSETS.items():
        b = base64.b64decode(inputs["assets"]["/" + k], validate=True)
        need(digest(b) == h, k)
        (public / k).write_bytes(b)
    (public / "sitemap.xml").write_text(
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join("<url><loc>" + ORIGIN + p + "</loc></url>" for p in PATHS)
        + "</urlset>"
    )
    (public / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + ORIGIN + "/sitemap.xml\n", newline="\n"
    )
    shared = (
        ["layouts/BaseLayout.astro", "client.ts"]
        + [
            "components/" + c + ".astro"
            for c in "Header Footer Case JournalPostView Media Tester Gallery".split()
        ]
        + ["styles/" + s + ".css" for s in ["system", "identity", "direction"]]
    )
    files = {"src/" + s: "src/" + s for s in shared}
    for k, v in [
        ("page.astro", "src/pages/[...slug].astro"),
        ("catalog.ts", "src/catalog.ts"),
        ("config.mjs", "astro.config.mjs"),
    ]:
        files["scripts/profile08/" + k] = v
    approved = {
        line.split()[1]: line.split()[0]
        for line in (ROOT / "tests/inputs08.sha256").read_text().splitlines()
    }
    need(set(files) == set(approved), "renderer scope")
    for key, dst in files.items():
        p = work / dst
        p.parent.mkdir(parents=True, exist_ok=True)
        data = safe(ROOT / key)
        need(digest(data) == approved[key], key)
        p.write_bytes(data)
    (src / "projection.json").write_text(
        json.dumps([dict(slug=s, title=t) for s, t in ROUTES.items()])
    )
    (work / "package.json").write_text(
        json.dumps(dict(type="module", version="0.9.0", private=True))
    )
    subprocess.run(
        ["node", str(ROOT / "node_modules/astro/bin/astro.mjs"), "build"],
        cwd=work,
        env={**{k:os.environ[k] for k in ("PATH","SYSTEMROOT","TEMP","TMP") if k in os.environ}, "HOME":str(work), "ASTRO_TELEMETRY_DISABLED":"1"},
        check=True,
    )
    return work / "dist"


JS = "_astro/BaseLayout.astro_astro_type_script_index_0_lang.BtoLEB-W.js"
CSS = "_astro/_..Beozs7Xs.css"
# Reviewed pins for this toolchain, never refreshed by the build.
PIN = {
    **ASSETS,
    JS: "442436e9538c9d1d44139b9e09f1d736a0f2d0768a3d8a3746c6209b52730f21",
    CSS: "b3b95909e903e707026bc80683c38fe799e58f30b5d8257300e0945fa4841457",
    "robots.txt": "848a24191dd0f06106afe348131413ff182dfe64052acfcc53db97b7028d5646",
    "sitemap.xml": "fc44dd8985488cbc919d1d4989ea6b6e1e0f12839d82149cd13bab937d246946",
    "index.html": "77483b845ad82df77cf204085370f7899fc75642d824140c28c55b06d31ba9f7",
    "galerie/index.html": "27101b7a3fac330c115a99dd1230380eb27f745583d9557e81421a07acc36f5a",
    "journal/index.html": "a4e153a5427f42a617944005e989913f1083598cdb55d9562779d966eb9364a8",
    "schrift/index.html": "b74aca00c63258b7e258e2fe9a9adb45089d66143380626ff2e485f6dd56289c",
    "studie/index.html": "416cedcf6effe7da09f218406ba67b7fc46ae23b8b74f86550dc986512f1ea3d",
}


def verify(site):
    need(site.is_dir() and not site.is_symlink(), "root")
    nodes = {}
    for p in sorted(site.rglob("*")):
        name = p.relative_to(site).as_posix()
        need(not p.is_symlink(), name)
        if p.is_dir():
            need(any(k.startswith(name + "/") for k in PIN), name)
            continue
        nodes[name] = digest(safe(p))
    need(
        nodes == PIN,
        "unexpected bytes or paths " + str(set(nodes.items()) ^ set(PIN.items())),
    )
    edges = []
    closure = {}
    for path in PATHS:
        doc = BeautifulSoup(
            (site / (path[1:] + "index.html")).read_bytes(),
            "html.parser",
            from_encoding="utf-8",
        )
        need(
            doc.title.text == ROUTES[path.strip("/")] + " — SHAYE"
            and doc.footer.span.text == "SHAYE",
            "identity",
        )
        need(
            doc.select_one("link[rel=canonical]")["href"]
            == doc.select_one('[property="og:url"]')["content"]
            == ORIGIN + path,
            "meta",
        )
        need([a["href"] for a in doc.select("header nav a")] == PATHS, "navigation")
        need(
            not doc.select(
                'svg,base,iframe,object,script[type="application/json"],meta[name=robots]'
            ),
            "unsupported",
        )
        for tag in doc.select("[data-axes],[data-axis-labels]"):
            need(
                all(
                    json.loads(tag[k]) == {} for k in ("data-axes", "data-axis-labels")
                ),
                "axes",
            )
        refs = []
        for t in doc.find_all(True):
            for attr in ("src", "href", "poster", "srcset", "action", "style"):
                if not t.has_attr(attr):
                    continue
                value = t[attr]
                if attr == "style":
                    need("url" not in value.lower(), "style")
                    continue
                if value == "data:," and t.name == "link":
                    continue
                if value.startswith("#"):
                    need(doc.find(id=value[1:]), "fragment")
                    edges.append([path, "fragment", value])
                    continue
                if value in PATHS or value == ORIGIN + path:
                    edges.append(
                        [
                            path,
                            "navigation" if t.name == "a" else "canonical",
                            value.removeprefix(ORIGIN),
                        ]
                    )
                    continue
                for target in (
                    [s.split()[0] for s in value.split(",")]
                    if attr == "srcset"
                    else [value]
                ):
                    refs.append((t.name + "." + attr, target))
        edges.append([path, "og:url", path])
        for style in doc.select("style"):
            for url in re.findall(r"url\(([^)]+)\)", style.text):
                refs.append(("font", url))
        expected = [("link.href", "/" + CSS), ("script.src", "/" + JS)]
        image = [
            ("img.src", "/wide.webp"),
            ("img.srcset", "/blue.webp"),
            ("img.srcset", "/wide.webp"),
        ]
        if path in ["/journal/", "/galerie/", "/studie/"]:
            expected += image + [("a.href", "/wide.webp")]
        if path == "/studie/":
            expected += image + [
                ("video.poster", "/blue.webp"),
                ("video.src", "/clip.webm"),
            ]
        if path == "/schrift/":
            expected.append(("font", "/sample.woff2"))
        need(sorted(refs) == sorted(expected), path + str(refs))
        edges.extend([path, role, u] for role, u in refs)
        closure[path] = sorted({target for _, target in refs})
    need(not re.search(r"url\(|@import", (site / CSS).read_text()), "CSS")
    need(
        not re.search(
            r"\b(import|fetch|WebSocket|XMLHttpRequest)\b", (site / JS).read_text()
        ),
        "JS",
    )
    for p in PATHS:
        edges.append(["/sitemap.xml", "loc", p])
    edges.append(["/robots.txt", "sitemap", "/sitemap.xml"])
    return dict(
        profile="SYNTHETIC_ONLY",
        files=nodes,
        edges=edges,
        closure=closure,
        fields=ROUTES,
        assets=ASSETS,
    )


def build():
    (ROOT / ".local").mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=ROOT / ".local", prefix="astro08-"))
    results = []
    for k in ["a", "b"]:
        site = render(work / k)
        graph = verify(site)
        chunks = json.loads((site.parent / "chunks.json").read_text())
        need(chunks == [dict(fileName=JS, imports=[], dynamicImports=[])], "vite")
        results.append(dict(graph, chunks=chunks))
    need(results[0] == results[1], "rebuild")
    (work / "manifest.json").write_text(json.dumps(results[0], indent=2))
    return site, results[0]


if __name__ == "__main__":
    print(build()[0])
