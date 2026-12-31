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
from functools import lru_cache
import subprocess


@lru_cache(maxsize=4)
def minify_css(css: str) -> str:
    """PostCSS keeps raw values, escapes, selector boundaries and internal comments."""
    return subprocess.check_output(["node", "-e", r"""
        const root = require('postcss').parse(require('fs').readFileSync(0,'utf8'));
        root.walk(node => {
            if (node.type === 'comment' && !node.text.startsWith('!')) return node.remove();
            node.raws.before = '';
            if (node.type === 'decl' && !node.prop.startsWith('--')) node.raws.between = ':';
            if (node.nodes) {
                node.raws.between = '';
                node.raws.after = '';
                node.raws.semicolon = false;
            }
        });
        process.stdout.write(root.toString().trim());
    """], cwd=BASE.parent, input=css.encode()).decode()


def composition_css(variant: str) -> str:
    return minify_css("".join((BASE / name).read_bytes().decode()
                              for name in ("base.css", f"{variant}.css")))


def element(d, tag, cls, text=None, **attrs):
    node = d.new_tag(tag, attrs={"class": cls, **attrs})
    if text:
        node.string = text
    return node


def wrap_first_letter(d, node):
    """Wrap ONLY the first visible letter in <span class="flw-cap"> for true First-Letter-Wide animation.
    Preserves exact textContent / Accessible Name with zero duplication."""
    if not node or node.select_one(".flw-cap"):
        return
    from bs4 import NavigableString
    for child in node.descendants:
        if isinstance(child, NavigableString):
            if child.parent and child.parent.get("aria-hidden") == "true":
                continue
            txt = str(child)
            if not txt.strip():
                continue
            # Find first non-whitespace character
            idx = len(txt) - len(txt.lstrip())
            if idx >= len(txt):
                continue
            lead = txt[:idx]
            first = txt[idx]
            rest = txt[idx + 1:]
            wrap = d.new_tag("span", attrs={"class": "flw-wrap"})
            if lead:
                wrap.append(NavigableString(lead))
            span = d.new_tag("span", attrs={"class": "flw-cap"})
            span.string = first
            wrap.append(span)
            if rest:
                wrap.append(NavigableString(rest))
            child.replace_with(wrap)
            return


def home(d, editorial):
    old = d.select_one(".studies")
    name = old.h1.extract()
    opening = old.select_one(".opening")
    intro = opening.div.extract()
    hero = old.select_one(".hero").extract()
    hero.attrs.pop("id")
    caption = hero.select_one(".headline")
    caption.h2.decompose()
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
        # Keep the manifesto and its consolidated paths without duplicating links.
        teaser = d.select_one(".type-break")
        if teaser:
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


