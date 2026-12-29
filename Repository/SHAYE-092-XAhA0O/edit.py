from pathlib import Path
def edit(path,*pairs):
 p=Path(path)
 text=p.read_text()
 for old,new in pairs:
  assert old in text,(path,old)
  text=text.replace(old,new)
 p.write_text(text)
for p in ['scripts/synthetic10.py','scripts/evidence10.py','scripts/snapshot.py','tests/quality08.py','package.json']:
 edit(p,('0.9.1','0.9.2'))
for p in ('scripts/synthetic10.py','scripts/evidence10.py'):
 edit(p,('projection-oda03.json','projection-oda04.json'))
p=Path('package-lock.json')
p.write_text(p.read_text().replace('"version": "0.9.1"','"version": "0.9.2"',2))
edit('scripts/release.mjs',
 ('  if (args.length === 1 && args[0] === "--synthetic") release("SYNTHETIC_ONLY");','''  if (args.length === 1 && args[0] === "--synthetic") release("SYNTHETIC_ONLY");
  if (args.length === 1 && args[0] === "--private-static") release("PRIVATE_STATIC");'''))
edit('scripts/release_e.py',
 ('"""Local static release adapter. The only runnable profile is the pinned test fixture."""','"""Local E distribution. Neither profile grants publication rights."""'),
 ('    if profile != "SYNTHETIC_ONLY":','    if profile not in ("SYNTHETIC_ONLY", "PRIVATE_STATIC"):'),
 ('    site = build()','''    if profile == "PRIVATE_STATIC":
        from private_static import build_private
        site = build_private()
        print(site)
        return 0
    site = build()'''))
edit('scripts/snapshot.mjs',
 ('import {portfolioSections,link}', 'import {SECTIONS,portfolioSections,link}'),
 ('const {catalog,content,paths}=JSON.parse(readFileSync(0,"utf8"));','''const {catalog,content,paths,privateStatic=false}=JSON.parse(readFileSync(0,"utf8"));
// The local copy may retain the private curation, but never the internal routes.
const sections=privateStatic ? SECTIONS : portfolioSections(content.profile.name);'''),
 ('sections:portfolioSections(content.profile.name)','sections'),
 ('const {db,site}=data;', '''const {db,site}=data;
if(privateStatic && (paths.some(path=>/^\\/(?:lab|system|studio|variants)\\//.test(path)) ||
  data.routes.filter(r=>!["lab","system"].includes(r.slug.split("/")[0])).length!==paths.length))
  throw Error("Incomplete private portfolio");'''),
 ('  if(!softwareReady(p)||!p.screenshots.some(s=>s.commit===p.head && s.sha256===db.media[db.shots[p.id]]?.sha256))','  if(!privateStatic && (!softwareReady(p)||!p.screenshots.some(s=>s.commit===p.head && s.sha256===db.media[db.shots[p.id]]?.sha256)))'),
 ('  delete p.marketing.linkEvidence;', '  if(p.marketing)delete p.marketing.linkEvidence;'),
 (' if(m.rights==="restricted")throw Error("Restricted asset");',' if(m.rights==="restricted" || m.usages?.some(u=>u.rights==="restricted"))throw Error("Restricted asset");'))
edit('scripts/snapshot.py',
 ('def plan(catalog, content, paths, assets, downloads=()):','def plan(catalog, content, paths, assets, downloads=(), *, private_static=False):'),
 ('    result = subprocess.run(["node",','''    if private_static:
        need(not downloads, "private downloads")
        request["privateStatic"] = True
    result = subprocess.run(["node",'''),
 ('    files["src/render.ts"] = ("export const projection = "+json.dumps(dict(PROFILE,files=links))+";").encode()', '''    profile = dict(PROFILE, files=links)
    if private_static:
        profile = dict(distribution=True, privateStatic=True, origin="https://preview.invalid",
                       legal=dict(imprint="", privacy=""), files=[])
    files["src/render.ts"] = ("export const projection = "+json.dumps(profile)+";").encode()'''),
 ('    walk([],dict(model=data,downloads=links,legal=PROFILE["legal"]))','    walk([],dict(model=data,downloads=links,legal=profile["legal"]))'),
 ('    work=Path(tempfile.mkdtemp(dir=ROOT/".local",prefix="snapshot-"))','''    return render_pair(files, manifest)


def render_pair(files, manifest, *, private_static=False):
    """Render only an already selected and verified snapshot. Keep each run isolated."""
    need({k:digest(v) for k,v in files.items()}==manifest["inputs"],"snapshot inputs")
    work=Path(tempfile.mkdtemp(dir=ROOT/".local",prefix="private-E-" if private_static else "snapshot-"))'''),
 ('        site=render(files,work/name)\n        result=graph(site,set(manifest["routes"]))','''        site=render(files,work/name,private_static=private_static)
        result=graph(site,set(manifest["routes"]),private_static=private_static)
        for key,value in files.items():
            if key.startswith("public/"):
                need(result["outputs"].get(key[7:]) == digest(value), "asset drift "+key)'''))
