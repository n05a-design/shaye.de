"""Compose two private HTML studies from the guarded Astro build. One frozen asset tree shared by all three origins."""
import shutil
from pathlib import Path
from copy import deepcopy
import json
import os
import re
import hashlib
import tempfile
import sys
from bs4 import BeautifulSoup

BASE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("SHAYE_STUDIES", Path.home() / "SHAYE-Varianten"))
os.umask(0o077)


def element(d, tag, cls, text=None, **attrs):
    node = d.new_tag(tag, attrs={"class": cls, **attrs})
    if text:
        node.string = text
    return node


def home(d, editorial):
    old = d.select_one(".studies")
    name = old.h1.extract()
    opening = old.select_one(".opening")
    intro = opening.div.extract()
    hero = old.select_one(".hero").extract()
    hero.attrs.pop("id")
    caption = hero.select_one(".headline")
    caption.h2.decompose()
    caption.a.decompose()
    caption["class"] = "credit"
    manifest = old.select_one(".manifest").extract()
    manifest.attrs.pop("id")
    first = opening.a.extract() if opening.a else None
    cover = element(d, "section", "cover-page")
    if editorial:
        if name.em:
            name.em.insert_after(d.new_tag("br"))
        cover.extend([name, intro])
        # Choose a contrasting photographic plate, following the current curation.
        works = d.select(".home-selected .card")
        if first and len(works) > 1 and works[1].img:
            works[0].small.replace_with(first.span.extract())
            feature = deepcopy(works[1])
            feature["class"] = "plate"
            feature.img["sizes"] = "85vw"
            feature.img["loading"] = "eager"
            feature.img["fetchpriority"] = "high"
            cover.append(feature)
        elif first:
            cover.append(first)
        d.select_one(".photo-strip").insert_before(hero)
    else:
        # Keep the manifesto and its two paths, without repeating its headline.
        teaser = d.select_one(".type-break")
        manifest.select_one("div").append(teaser.a.extract())
        teaser.decompose()
        word = element(d, "div", "word", "SHAYE", **{"aria-hidden": "true"})
        hero.append(word)
        first_image = hero.select_one(".slide img")
        if first_image:
            first_image.attrs.update(fetchpriority="high", loading="eager", sizes="100vw")
        else:
            # Empty public curation has a text-only stage with no dead controls.
            hero.select_one(".switch").decompose()
        cover.extend([hero, name, intro])
        card = d.select_one(".home-selected .card")
        if first and card:
            card.small.replace_with(first.span.extract())
    # The system library must describe the actual study on this origin.
    for section, target in [(cover, "auftakt"), (manifest, "schrift"), (hero, "fotobuehne")]:
        section["id"] = target
        section["tabindex"] = "-1"
    old.replace_with(cover)
    d.select_one(".home-foundry").insert_before(manifest)


def asset_id(image):
    """The catalog binds each m-ID to one source hash across all renditions."""
    return Path(image["src"]).stem.rsplit("-", 1)[0]


def trim_gallery(main):
    section = main.select_one("#strecke")
    if not section:
        return
    shown = {}
    for image in main.select(".project-story img[src]"):
        shown.setdefault(asset_id(image), image)
    for figure in section.select("figure[data-asset]"):
        image = shown.get(figure["data-asset"])
        if image is not None:
            # Preserve inbound fragments at the retained image, even across pages.
            if figure.get("id"):
                image.insert_before(main.new_tag("span", attrs={
                    "id": figure["id"], "class": "plate-anchor", "tabindex": "-1"
                }))
            figure.decompose()
    remaining = section.select("figure[data-asset]")
    if remaining:
        status = section.select_one("[data-single-status]")
        if status:
            status.string = f"1 / {len(remaining)}"
        return
    target = main.select_one(".project-story .module") or main.select_one(".lead")
    if target is not None and not target.get("id"):
        target["id"] = "strecke"
        section.decompose()
    else:
        anchor = main.new_tag("span", attrs={"id": "strecke", "class": "plate-anchor", "tabindex": "-1"})
        if target is not None:
            target.insert_before(anchor)
            section.decompose()
        else:
            section.replace_with(anchor)