def compose(d, variant, *, distribution=False, composition_href=None):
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
    if kind != "kontakt":
        signoff = element(d, "a", "signoff", href="/kontakt/")
        signoff.append(element(d, "span", "signoff-word", "Kontakt"))
        signoff.append(" →")
        d.footer.insert(0, signoff)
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
        count = len(gallery.select("figure"))
        if kind == "series":
            unit = "Fotografie" if count == 1 else "Fotografien"
        elif kind == "profile":
            unit = "Aufnahme" if count == 1 else "Aufnahmen"
        else:
            unit = "Abbildung" if count == 1 else "Abbildungen"
        badge = element(d, "a", "plate-count", f"{count} {unit} ↓", href="#strecke")
        main.select_one(".intro").append(badge)
        if not editorial and kind != "post":
            # Keep the canonical gallery with its dialog intact, use its cover as a link.
            frame = element(d, "a", "billboard", href="#tafel-1", **{"aria-label":"Zur ersten Abbildung"})
            photo = deepcopy(gallery.img)
            photo.attrs.update(loading="eager", fetchpriority="high", sizes="100vw")
            frame.append(photo)
            main.select_one(".intro").insert(0, frame)
    if not editorial and kind in ("fotografie", "work"):
        # OA-RC1-10: Uniform "Text vor Bild" header composition on image-backed overviews.
        intro_box = main.select_one(".intro")
        lead_img = main.select_one("#main .grid .card img, .grid .card img")
        if intro_box and lead_img and not intro_box.select_one(".billboard"):
            backdrop = element(d, "div", "billboard", **{"aria-hidden": "true"})
            photo = deepcopy(lead_img)
            photo.attrs.update(loading="eager", fetchpriority="high", sizes="100vw", alt="")
            lead_img.attrs.pop("fetchpriority", None)
            backdrop.append(photo)
            intro_box.insert(0, backdrop)
    if kind == "type":
        for a in main.select(".line"):
            fam = a.get("data-family") or (a.span.get("data-family") if a.span else None)
            sample_attrs = {"aria-hidden": "true"}
            if fam:
                sample_attrs["data-family"] = fam
            a.insert(0, element(d, "span", "sample", "Ag" if editorial else "Aa", style=a.span["style"], **sample_attrs))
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
                    if editorial:
                        sizes_val = "(max-width: 720px) 100vw, 48vw"
                    else:
                        sizes_val = "(max-width: 720px) 100vw, " + ("86vw" if i % 3 == 1 else "44vw")
                    card.img["sizes"] = ("auto, " + sizes_val) if card.img.get("loading") == "lazy" else sizes_val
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
    if composition_href:
        d.head.append(d.new_tag("link", attrs={"rel": "stylesheet", "href": composition_href, "class": "composition"}))
    else:
        d.head.append(element(d, "style", "composition", composition_css(variant)))
    if not editorial:
        # One visual contract across markup variants. Preserve the native link and hit area.
        for link in d.select("a[href]"):
            link["data-ui"] = "text"
        for role, selector in {
            "primary": ".action",
            "secondary": ".work-index a,.plate-count",
            "brand": ".brand",
            "media": ".gallery figure a,.billboard",
            "sample": ".line[data-family],.foundry-callout",
            "contact": ".signoff,.contact-pill",
            "title": "#primary a,.grid .card,.softindex a,.profile-index .line,.labrow .line,.finder>a,.signature,.category-link",
        }.items():
            for node in d.select(selector):
                node["data-ui"] = role
        # REV-RC1-04: True First-Letter-Wide across all large non-button Rift kinetic links.
        for sel in (
            "#primary a",
            ".grid .card h3",
            ".softindex a b",
            ".profile-index .line",
            ".labrow .line",
            ".finder > a strong",
            ".signature-name",
            ".category-link h2",
            "h2 > .category-link",
            ".display-example",
        ):
            for el in d.select(sel):
                el["data-title"] = ""
                wrap_first_letter(d, el)


def compose_distribution(site, *, private_static=False):
    """Apply the same E renderer to an isolated, selected static tree."""
    paths = sorted(site.rglob("index.html"))
    if not paths or not (site / "index.html").is_file():
        raise ValueError("Missing distribution entry")
    css_bytes = composition_css("E").encode("utf-8")
    css_hash = hashlib.sha256(css_bytes).hexdigest()[:8]
    astro_dir = site / "_astro"
    astro_dir.mkdir(exist_ok=True)
    comp_rel = f"_astro/composition.{css_hash}.css"
    (site / comp_rel).write_bytes(css_bytes)
    comp_href = "/" + comp_rel
    for path in paths:
        doc = BeautifulSoup(path.read_bytes(), "html.parser")
        if (doc.html.has_attr("data-study") or doc.html.has_attr("data-design")
                or doc.body["data-page"].split("/")[0] in {"system", "lab", "variants"}
                or doc.select_one('meta[name=robots],.edition nav,.owner-comparison')):
            raise ValueError(f"Invalid distribution input: {path.name}")
        compose(doc, "E", distribution=True, composition_href=comp_href)
        if private_static:
            doc.html["data-scope"] = "private-static"
            doc.head.append(doc.new_tag("meta", attrs={"name": "robots", "content": "noindex,nofollow"}))
            doc.footer.select_one(":scope > span").string = "SHAYE · Privat · HOLD"
            if path == site / "index.html":
                write_error(doc, site / "404.html")
        path.write_text(str(doc), encoding="utf-8")