edit('src/pages/[...slug].astro',
 ('const portrait = slug === "about" && !projection.distribution ?', '''const privateStatic = "privateStatic" in projection && projection.privateStatic === true;
const portrait = slug === "about" && (!projection.distribution || privateStatic) ?'''),
 ('<HomeView distribution={projection.distribution} />','<HomeView distribution={projection.distribution} privateStatic={privateStatic} />'),
 ('slug === "recht" && projection.distribution &&','slug === "recht" && projection.distribution && !privateStatic &&'),
 ('slug === "recht" && !projection.distribution &&','slug === "recht" && (!projection.distribution || privateStatic) &&'))
edit('src/components/HomeView.astro',
 ('const { distribution = false } = Astro.props;', 'const { distribution = false, privateStatic = false } = Astro.props;'),
 ('{distribution ? profile.positioning :', '{distribution && !privateStatic ? profile.positioning :'),
 ('{distribution ? "Fotografie" : "Profil"}','{distribution && !privateStatic ? "Fotografie" : "Profil"}'),
 ('{distribution ? <a href="/fotografie/">','{distribution && !privateStatic ? <a href="/fotografie/">'))
edit('variants/build.py',
 ('def compose_distribution(site):','def compose_distribution(site, *, private_static=False):'),
 ('        compose(doc, "E", distribution=True)\n        path.write_text(str(doc), encoding="utf-8")','''        compose(doc, "E", distribution=True)
        if private_static:
            doc.html["data-scope"] = "private-static"
            doc.head.append(doc.new_tag("meta", attrs={"name": "robots", "content": "noindex,nofollow"}))
            doc.footer.select_one("span").string = "SHAYE · Privat · HOLD"
            if path == site / "index.html":
                write_error(doc, site / "404.html")
        path.write_text(str(doc), encoding="utf-8")


def write_error(homepage, target):
    page = deepcopy(homepage)
    page.title.string = "404 — SHAYE"
    page.body["data-page"] = "error"
    page.main.clear()
    block = element(page, "section", "intro")
    block.extend([element(page,"h1","","404"), element(page,"p","","Diese Seite wurde nicht gefunden."),
                  element(page,"a","action","Zur Startseite →",href="/")])
    page.main.append(block)
    target.write_text(str(page), encoding="utf-8")'''),
 ('                page.title.string = "404 — SHAYE"\n                page.body["data-page"] = "error"\n                page.main.clear()\n                block = element(page, "section", "intro")\n                block.extend([element(page,"h1","","404"),element(page,"p","","Diese Seite wurde nicht gefunden."),element(page,"a","action","Zur Startseite →",href="/")])\n                page.main.append(block)\n                (dest.parent/"404.html").write_text(str(page))','                write_error(page, dest.parent/"404.html")'))
edit('scripts/synthetic10.py',
 ('def render(files, dest):','def render(files, dest, *, private_static=False):'),
 ('    compose_distribution(site)','    compose_distribution(site, private_static=private_static)'),
 ('def graph(site, routes=ROUTES):','def graph(site, routes=ROUTES, *, private_static=False):'),
 ('    need(set(html.values())=={k for k in raw if k.endswith(".html")},"route output")','''    origin = "https://preview.invalid" if private_static else ORIGIN
    expected = set(html.values()) | ({"404.html"} if private_static else set())
    need(expected=={k for k in raw if k.endswith(".html")},"route output")'''),
 ('    verify_targets(docs, ORIGIN)','''    if private_static:
        docs["/404.html"] = BeautifulSoup(raw["404.html"], "html.parser")
        need(docs["/404.html"].select_one("main h1").text == "404", "error page")
    verify_targets(docs, origin)'''),
 ('    for route,key in sorted(html.items()):\n        text=raw[key].decode()\n        soup=docs[route]','''    for route,soup in sorted(docs.items()):
        text=raw[html.get(route,"404.html")].decode()
        if private_static:
            need(soup.html.get("data-scope")=="private-static" and
                 soup.select_one('meta[name=robots][content="noindex,nofollow"]') and
                 "HOLD" in soup.footer.text, "private scope")
        else:
            need(not soup.html.has_attr("data-scope") and not soup.select_one("meta[name=robots]"), "scope")'''),
 ('==ORIGIN+route','==origin+("/" if route == "/404.html" else route)'),
 ('        need(not any(s in text for s in ("preview.invalid","Private Vorschau","/system/","/studio/","Home-Studien","Tim von Trostorff","/lab/","/variants/","/audit/","/review/")), "internal link "+route)','''        forbidden = ("Private Vorschau","/system/","/studio/","Home-Studien","/lab/","/variants/","/audit/","/review/")
        if not private_static:
            forbidden += ("preview.invalid","Tim von Trostorff")
        need(not any(s in text for s in forbidden), "internal link "+route)'''),
 ('                    if url.startswith("https://github.com/n05a-design/glide-to-do") and tag.name=="a":continue','''                    if tag.name=="a" and private_static and re.fullmatch(
                            r"https://github.com/n05a-design/[a-z0-9-]+(?:/[a-zA-Z0-9._/-]+|#readme)?",url):
                        continue
                    if url.startswith("https://github.com/n05a-design/glide-to-do") and tag.name=="a":continue'''),
 ('url.removeprefix(ORIGIN)','url.removeprefix(origin)'),
 ('{ORIGIN+r for r in routes}', '{origin+r for r in routes}'))
