"""Finite synthetic distribution profile. No general JS, CSS or user supplied templates."""

import base64, hashlib, json, re, tempfile
from pathlib import Path
from xml.etree import ElementTree
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://portfolio.invalid"
INPUT = ROOT / "tests/synthetic07.json"
POLICY = ROOT / "tests/approval07.json"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def render():
    spec = json.loads(INPUT.read_bytes())
    routes = spec["routes"]
    require(
        list(routes) == ["/", "/studie/"]
        and all(re.fullmatch("[A-Za-z]+", t) for t in routes.values()),
        "route model",
    )
    require(
        set(spec["assets"])
        == {"/sample.woff2", "/blue.webp", "/wide.webp", "/clip.webm"},
        "assets",
    )
    output = {k: base64.b64decode(v, validate=True) for k, v in spec["assets"].items()}

    def emit(key, value):
        output[key] = value.encode()

    emit(
        "/main.css", '@import url("/font.css");body{background-image:url("/mark.svg")}'
    )
    emit(
        "/font.css",
        '@font-face{font-family:Sample;src:url("/sample.woff2")}h1{font-family:Sample}',
    )
    emit(
        "/mark.svg",
        '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48"><image href="/blue.webp" width="48" height="48"/></svg>',
    )
    emit("/main.js", 'import "/base.js";import("/interaction.js");')
    emit(
        "/base.js",
        'fetch("/routes.json").then(r=>r.json()).then(data=>document.body.dataset.count=data.length);',
    )
    emit("/interaction.js", 'document.body.dataset.ready="yes";')
    emit(
        "/routes.json", json.dumps([{"url": u, "title": t} for u, t in routes.items()])
    )
    emit(
        "/robots.txt",
        "User-agent: *\nDisallow: /\nSitemap: " + ORIGIN + "/sitemap.xml\n",
    )
    emit(
        "/sitemap.xml",
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join("<url><loc>" + ORIGIN + u + "</loc></url>" for u in routes)
        + "</urlset>",
    )
    nav = "".join(f'<a href="{u}">{t}</a>' for u, t in routes.items())
    for route, title in routes.items():
        media = (
            '<video controls poster="/blue.webp" src="/clip.webm"></video>'
            if route != "/"
            else '<img src="/blue.webp" srcset="/blue.webp 480w, /wide.webp 960w" alt="Farbfläche">'
        )
        emit(
            route + "index.html",
            f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><title>{title} · Test</title>
<meta name="description" content="Synthetische Studie · {title}"><meta name="robots" content="noindex,nofollow">
<link rel="canonical" href="{ORIGIN}{route}"><meta property="og:url" content="{ORIGIN}{route}">
<meta property="og:title" content="{title}"><meta property="og:description" content="Studie {title}">
<meta property="og:image" content="{ORIGIN}/blue.webp"><meta property="og:type" content="website">
<link rel="stylesheet" href="/main.css"><script type="module" src="/main.js"></script></head>
<body><header>{nav}</header><main><h1>{title}</h1>{media}</main><footer>{nav}</footer></body></html>""",
        )
    return output


def edges(path, raw):
    if path.endswith((".webp", ".woff2", ".webm")):
        return []
    text = raw.decode()
    result = []

    def add(role, url):
        if url.startswith(ORIGIN + "/"):
            url = url[len(ORIGIN) :]
        require(
            re.fullmatch(r"/(?:[a-z]+/|[a-z]+\.[a-z0-9]+)?", url),
            "noncanonical reference",
        )
        result.append([role, url + "index.html" if url.endswith("/") else url])

    if path.endswith(".html"):
        doc = BeautifulSoup(text, "html.parser")
        for el in doc.find_all():
            role = el.name
            if el.name == "a":
                role = el.parent.name
            for key in ["href", "src", "poster"]:
                if el.has_attr(key):
                    add(role + "." + key, el[key])
            if el.has_attr("srcset"):
                for candidate in el["srcset"].split(","):
                    add("srcset", candidate.strip().split()[0])
            if el.get("property") in ["og:url", "og:image"]:
                add(el["property"], el["content"])
    elif path.endswith(".css"):
        for url in re.findall(r'url\("([^"]+)"\)', text):
            add("css", url)
    elif path.endswith(".js"):
        for kind, url in re.findall(r'(import |import\(|fetch\()"([^"]+)"', text):
            add(
                {"import ": "import", "import(": "dynamic-import", "fetch(": "fetch"}[
                    kind
                ],
                url,
            )
    elif path.endswith(".svg"):
        for item in ElementTree.fromstring(text).iter():
            if "href" in item.attrib:
                add("svg", item.attrib["href"])
    elif path.endswith(".xml"):
        for loc in ElementTree.fromstring(text).findall("./{*}url/{*}loc"):
            add("loc", loc.text)
    elif path == "/routes.json":
        for row in json.loads(text):
            add("route", row["url"])
    elif path == "/robots.txt":
        add("sitemap", text.split("Sitemap: ")[1].strip())
    else:
        raise ValueError("unknown output")
    return result


def manifest(files):
    nodes = {
        p: dict(
            sha256=sha(b),
            bytes=len(b),
            source="synthetic07.json"
            if p.endswith((".webp", ".woff2", ".webm"))
            else "graph07.py",
            uses=edges(p, b),
        )
        for p, b in sorted(files.items())
    }
    roots = ["/index.html", "/studie/index.html", "/robots.txt"]
    closure = {}
    for root in roots:
        seen = set()
        todo = [root]
        while todo:
            key = todo.pop()
            require(key in nodes, "missing dependency " + key)
            if key in seen:
                continue
            seen.add(key)
            for role, target in nodes[key]["uses"]:
                require(target in nodes, "dangling " + target)
                if role not in ["header.href", "footer.href", "route", "loc", "og:url"]:
                    todo.append(target)
        closure[root] = sorted(seen)
    require(set(nodes) == set().union(*closure.values()), "unreachable output")
    return dict(
        profile="SYNTHETIC_ONLY",
        inputHash=sha(INPUT.read_bytes()),
        nodes=nodes,
        closure=closure,
    )


def verify(folder, policy):
    require(folder.is_dir() and not folder.is_symlink(), "output root")
    files = {}
    for f in folder.rglob("*"):
        require(not f.is_symlink(), "symlink")
        key = "/" + f.relative_to(folder).as_posix()
        if f.is_dir():
            require(key == "/studie", "unexpected directory")
            continue
        require(f.is_file() and f.stat().st_nlink == 1, "unsafe file")
        files[key] = f.read_bytes()
    actual = manifest(files)
    require(
        policy == json.loads(POLICY.read_bytes()) and actual == policy,
        "approval mismatch",
    )
    require(files == render(), "unsupported grammar or byte drift")
    return actual


def build():
    policy = json.loads(POLICY.read_bytes())
    require(policy.get("inputHash") == sha(INPUT.read_bytes()), "source not authorized")
    files = render()
    require(manifest(files) == policy, "unapproved build")
    parent = ROOT / ".local"
    parent.mkdir(exist_ok=True)
    require(not parent.is_symlink(), "invalid parent")
    run = Path(tempfile.mkdtemp(prefix="graph07-", dir=parent))
    folder = run / "site"
    for key, raw in files.items():
        f = folder / key[1:]
        f.parent.mkdir(exist_ok=True, parents=True)
        with f.open("xb") as h:
            h.write(raw)
    actual = verify(folder, policy)
    (run / "actual.json").write_text(json.dumps(actual, indent=2))
    return folder, actual


if __name__ == "__main__":
    folder, result = build()
    print(
        "SYNTHETIC ONLY",
        folder.name,
        len(result["nodes"]),
        "nodes",
        sum(len(n["uses"]) for n in result["nodes"].values()),
        "uses",
    )