def write_error(homepage, target):
    page = deepcopy(homepage)
    for block in page.select('script[type="application/ld+json"]'):
        block.decompose()
    font_style = page.head.select_one("style:not(.composition)")
    if font_style:
        m = re.search(r"--rift:(f-[a-f0-9]{20}),", font_style.text)
        if m:
            fid = m[1]
            face = re.search(rf"@font-face\{{font-family:{fid};[^}}]*\}}", font_style.text)
            if face:
                font_style.string = f"{face[0]}:root{{--rift:{fid},sans-serif}}"
    page.title.string = "404 — SHAYE"
    page.body["data-page"] = "error"
    for tag in page.select(
        'link[rel=canonical],meta[property="og:url"],meta[property^="og:image"],meta[name="twitter:image"]'
    ):
        tag.decompose()
    for selector, val in (
        ('meta[name="description"]', "Diese Seite wurde nicht gefunden."),
        ('meta[property="og:description"]', "Diese Seite wurde nicht gefunden."),
        ('meta[name="twitter:description"]', "Diese Seite wurde nicht gefunden."),
        ('meta[property="og:title"]', "404 — SHAYE"),
        ('meta[name="twitter:title"]', "404 — SHAYE"),
        ('meta[name="twitter:card"]', "summary"),
    ):
        m = page.select_one(selector)
        if m:
            m["content"] = val
    page.main.clear()
    block = element(page, "section", "intro")
    block.extend([element(page,"h1","","404"), element(page,"p","","Diese Seite wurde nicht gefunden."),
                  element(page,"a","action","Zur Startseite →",href="/")])
    page.main.append(block)
    target.write_text(str(page), encoding="utf-8")