def compose(d, variant, *, distribution=False):
    if distribution and variant != "E":
        raise ValueError("Only E is eligible for distribution")
    editorial = variant == "D"
    if not distribution:
        d.html["data-study"] = variant
    if not editorial:
        d.html["data-design"] = "E"
    body, main = d.body, d.main
    kind = body["data-page"]
    primary = d.select_one("#primary")
    active = primary.select_one("[aria-current]")
    title = active.get_text(strip=True) if active else ("Portfolio" if kind == "home" else d.title.text.split(" — ")[0])
    if editorial:
        for i, a in enumerate(primary.select("a"), 1):
            a.insert(0, element(d, "span", "no", f"{i:02}", **{"aria-hidden": "true"}))
        rail = element(d, "div", "running")
        rail.extend([element(d, "span", "folio", title), element(d, "a", "next", "Kontakt →", href="/kontakt/")])
        main.insert(0, rail)
    else:
        # Fetch the face actually used by the wordmark before large plates.
        font = d.select_one("style")
        match = re.search(r"--rift:(f-[a-f0-9]{20}),", font.text) if font else None
        if match:
            # Scope the fallback to the actual display face, leaving other roles intact.
            if kind == "home":
                font.string = font.text + f':root{{--rift-word:{match[1]},"SHAYE Word Fallback",sans-serif}}'
            d.head.insert(0, d.new_tag("link", attrs={
                "rel": "preload", "as": "font", "type": "font/woff2",
                "href": f"/media/{match[1]}.woff2", "crossorigin": "anonymous"
            }))
        d.header.select_one("#menu").string = "Index"
        foundry = primary.select_one('a[href="/type/"]')
        if foundry:
            foundry["aria-label"] = foundry.get_text(strip=True)
            foundry.string = "N05A"
        if foundry and active == foundry:
            title = "N05A"
        d.header.select_one("#menu").insert_before(element(d, "a", "channel", title, href=active["href"] if active else "/"))
        # Shortcuts remain usable even when the full index is closed.
        d.header.select_one("#menu").insert_before(element(d, "a", "direct", "Arbeiten →", href="/work/"))
    d.footer.insert(0, element(d, "a", "signoff", "Kontakt →", href="/kontakt/"))
    d.footer.nav.append(element(d, "a", "top", "Nach oben ↑", href="#main"))
    if kind == "home":
        home(d, editorial)
    if kind in ("case", "system"):
        if kind == "case" and not editorial:
            trim_gallery(main)
        for lead in main.select(".lead"):
            label = lead.select_one(":scope > div")
            if editorial:
                lead.insert(0, label.extract())
            lead.img["sizes"] = "80vw" if editorial else "100vw"
        for i, mod in enumerate(main.select(".module"), 1):
            if mod.h2:
                mod.h2.insert(0, element(d, "span", "chapter", f"{i:02} / ", **{"aria-hidden": "true"}))
    if kind in ("series", "profile", "post") and main.select_one(".gallery figure"):
        gallery = main.select_one(".gallery")
        badge = element(d, "a", "plate-count", f"{len(gallery.select('figure')):02} Tafeln ↓", href="#strecke")
        main.select_one(".intro").append(badge)
        if not editorial and kind != "post":
            # Keep the canonical gallery with its dialog intact, use its cover as a link.
            frame = element(d, "a", "billboard", href="#tafel-1", **{"aria-label":"Zur ersten Abbildung"})
            photo = deepcopy(gallery.img)
            photo.attrs.update(loading="eager", sizes="100vw")
            frame.append(photo)
            main.select_one(".intro").insert(0, frame)
    if kind == "type":
        for a in main.select(".line"):
            a.insert(0, element(d, "span", "sample", "Ag" if editorial else "Aa", style=a.span["style"], **{"aria-hidden":"true"}))
    if kind == "family" and not editorial:
        head = main.select_one(".foundry-hero")
        head.insert(0, head.select_one(".specimen-display").extract())
    if kind in ("blog", "fotografie", "work", "home"):
        for grid in main.select(".grid"):
            for i, card in enumerate(grid.select(".card"), 1):
                card["data-number"] = f"{i:02}"
                if not editorial and kind == "blog" and card.img:
                    card.append(card.select_one(".picture").extract())
                    card.img["sizes"] = "(max-width: 720px) 25vw, 14vw"
                elif card.img:
                    card.img["sizes"] = "(max-width: 720px) 100vw, " + ("48vw" if editorial else "86vw")
    if kind == "about" and not editorial:
        intro = main.select_one(".profile-intro")
        if intro.figure:
            intro.insert(0, intro.figure.extract())
            intro.img["sizes"] = "(max-width: 720px) 100vw, 48vw"
    if kind.startswith(("projects/", "lab/")):
        parent = kind.split("/")[0]
        main.select_one(".intro").insert(0, element(d, "a", "return", "← " + ("Lab" if parent == "lab" else "Software"), href=f"/{parent}/"))
    if kind in ("suche", "recht", "downloads", "kontakt", "system", "lab", "projects", "blog", "type"):
        for i, section in enumerate(main.select(":scope > section"), 1):
            section["data-part"] = f"{i:02}"
    if kind == "system":
        nav = main.select_one('nav[aria-label="Startseiten vergleichen"]')
        nav["aria-label"] = "Abschnitte der Startseite"
        nav.find_previous("h2").string = "Startseite · " + ("Editorial" if editorial else "Immersiv")
        targets = {"a": ("auftakt", "Auftakt"), "b": ("schrift", "Typografische Studie"),
                   "c": ("fotobuehne", "Fotobühne")}
        for a in main.select('a[href^="/#home-"]'):
            target, label = targets[a["href"][-1]]
            a["href"] = "/#" + target
            a.string = label + " →"
        example = element(d, "section", "study-sample")
        example.append(element(d, "h2", "", "Seitenregister" if editorial else "Bildbühne"))
        for href, text in [("/", "Einstieg"), ("/oase/", "Projekt"), ("/architektur/", "Bildstrecke"), ("/rift/", "Schrift")]:
            example.append(element(d, "a", "line", text + " →", href=href))
        main.select_one(".intro").insert_after(example)
    css = (BASE/"base.css").read_text() + (BASE/f"{variant}.css").read_text()
    d.head.append(element(d, "style", "composition", css))


