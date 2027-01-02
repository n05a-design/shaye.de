"""Private study parity and keyboard/interaction checks. Use Python -B, with running loopback previews."""
import json
from pathlib import Path
import sys
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from build import OUT, asset_id
from capture import sites, cases
from references import verify_targets


def require(result, *why):
    if not result:
        raise RuntimeError(why)


def parity():
    pages = {"D": {}, "E": {}}
    for url in cases[:-1]:
        rel = url[1:]+"index.html"
        source = BeautifulSoup((Path("dist")/rel).read_bytes(),"html.parser")
        for key in ("D","E"):
            page = BeautifulSoup((OUT/key/rel).read_bytes(),"html.parser")
            for tag, attr in (("img","src"),("img","srcset"),("source","src"),("video","src"),("script","src"),("a","href")):
                def inventory(doc, *, attr=attr, tag=tag):
                    return {x.get(attr) for x in doc.find_all(tag) if x.get(attr) and not x.get(attr).startswith("#")}
                expected = inventory(source)
                if key == "E" and source.body["data-page"] == "case" and attr == "href":
                    # Only links to already displayed plates may disappear.
                    shown = {asset_id(i) for i in source.select(".project-story img[src]")}
                    expected -= {f.a["href"] for f in source.select("#strecke figure[data-asset]")
                                 if f["data-asset"] in shown}
                if url == "/system/" and attr == "href":
                    expected = (expected - {"/#home-a", "/#home-b", "/#home-c"}) | {
                        "/#auftakt", "/#schrift", "/#fotobuehne"}
                require(expected <= inventory(page), url, key, attr, expected - inventory(page))
            require(page.title.text==source.title.text and page.select_one('meta[name=robots]')["content"]=="noindex,nofollow",url)
            pages[key][url] = page
            # These six labels correspond to the study-specific targets verified above.
            captions = {
                "Home · drei Einstiege": "Startseite · " + ("Editorial" if key == "D" else "Immersiv"),
                "A · Selected Work First": "Auftakt →",
                "B · Typographic Manifesto": "Typografische Studie →",
                "C · Photographic Signature": "Fotobühne →",
                "Fotografischer Einstieg →": "Fotobühne →",
            } if url == "/system/" else {}
            if key == "E" and source.body["data-page"] == "case":
                shown = {asset_id(i) for i in source.select(".project-story img[src]")}
                for node in source.select(".project-story [id], #strecke figure[id]"):
                    require(page.find(id=node["id"]), url, "lost fragment", node["id"])
                for figure in source.select("#strecke figure[data-asset]"):
                    if figure["data-asset"] in shown:
                        alias = page.find(id=figure["id"])
                        require(asset_id(alias.find_next("img")) == figure["data-asset"], url, "wrong target")
                        figure.decompose()
                remaining = [f["data-asset"] for f in source.select("#strecke figure")]
                require(remaining == [f["data-asset"] for f in page.select("#strecke figure[data-asset]")], url, "gallery")
                require(bool(remaining) == bool(page.select_one("#strecke .gallery-widget")), url, "empty gallery")
                if not remaining:
                    source.select_one("#strecke").decompose()
            for raw_text in source.main.stripped_strings:
                text = captions.get(raw_text, raw_text)
                if len(text)>12:
                    require(text in page.main.get_text(),url,key,text[:60])
    for documents in pages.values():
        verify_targets(documents)
    print("Parity",len(cases)-1,flush=True)


