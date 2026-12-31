"""Private evidence only. Capture real, decoded E views with browser input, never simulated CSS."""

import json
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
base, previous = sys.argv[2:4]
assert __debug__ and not root.is_relative_to(Path.cwd())
proof = root / "proof"
manifest = json.loads((root / "private-manifest.json").read_bytes())
rows = []
targets = [
    ("Aktionen", "Alle Arbeiten", "/", ".opening-links .action"),
    ("Aktionen", "Alle Schriftfamilien · Gelb", "/", ".manifest-actions .action"),
    ("Aktionen", "Schrift testen", "/rift/", ".foundry-hero .action"),
    (
        "Aktionen",
        "Profil · Projektabschluss",
        "/oase/#mehr",
        ".signature .action",
        ".signature",
    ),
    ("Aktionen", "Kontakt", "/about/", ".profile-intro .action"),
    ("Aktionen", "Bereich · sekundär", "/work/", ".work-index a"),
    ("Textlinks", "Streetart · Bild", "/", ".slide a"),
    ("Textlinks", "Profil", "/", ".opening-links a+a"),
    ("Textlinks", "Kontakt", "/", '.home-disciplines a[href="/kontakt/"]'),
    ("Textlinks", "Journal · im Absatz", "/about/", ".profile-index p a"),
    ("Textlinks", "Software ansehen", "/", ".home-disciplines div:last-child > a"),
    ("Textlinks", "Rift ausprobieren · Gelb", "/#schrift", ".manifest-try"),
    ("Textlinks", "Rechtliches · Gelb", "/", "footer nav a[href='/recht/']"),
    ("Titel", "Projekt", "/work/", '.card[href="/state-of-the-x/"] h3'),
    ("Titel", "Artikel", "/blog/", ".card h3"),
    ("Titel", "Software", "/projects/", ".softindex b"),
    ("Titel", "Fotografie", "/fotografie/", ".card h3"),
    ("Titel", "Suche · Bild", "/suche/", ".finder strong"),
    ("Titel", "Signatur", "/oase/#mehr", ".signature-name"),
    ("Titel", "Kategorie", "/", ".home-selected h2"),
    ("Titel", "Arbeitsfeld", "/about/", ".profile-index .line"),
    ("Marke und Bühne", "SHAYE · Header", "/", ".brand"),
    ("Marke und Bühne", "SHAYE · Bühne", "/", ".word", ".switch button"),
    ("Marke und Bühne", "Futur · Schrift.", "/#schrift", ".manifest-futur"),
    ("Marke und Bühne", "Kontakt · Mono", "/oase/#mehr", ".signoff"),
    ("Marke und Bühne", "E-Mail · Mono", "/kontakt/", ".contact-pill"),
    ("Steuerung", "Standard", "/architektur/#strecke", "button[data-mode='1']"),
    ("Steuerung", "Index", "/", "#menu"),
    ("Steuerung", "Galerie", "/architektur/#strecke", "button[data-mode='0']"),
    ("Steuerung", "Slider", "/", ".switch", ".switch button"),
    ("Steuerung", "Schrifttester", "/rift/#probe", ".tester button[type=reset]"),
    ("Überschriften", "H1 · Seite", "/suche/", ".intro h1", None),
    ("Überschriften", "H1 · Projekt", "/oase/", ".lead h1", None),
    ("Überschriften", "H1 · Artikel", "/blog/balance/", ".intro h1", None),
    ("Überschriften", "H2 · Profil", "/about/", ".profile-index h2", None),
    ("Überschriften", "H3 · Projektkontext", "/oase/", ".essay h3", None),
    ("Lesetext", "Oase", "/oase/#kontext", ".essay p", None),
    ("Lesetext", "Rift", "/rift/", ".foundry-summary", None),
    ("Lesetext", "Software", "/projects/glide-to-do/", ".intro p", None),
    ("Lesetext", "Fotografie · Serienintro", "/architektur/", ".intro p", None),
    ("Lesetext", "Journal", "/blog/", ".intro p", None),
    ("Vorschau", "Suche · breite Vorlage", "/suche/", ".finder>a", None),
    (
        "Vorschau",
        "Suche · Fotografie",
        "/suche/",
        ".finder>a[href='/architektur/']",
        None,
    ),
    ("Vorschau", "Fotografie · Panorama", "/fotografie/", ".card .picture", None),
    ("Vorschau", "Artikel", "/blog/", ".card .picture", None),
    ("Vorschau", "Projekt", "/work/", ".card:nth-child(2) .picture", None),
    ("Titel", "Kategorie · eingebetteter Link", "/", ".home-foundry .category-link"),
]
audit = {
    1: ("/", ".hero", ".switch button", [5, 12]),
    2: ("/type/", "header", ".brand", [5]),
    3: ("/", ".opening-links", "", [7]),
    4: ("/", ".word", "", [12]),
    5: ("/", ".slide a", ".slide a", [5, 7]),
    6: ("/", ".manifest-actions", ".manifest-actions .action", [7, 14, 8]),
    7: ("/", ".manifest-futur", ".manifest-futur", [9]),
    8: ("/suche/", ".finder>a", "", [4]),
    9: ("/architektur/", ".modes", "", [13]),
    11: ("/suche/", ".intro", "", [6]),
    12: ("/about/", ".profile-index", "", [16]),
    13: ("/oase/", ".signature", "", [11]),
    14: ("/oase/", ".signature", ".signature-name", [2, 10, 15, 3]),
    15: ("/rift/", ".foundry-summary", "", [17, 1]),
}