def compose_distribution(site, *, private_static=False):
    """Apply the same E renderer to an isolated, selected static tree."""
    paths = sorted(site.rglob("index.html"))
    if not paths or not (site / "index.html").is_file():
        raise ValueError("Missing distribution entry")
    for path in paths:
        doc = BeautifulSoup(path.read_bytes(), "html.parser")
        if (doc.html.has_attr("data-study") or doc.html.has_attr("data-design")
                or doc.body["data-page"].split("/")[0] in {"system", "lab", "variants"}
                or doc.select_one('meta[name=robots],.edition nav,.owner-comparison')):
            raise ValueError(f"Invalid distribution input: {path.name}")
        compose(doc, "E", distribution=True)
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
    if page.html.get("data-scope") == "private-static":
        for tag in page.select('link[rel=canonical],meta[property="og:url"]'):
            tag.decompose()
    page.main.clear()
    block = element(page, "section", "intro")
    block.extend([element(page,"h1","","404"), element(page,"p","","Diese Seite wurde nicht gefunden."),
                  element(page,"a","action","Zur Startseite →",href="/")])
    page.main.append(block)
    target.write_text(str(page), encoding="utf-8")


def compare_headers(out):
    """Use the actual E headings and cover, without changing the route templates."""
    path = out / "E/system/index.html"
    doc = BeautifulSoup(path.read_bytes(), "html.parser")
    comparison = element(doc, "section", "owner-comparison", id="vergleich")
    comparison.append(element(doc, "h2", "", "Entscheidungen für SHAYE"))
    comparison.append(element(doc, "p", "", "Vorläufiger Stand · Die Auswahl bleibt offen."))
    index = BeautifulSoup((out / "E/type/index.html").read_bytes(), "html.parser")
    link = index.select_one('#primary a[href="/type/"]')
    comparison.append(element(doc, "h3", "", "Index"))
    comparison.append(element(doc, "p", "", "Aktuell kurz · Alternative mit vollständigem Namen"))
    names = element(doc, "div", "owner-names")
    for title in (link.text, link["aria-label"]):
        sample = deepcopy(link)
        sample.string = title
        sample.attrs.pop("aria-current", None)
        names.append(sample)
    comparison.append(names)
    comparison.append(element(doc, "h3", "", "Satz und Header"))
    comparison.append(element(doc, "p", "", "Aktuell gemischter Satz · Versalien für kurze Titel zur Wahl."))
    comparison.append(element(doc, "p", "", "Fotografie mit Textauftakt · Architektur mit Bildbühne. Die Schrift trägt den Foundry-Einstieg."))
    for name in ("fotografie", "architektur", "frontend-magazin"):
        page = BeautifulSoup((out / "E" / name / "index.html").read_bytes(), "html.parser")
        title = page.h1.get_text(" ", strip=True)
        if name == "frontend-magazin":
            for label, style in (("Gemischter Satz", "mixed"), ("Versalien", "caps")):
                comparison.append(element(doc, "p", "", label))
                comparison.append(element(doc, "h3", "display-example " + style, title, tabindex="0"))
            continue
        cover = page.select_one(".billboard img, .card img")
        for label, style in (("Text vor Bild", "text-first"), ("Bildbühne", "image-first")):
            comparison.append(element(doc, "p", "", label))
            sample = element(doc, "div", "intro " + style)
            sample.append(element(doc, "h3", "", title))
            image = deepcopy(cover)
            image["sizes"] = "100vw"
            sample.append(image)
            comparison.append(sample)
    comparison.append(element(doc, "h3", "", "Startseite"))
    comparison.append(element(doc, "p", "", "Aktuelle Reihenfolge · Motive und Auswahl zur Bestätigung"))
    home = BeautifulSoup((out / "E/index.html").read_bytes(), "html.parser")
    slides = element(doc, "div", "owner-slides")
    for slide in home.select(".hero .slide"):
        link = deepcopy(slide.a)
        image = deepcopy(slide.img)
        image.attrs.update(loading="lazy", sizes="(max-width: 720px) 100vw, 40vw")
        image.attrs.pop("fetchpriority", None)
        link.insert(0, image)
        slides.append(link)
    comparison.append(slides)
    comparison.append(element(doc, "h3", "", "Profil"))
    comparison.append(element(doc, "p", "", "Aktuell voller Ausschnitt · Größere Vorlage desselben Motivs optional."))
    profile = BeautifulSoup((out / "E/about/index.html").read_bytes(), "html.parser")
    comparison.append(deepcopy(profile.select_one(".profile-intro figure")))
    doc.main.append(comparison)
    path.write_text(str(doc))