def compare_headers(out):
    """RC1 comparison & targeted re-acceptance view for all 23 OA-RC1 findings."""
    path = out / "E/system/index.html"
    doc = BeautifulSoup(path.read_bytes(), "html.parser")
    comparison = element(doc, "section", "owner-comparison", id="vergleich")
    comparison.append(element(doc, "h2", "", "Bestätigte Entscheidungen · V1.0.0-RC1"))
    comparison.append(element(doc, "p", "", "Alle bestätigten Eigentümerentscheidungen sind direkt in die Website übernommen. Noch offene Entscheidungen (Hero-Motivwahl, weitere Projekte, Profilbildquelle, Rechte, Release) sind getrennt gekennzeichnet."))

    confirmed_list = element(doc, "ul", "decision-list")
    for text in (
        "SHAYE · Gewicht 450, Breite 50 → 0. Große Fotomarke mit 0,020 em Kontur. Header am Inhaltsraster, rechts verankert.",
        "Identität. Gewicht · Schrift. Futur · Digitales. Mono",
        "Index-Kurzname: N05A (übernommen, zugänglicher Name bleibt N05A Type Foundry).",
        "Header-Systematik: „Text vor Bild“ einheitlich auf bildgestützten Seiten (übernommen).",
        "Titel und Signatur mit breiter Initiale, Textlinks mit Farbe und Linie, beide Kontaktrollen mit Mono.",
        "Schriftfamilienproben ohne Linie. Begleittext und reguläre Links behalten die Unterstreichung.",
        "Galerie mit Standard und Vollbild.",
        "Rift-Schrifttester: ausschließlich SE-Rift-Variable (übernommen).",
        "Ulmer Fraktur Vorschauen: statischer Schnitt Filled (übernommen).",
        "Kontaktseite: minimalistische immersive Inszenierung mit mailme@shaye.de (übernommen).",
        "Produktion: Alfahosting / FileZilla / https://shaye.de/ · Veröffentlichung bleibt HOLD.",
    ):
        li = doc.new_tag("li")
        li.string = text
        confirmed_list.append(li)
    comparison.append(confirmed_list)

    index = BeautifulSoup((out / "E/type/index.html").read_bytes(), "html.parser")
    foundry_link = index.select_one('#primary a[href="/type/"]')
    comparison.append(element(doc, "h3", "", "Index (bestätigt: N05A)"))
    names = element(doc, "div", "owner-names")
    for label in (foundry_link.text, foundry_link["aria-label"]):
        sample = deepcopy(foundry_link)
        sample.string = label
        sample.attrs.pop("aria-current", None)
        names.append(sample)
    comparison.append(names)

    comparison.append(element(doc, "h3", "", "Satz und Header (bestätigt: Text vor Bild · Gemischter Satz)"))
    for name in ("fotografie", "architektur", "frontend-magazin"):
        page = BeautifulSoup((out / "E" / name / "index.html").read_bytes(), "html.parser")
        title = page.h1.get_text(" ", strip=True)
        if name == "frontend-magazin":
            comparison.append(element(doc, "p", "", "Übernommen: Gemischter Satz (Hover: First-Letter-Wide)"))
            comparison.append(element(doc, "h3", "display-example mixed", title, tabindex="0"))
            continue
        cover = page.select_one(".billboard img, .card img")
        comparison.append(element(doc, "p", "", f"Übernommen: Text vor Bild ({title})"))
        sample = element(doc, "div", "intro image-first")
        sample.append(element(doc, "h3", "", title))
        image = deepcopy(cover)
        image["sizes"] = "100vw"
        sample.append(image)
        comparison.append(sample)

    comparison.append(element(doc, "h3", "", "Startseite · Hero-Motive (endgültige Auswahl offen)"))
    comparison.append(element(doc, "p", "", "Vorläufige Reihenfolge bis zur Ergänzung weiterer Projekte."))
    home_doc = BeautifulSoup((out / "E/index.html").read_bytes(), "html.parser")
    slides = element(doc, "div", "owner-slides")
    for slide in home_doc.select(".hero .slide"):
        link = deepcopy(slide.a)
        image = deepcopy(slide.img)
        image.attrs.update(loading="lazy", sizes="(max-width: 720px) 100vw, 40vw")
        image.attrs.pop("fetchpriority", None)
        link.insert(0, image)
        slides.append(link)
    comparison.append(slides)

    comparison.append(element(doc, "h3", "", "Profilbild (höher aufgelöste Quelle optional)"))
    profile_doc = BeautifulSoup((out / "E/about/index.html").read_bytes(), "html.parser")
    comparison.append(deepcopy(profile_doc.select_one(".profile-intro figure")))
    doc.main.append(comparison)

    # Section 56: Targeted re-acceptance panel for all 23 OA-RC1 findings.
    reacc = element(doc, "section", "owner-reacceptance", id="nachabnahme")
    reacc.append(element(doc, "h2", "", "Persönliche Nachabnahme · V1.0.0-RC1"))
    reacc.append(element(doc, "p", "", "Die übrige persönlich geprüfte Gestaltung ist akzeptiert. Nur diese Änderungen und ihre sichtbaren Auswirkungen erneut beurteilen. Auswahl und Notizen bleiben ausschließlich lokal in deinem Browser (kein automatisches Senden, keine Freigabe)."))
    findings = [
        ("OA-RC1-01", "Hero-Studien dreimal identisch", "/system/#hero-studien", "cover / split / poster jetzt visuell eindeutig getrennt und beschriftet."),
        ("OA-RC1-02", "Unterschiedliche Schrifthöhen", "/type/", "Optische Skalierungsfaktoren (--optical-display / --optical-label) je Schriftfamilie abgestimmt."),
        ("OA-RC1-03", "Ulmer Fraktur Anzeigefehler", "/type/", "Allgemeine Vorschauen nutzen den statischen Filled-Schnitt."),
        ("OA-RC1-04", "Rift-Futur-Hover auf Startseite", "/#home-foundry", "Hover, Fokus und Touch-Schalter setzen futr auf 100."),
        ("OA-RC1-05", "Showcase „Identität. Schrift. Digitales.“", "/#schrift", "Mehr Weißraum, drei eigene Achsen (wght/wdth/mono), doppelte Links entfernt."),
        ("OA-RC1-06", "„Im Zusammenspiel mit Opaque“ unlesbar", "/rift/", "Lesbare Grundschrift für den Linkkontext; keine Opaque-Verengung."),
        ("OA-RC1-07", "Rift-Schrifttester konsolidieren", "/rift/#probe", "Nur SE-Rift-Variable, Rift-Regler ausgeblendet, Zeilenhöhe max 1.4, Hinweis unten."),
        ("OA-RC1-08", "Standard-Medienraster", "/architektur/#strecke", "Raster (data-mode=1) als regulärer Standard etabliert."),
        ("OA-RC1-09", "Index-Kurzname N05A", "/", "Index zeigt N05A; zugänglicher Name bleibt N05A Type Foundry."),
        ("OA-RC1-10", "Header „Text vor Bild“ einheitlich", "/fotografie/", "Dimmbare Bildbühne mit Text davor auf bildgestützten Seiten."),
        ("OA-RC1-11", "Gemischter Satz & Linkgestaltung", "/work/", "Gemischter Satz systemweit mit einheitlichem Rollenvertrag."),
        ("OA-RC1-12", "Kontakt-Typografie verbugt (K)", "/about/", "Sicheres wght/wdth-Profil verhindert K-Überschwinger in SE-Rift."),
        ("OA-RC1-13", "Flächenfüllende Hero-Bildskalierung", "/#fotobuehne", "Oase bleibt auf schmalen Displays vollständig sichtbar. Auf großen füllt das Motiv die Bühne proportional."),
        ("OA-RC1-14", "Underline-Abstand & Profil-Outline", "/", "Einheitlicher Underline-Versatz (.15em); Profil-Seitenlinie entfernt."),
        ("OA-RC1-15", "Ulmer Fraktur in Übersicht zu groß", "/type/", "Filled-Schnitt + optische Skalierung 0.78, kein Abschneiden."),
        ("OA-RC1-16", "Ligatur in „Schriftfamilien“", "/type/", "dlig/liga gezielt für „Schriftfamilien“ aktiviert (f_t)."),
        ("OA-RC1-17", "Ulmer Fraktur Zwischenstreben/Größe", "/ulmer-fraktur/#probe", "font-optical-sizing: none verhindert Kopplung von Größe und opsz."),
        ("OA-RC1-18", "Software-Links First-Letter-Wide", "/projects/", "Einheitliche First-Letter-Wide-Animation (wdth 0→90 bei wght 450)."),
        ("OA-RC1-19", "Angabe „5 Serien“ entfernen", "/fotografie/", "Sichtbares Badge entfernt; sr-only Status für Screenreader erhalten."),
        ("OA-RC1-20", "„13 Tafeln ↓“ → „13 Fotografien ↓“", "/architektur/", "Kontextbezogene Einzahl/Mehrzahl (Fotografien, Aufnahmen, Abbildungen)."),
        ("OA-RC1-21", "Profillayout & Ausrichtungsachsen", "/about/", "Einheitliches 2-Spalten-Raster, unbeschnittenes Bild, saubere Abstände."),
        ("OA-RC1-22", "Oase „App-Konzept“ K-Fehler", "/oase/", "Gleiche Ursache wie OA-RC1-12 systemisch behoben."),
        ("OA-RC1-23", "Neue Kontaktseite & Footer-CTA", "/kontakt/", "Minimalistische Vollbild-Bühne mit mailme@shaye.de Pill, ohne Footer-CTA."),
    ]
    # Keep OA-RC1 as a read-only history. Only the current delta gets a new protocol.
    archive = doc.new_tag("details")
    archive.append(element(doc, "summary", "", "Historie · 23 Befunde der ersten Abnahme"))
    for fid, title, _, note in findings:
        archive.append(element(doc, "p", "", f"{fid} · {title} — {note}"))
    reacc.append(archive)
    archive = doc.new_tag("details")
    archive.append(element(doc, "summary", "", "VR4 · Audit III persönlich gestalterisch akzeptiert", id="audit-iii"))
    findings = [
        ("A3-01", "Landing", "/#fotobuehne", "Beide Pfeile mit Maus und Tab prüfen. SHAYE wird schmaler und kehrt zurück."),
        ("A3-02", "Header", "/type/", "Die rechte Kante bleibt neben N05A stehen. Auch gedrückt prüfen."),
        ("A3-03", "Einstieg", "/#auftakt", "Alle Arbeiten bleibt. Die englische Doppelung entfällt."),
        ("A3-04", "Rift · A und K", "/#fotobuehne", "Abschluss, Innenform und Diagonalen bei 450 mit den alten Schnitten vergleichen."),
        ("A3-05", "Textlinks", "/", "Streetart und Profil mit Maus und Tab prüfen."),
        ("A3-06", "Primäre Aktionen", "/#schrift", "Flächenwechsel auf Gelb mit Alle Arbeiten und Schrift testen vergleichen."),
        ("A3-07", "Schrift.", "/#schrift", "Nur Futur bewegt sich. Breite bleibt bei null."),
        ("A3-08", "Vorschaubilder", "/suche/", "Ausschnitte und Lesbarkeit bei breiten und schmalen Karten beurteilen."),
        ("A3-09", "Galerie", "/architektur/#strecke", "Standard und Vollbild wechseln. Ein Bild öffnen und zur Reihe zurückkehren."),
        ("A3-11", "Überschriften", "/suche/", "Wide-Satz, Hierarchie und Umbrüche mit der Matrix vergleichen."),
        ("A3-12", "Über mich", "/about/", "Journal im Absatz. Den neuen Satz bitte redaktionell beurteilen."),
        ("A3-13", "Projektabschluss", "/oase/#mehr", "Name und Profil sind ein Ziel. Kontakt bleibt im Footer."),
        ("A3-14", "Titel und Signatur", "/oase/#mehr", "Nur die Initiale bewegt sich. Farbe und Linie mit den Karten vergleichen."),
        ("A3-15", "Beschreibungen", "/rift/", "Den Lesebeginn nach Schrift testen mit Oase vergleichen."),
    ]
    for fid, title, _, note in findings:
        archive.append(element(doc, "p", "", f"{fid} · {title} — {note}"))
    reacc.append(archive)
    reacc.append(element(doc, "h2", "", "Design Freeze · vier Details", id="design-freeze"))
    reacc.append(element(doc, "p", "", "VR4 ist gestalterisch akzeptiert. Nur diese vier Änderungen sind offen. Die Vergleichsmatrix zeigt beide Themes und die Zwischenzustände."))
    findings = [
        ("DF-01", "Schriftfamilien", "/type/", "Mit Maus und Tab alle vier Proben prüfen. Auch im Rift-Aufruf auf der Startseite bleibt nur der Begleittext unterstrichen."),
        ("DF-02", "Landing · SHAYE", "/#fotobuehne", "Die kräftigere große Marke auf den Fotomotiven vergleichen. Beide Pfeile verengen sie. Auf das A und die Innenräume achten."),
        ("DF-03", "Header · Raster", "/", "Am Bildverweis ausrichten. Beim Verengen bleiben rechte Kante und Kategorie stehen. Auch auf schmaler Seite prüfen."),
        ("DF-04", "Header · Index", "/", "Index öffnen, das Theme wechseln und mit Escape schließen. Der Schalter bleibt rechts neben Index. Bei geöffnetem Index auch SHAYE prüfen."),
    ]
    grid = element(doc, "div", "reacceptance-grid")
    for fid, title, href, note in findings:
        card = element(doc, "article", "reacceptance-card", **{"data-finding": fid})
        head = element(doc, "div", "reacceptance-head")
        head.append(element(doc, "code", "", fid))
        head.append(element(doc, "span", "reacceptance-badge", "OFFEN"))
        card.append(head)
        card.append(element(doc, "h3", "", title))
        card.append(element(doc, "p", "", note))
        actions = element(doc, "div", "reacceptance-actions")
        actions.append(element(doc, "a", "", "Bereich öffnen →", href=href))
        sel = doc.new_tag("select", attrs={"aria-label": f"Status für {fid}", "data-reaccept-status": fid})
        for opt_val, opt_label in [("offen", "Offen"), ("akzeptiert", "Akzeptiert"), ("korrektur", "Erneute Korrektur")]:
            opt = doc.new_tag("option", value=opt_val)
            opt.string = opt_label
            sel.append(opt)
        actions.append(sel)
        card.append(actions)
        grid.append(card)
    reacc.append(grid)
    doc.main.append(reacc)
    for selector, anchor in ((".token-grid", "farben"), (".type-ligatures", "familien"),
                             (".gallery", "medien"), (".grid .card", "karten")):
        target = doc.main.select_one(selector)
        if target:
            target.find_parent("section")["id"] = anchor
    hub = BeautifulSoup((BASE / "review.html").read_text(encoding="utf-8"), "html.parser")
    doc.main.select_one(".intro").insert_after(hub)
    for tag, filename in (("style", "review.css"), ("script", "review.js")):
        node = doc.new_tag(tag)
        node.string = (BASE / filename).read_text(encoding="utf-8")
        (doc.head if tag == "style" else doc.body).append(node)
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
        ("build.py", "base.css", "D.css", "E.css", "compare.html", "review.html", "review.css", "review.js")}}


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