def visit(url, selector):
    page.mouse.move(2, 2)
    page.goto(url)
    target = page.locator(selector).first
    target.evaluate("e=>e.scrollIntoView({block:'center'})")
    page.evaluate("""async()=>{await document.fonts.ready;await Promise.all([...document.images].filter(i=>{
        let r=i.getBoundingClientRect();return r.top<innerHeight && r.bottom>0 && r.width
    }).map(i=>i.decode()))}""")
    return target


def clip(target, pad):
    rect = target.bounding_box()
    x = max(0, rect["x"] - pad)
    y = max(0, rect["y"] - 18)
    return {
        "x": x,
        "y": y,
        "width": min(1366 - x, rect["width"] + 2 * pad),
        "height": min(900 - y, rect["height"] + 36),
    }


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(
        viewport={"width": 1366, "height": 900},
        reduced_motion="reduce",
        color_scheme="dark",
    )
    page.set_default_timeout(5000)
    links = {}
    for number, (route, sel, hover, images) in audit.items():
        key = f"A3-{number:02}"
        links[key] = {f"Original {i}": f"image{i}.png" for i in images}
        for name, url in [("Vorher", previous), ("Nachher", base)]:
            visit(url + route, sel)
            if hover:
                page.locator(hover).first.hover()
            filename = f"{key}-{name}.png"
            page.screenshot(path=proof / filename)
            links[key][name] = filename
    for i, (group, name, route, sel, *trigger) in enumerate(targets):
        print(i, name, flush=True)
        row = {"group": group, "name": name, "route": route}
        for theme in ("dark", "light"):
            page.emulate_media(color_scheme=theme)
            target = visit(base + route, sel)
            area = clip(target, 65 if group == "Titel" else 14)
            source = (trigger or [sel])[0]
            files = row[theme] = {}

            def shot(state, i=i, theme=theme, files=files, area=area):
                filename = f"m-{i}-{theme}-{len(files)}.png"
                page.screenshot(path=proof / filename, clip=area)
                files[state] = filename

            shot("Normal")
            if source:
                hit = page.locator(source).first
                anchor = hit.locator(
                    "xpath=ancestor-or-self::*[self::a or self::button or @tabindex][1]"
                )
                hit.hover()
                assert anchor.evaluate("e=>e.matches(':hover')")
                shot("Hover")
                page.mouse.move(1, 1)
                page.keyboard.press("Tab")
                anchor.evaluate("e=>e.focus({preventScroll:true})")
                assert anchor.evaluate("e=>e.matches(':focus-visible')")
                target.evaluate("e=>e.scrollIntoView({block:'center'})")
                shot("Fokus")
                anchor.evaluate("e=>e.blur()")
                hit.hover()
                page.mouse.down()
                assert anchor.evaluate("e=>e.matches(':active')")
                shot("Aktiv")
                page.mouse.move(1, 1)
                page.mouse.up()
        rows.append(row)
    page.goto(base + "/")
    page.evaluate("document.fonts.ready")
    for w, wd, r in [
        (450, 0, 100),
        (450, 30, 100),
        (450, 50, 100),
        (450, 50, 0),
        (600, 30, 0),
        (600, 50, 0),
        (760, 0, 100),
        (760, 36, 100),
    ]:
        filename = f"glyph-{w}-{wd}-{r}.png"
        # Separate diagnostic run on the product face. Never modify production font bytes.
        word = page.locator(".word")
        word.evaluate(
            """(e,[w,d,r])=>{e.textContent='SHAYE  A K';Object.assign(e.style,{
            fontSize:'188px',lineHeight:'1.25',background:'#111',textShadow:'none',width:'100%',
            fontVariationSettings:'"wght" '+w+',"wdth" '+d+',"rift" '+r})}""",
            [w, wd, r],
        )
        word.screenshot(path=proof / filename)
        files = {"Glyphenstudie": filename}
        rows.append(
            {
                "group": "Rift · Formvergleich",
                "name": f"Gewicht {w} · Breite {wd} · Rift {r}",
                "route": "/",
                "dark": files,
                "light": files,
            }
        )
    browser.close()
reference = {
    "version": "1.0.0-RC1 · Audit III",
    "commit": sys.argv[4],
    "snapshot": manifest["source"]["snapshot"],
    "origin": "http://127.0.0.1:4376",
    "belege": links,
    "matrix": rows,
}
reference["dimensions"] = {}
for row in rows:
    for theme in ("light", "dark"):
        for filename in row[theme].values():
            with Image.open(proof / filename) as image:
                reference["dimensions"][filename] = image.size
(proof / "reference.json").write_text(
    json.dumps(reference, ensure_ascii=False, indent=2)
)