def render_generation(out):
    paths = sorted(Path("dist").rglob("index.html"))
    routes = {}
    for p in paths:
        doc = BeautifulSoup(p.read_bytes(), "html.parser")
        if not doc.select_one('meta[name=robots][content="noindex,nofollow"]') or p.is_symlink():
            raise ValueError(p)
        key = p.relative_to("dist").as_posix().removesuffix("index.html")
        routes["/" + key] = doc.title.text.split(" — ")[0] if key else "Startseite"
        for v in ("D","E"):
            page = deepcopy(doc)
            compose(page, v)
            dest = out/v/key/"index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(str(page))
            if not key:
                write_error(page, dest.parent/"404.html")
    compare_headers(out)
    if "/" not in routes:
        raise ValueError("Astro build missing")
    folder = out/"compare"
    folder.mkdir(exist_ok=True)
    (folder/"index.html").write_text((BASE/"compare.html").read_text().replace("/*ROUTES*/", json.dumps(routes,ensure_ascii=False).replace("<",r"\u003c")))
    return routes


# GHA1 candidate: require a fresh output generation; do not mutate old reviews.
# The private Astro dist must remain stable while any generation is served.
def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"Invalid root: {root}")
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or path.is_junction():
            raise ValueError(f"Linked output: {path}")
        if path.is_file():
            if path.stat().st_nlink != 1:
                raise ValueError(f"Hardlink: {path}")
            result[path.relative_to(root).as_posix()] = file_hash(path)
        elif not path.is_dir():
            raise ValueError(f"Invalid output entry: {path}")
    return result