def scan(key):
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for w,scheme in [(320,"dark"),(768,"light"),(1440,"light"),(390,"dark")]:
            p=browser.new_page(viewport=dict(width=w,height=880),color_scheme=scheme,reduced_motion="reduce")
            p.on("pageerror",lambda e, *, p=p, w=w: errors.append([p.url,w,str(e)]))
            for route in cases[:-1]:
                r=p.goto(f"http://127.0.0.1:{sites[key]}{route}")
                require(r.status==200,route,r.status)
                p.evaluate("document.fonts.ready")
                issues=p.evaluate("""()=> {
                    const err=[];
                    if(document.documentElement.scrollWidth>innerWidth)err.push("width");
                    for(const e of document.querySelectorAll('h1,h2,h3,.word,.sample,.signoff,.brand,.card,.line')) {
                      let r=e.getBoundingClientRect();
                      if(r.width && (r.left < -1 || r.right>innerWidth+1 || r.width<50))err.push([e.className,e.textContent.slice(0,20),r.left,r.width]);
                    }
                    if(document.getAnimations().some(a=>a.playState==='running'))err.push("motion");
                    return err;
                }""")
                if w in (1440,390):
                    p.add_script_tag(path="node_modules/axe-core/axe.min.js")
                    issues.extend(p.evaluate("""async()=>(await axe.run()).violations.map(v=>[v.id,v.nodes[0].target,v.nodes[0].failureSummary.slice(0,170)])"""))
                if issues:
                    print(key,w,route,issues[:4],flush=True)
                    errors.append([route,w,issues])
            p.close()
        browser.close()
    (OUT/f"scan-{key}.json").write_text(json.dumps(errors,indent=2))
    print(key,"routes",4*(len(cases)-1),"issues",len(errors))
    require(not errors,key,len(errors))


def controls(engine, key, w):
    b=engine.launch()
    p=b.new_page(viewport=dict(width=w,height=840),color_scheme="light",reduced_motion="reduce")
    p.set_default_timeout(4500)
    base=f"http://127.0.0.1:{sites[key]}/"
    def goto(s):
        p.goto(base+s)
        p.evaluate("document.fonts.ready")
    def focus(selector):
        item=p.locator(selector).first
        item.focus()
        item.scroll_into_view_if_needed()
        require(item.evaluate("""e=>{const r=e.getBoundingClientRect();return e.matches(':focus') &&
          r.top>=0 && r.bottom<=innerHeight+1 && r.left>=0 && r.right<=innerWidth+1 &&
          getComputedStyle(e).outlineStyle!=='none'}"""),selector,w)
    goto("")
    p.keyboard.press("Tab")
    focus(".skip")
    if p.locator("#menu").is_visible():
        p.locator("#menu").press("Enter")
        focus("#primary a:last-child")
        p.keyboard.press("Escape")
        require(p.locator("#menu").evaluate("e=>e===document.activeElement"),"menu return")
        p.locator("#menu").press("Enter")
    p.locator('#primary a[href="/work/"]').press("Enter")
    p.wait_for_url(base+"work/")
    p.locator("#theme").press("Enter")
    require(p.locator("html").get_attribute("data-theme")=="dark","theme")
    goto("oase/")
    require(p.locator("html").get_attribute("data-theme")=="dark","persistence")
    for href in ("#kontext","#strecke","/about/","/kontakt/"):
        require(p.locator(f'main a[href="{href}"]:visible').count(),href)
    focus("footer nav a:last-child")
    goto("fotografie/")
    p.locator("[data-filter]").nth(1).press("Enter")
    require(p.locator(".card:visible").count()==1,"series filter")
    goto("architektur/")
    require(p.locator(".modes button").count()==2,"two gallery modes")
    for i in (1,0,1):
        p.locator(f'[data-mode="{i}"]').press("Enter")
        require(p.locator(".gallery").get_attribute("data-mode")==str(i),i)
    p.locator(".gallery a").first.press("Enter")
    p.locator("dialog").wait_for()
    p.keyboard.press("Escape")
    require(p.locator(".gallery a").first.evaluate("e=>e===document.activeElement"),"gallery return")
    goto("rift/")
    p.locator(".tester textarea").fill("SHAYE 0123")
    goto("suche/")
    p.locator(".finder input").first.fill("Oase")
    p.locator('.finder a[href="/oase/"]:visible').first.wait_for()
    if key!="R":
        require(p.goto(base+"nicht-vorhanden/").status==404 and p.locator("h1").inner_text()=="404","error")
    p.close()
    b.close()
    print("PASS",engine.name,key,w,flush=True)


if __name__=="__main__":
    if len(sys.argv)>1:
        scan(sys.argv[1])
    else:
        parity()
        with sync_playwright() as pw:
            for engine in [pw.chromium,pw.firefox,pw.webkit]:
                for key in sites:
                    for w in [390,1440]:
                        controls(engine,key,w)