def source_identity():
    return {"dist": inventory(Path("dist")), "composition": {
        name: file_hash(BASE/name) for name in
        ("build.py", "base.css", "D.css", "E.css", "compare.html")}}


def outputs(out):
    result = {v: inventory(out/v) for v in ("D", "E")}
    compare = out/"compare/index.html"
    if compare.is_symlink() or compare.parent.is_symlink() or not compare.is_file():
        raise ValueError("Invalid comparison index")
    result["compare"] = {"index.html": file_hash(compare)}
    return result


def verify_generation(out):
    if not os.environ.get("SHAYE_STUDIES") or not out.is_absolute() or out.resolve().is_relative_to(Path.cwd().resolve()) or any((p/".git").exists() for p in (out.resolve(),*out.resolve().parents)):
        raise ValueError("Use a private physical path outside Git")
    if out.is_symlink() or not out.is_dir() or (out/"generation.json").is_symlink():
        raise ValueError("Linked study generation")
    record = json.loads((out/"generation.json").read_text(encoding="utf8"))
    if record.get("schema") != 1 or record.get("source") != source_identity():
        raise ValueError("Study source changed; build a new generation")
    if inventory(out/"R") != record["source"]["dist"]:
        raise ValueError("Frozen Astro output changed")
    actual=outputs(out)
    expected={p for p in record["source"]["dist"] if p == "index.html" or p.endswith("/index.html")}
    if set(record.get("routes",{})) != {"/"+p.removesuffix("index.html") for p in expected}:
        raise ValueError("Route register mismatch")
    if record.get("outputs") != actual or any(set(actual[v]) != expected | {"404.html"} for v in ("D","E")):
        raise ValueError("Study output changed; do not reuse this generation")
    return record


def build():
    if not os.environ.get("SHAYE_STUDIES") or not OUT.is_absolute():
        raise ValueError("Set SHAYE_STUDIES to an absolute, unused private directory")
    if OUT.exists() or OUT.is_symlink():
        raise FileExistsError(f"Study destination exists; choose a fresh directory: {OUT}")
    if not OUT.parent.is_dir():
        raise ValueError("Create the private parent directory first")
    target = OUT.resolve()
    if target.is_relative_to(Path.cwd().resolve()) or any((p/".git").exists() for p in target.parents):
        raise ValueError("Choose a study destination outside Git and the project")
    lock = OUT.with_name("."+OUT.name+".build-lock")
    lock.mkdir(mode=0o700)
    try:
        if OUT.exists() or OUT.is_symlink():
            raise FileExistsError(OUT)
        before = source_identity()
        with tempfile.TemporaryDirectory(prefix="."+OUT.name+"-stage-", dir=OUT.parent) as temp:
            stage = Path(temp)/"generation"
            stage.mkdir(mode=0o700)
            shutil.copytree("dist", stage/"R", symlinks=True)
            routes = render_generation(stage)
            expected = {p for p in before["dist"] if p == "index.html" or p.endswith("/index.html")}
            if set(routes) != {"/"+p.removesuffix("index.html") for p in expected}:
                raise ValueError("Route register mismatch")
            generated = outputs(stage)
            for v in ("D", "E"):
                if set(generated[v]) != expected | {"404.html"}:
                    raise ValueError("Incomplete or unexpected study routes")
            record = {"schema":1, "routes":routes, "source":before, "outputs":generated}
            (stage/"generation.json").write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding="utf8")
            verify_generation(stage)
            if OUT.exists() or OUT.is_symlink():
                raise FileExistsError(OUT)
            stage.rename(OUT)
        print(len(routes), "routes per study; new generation", OUT)
    finally:
        lock.rmdir()


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify"]:
        verify_generation(OUT)
        print("Study generation verified", OUT)
    elif not sys.argv[1:]:
        build()
    else:
        raise SystemExit("Expected no arguments or --verify")
