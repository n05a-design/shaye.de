"""PA1 system targets, painted swatches, motion controls and layout probes."""
from pathlib import Path
import json
import sys
import tempfile
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from capture import sites, OUT
from check import require
from verify import verify_targets
# The focus helpers import tests/capture.py under the same module name.
sys.modules.pop("capture")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
from focus_r06 import visit, zoom_context


def luminance(rgb):
    def linear(x):
        c = x / 255
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return sum(k * linear(x) for k, x in zip((.2126, .7152, .0722), rgb, strict=True))


def contrast(el):
    foreground, background, opacity = el.evaluate("""e=>{
        const s=getComputedStyle(e), rgb=c=>c.match(/\\d+/g).map(Number);
        return [rgb(s.color),rgb(s.backgroundColor),Number(s.opacity)]
    }""")
    # Composite opacity against the actual dark Lab panel.
    a,b=sorted(luminance([v*opacity+18*(1-opacity) for v in group])
               for group in (foreground,background))
    return (b+.05)/(a+.05)


def swatches(p):
    return p.locator(".token-card").evaluate_all("""cards=>cards.map(c=>{
        const rgb=getComputedStyle(c.querySelector('i')).backgroundColor;
        return [c.querySelector('strong').innerText,c.querySelector('code').innerText,
          '#'+rgb.match(/\\d+/g).map(x=>Number(x).toString(16).padStart(2,'0')).join('')];
    })""")


def system(p, base, site):
    p.goto(base+"/system/")
    p.wait_for_function("document.querySelector('.token-card code').textContent.startsWith('#')")
    values = swatches(p)
    require(len(values)==6 and all(a==b for _,a,b in values),values)
    p.locator(".token-card code").first.evaluate("e=>e.textContent='#ffffff'")
    require(any(a!=b for _,a,b in swatches(p)), "false palette accepted")
    p.locator("#theme").click()
    require(all(a==b for _,a,b in swatches(p)), "stale after theme switch")
    p.locator("#theme").click()
    targets = p.locator('main a[href^="/#"]').evaluate_all("aa=>aa.map(a=>a.hash)")
    expected = {"#home-a","#home-b","#home-c"} if site=="R" else {"#auftakt","#schrift","#fotobuehne"}
    require(len(targets)==5 and set(targets)==expected,targets)
    for n, target in enumerate(targets):
        p.locator('main a[href^="/#"]').nth(n).click()
        p.wait_for_url(base+"/"+target)
        p.wait_for_function("""()=>{const t=document.querySelector(':target');
           if (!t || t!==document.activeElement) return false;
           const r=t.getBoundingClientRect();
           return r.width>0 && r.height>0 && r.top>=-1 && r.top<innerHeight &&
             t.contains(document.elementFromPoint(r.left+r.width/2,r.top+8))}""")
        p.go_back()
        require(p.url==base+"/system/","back",p.url)
    return values


def lab(p):
    buttons=p.locator(".motion-controls button")
    buttons.first.wait_for()
    ratios=[]
    for el in buttons.all():
        p.mouse.move(0,0)
        ratios.append(contrast(el))
        el.hover()
        ratios.append(contrast(el))
        p.mouse.down()
        ratios.append(contrast(el))
        p.mouse.up()
        el.evaluate("e=>e.disabled=true")
        ratios.append(contrast(el))
        el.evaluate("e=>e.disabled=false")
    buttons.first.focus()
    p.keyboard.press("Tab")
    require(buttons.nth(1).evaluate("""e=>e.matches(':focus-visible') &&
        getComputedStyle(e).outlineStyle!=='none'"""), "focus")
    p.emulate_media(reduced_motion="no-preference")
    buttons.first.click()
    buttons.nth(1).click()
    p.mouse.move(0,0)
    require(buttons.nth(1).get_attribute("aria-pressed")=="true","pause")
    ratios.append(contrast(buttons.nth(1)))
    require(min(ratios)>=4.5,ratios)
    p.emulate_media(reduced_motion="reduce")
    require(p.locator('.motion').evaluate("e=>e.getAnimations().every(a=>a.playState!=='running')"),"motion")
    buttons.first.evaluate("e=>e.style.cssText='background:#e0e0e0;color:#fedb43'")
    require(contrast(buttons.first)<4.5,"old contrast accepted")
    return round(min(ratios),2)


def shifts(p, base, path):
    p.add_init_script("""window.changes=[];
        new PerformanceObserver(l=>l.getEntries().forEach(e=>{
        if(!e.hadRecentInput) changes.push([e.value,e.sources.map(x=>x.node?.nodeName)])
        })).observe({type:'layout-shift',buffered:true})""")
    p.goto(base+path)
    p.evaluate("document.fonts.ready")
    p.wait_for_timeout(450)
    if path.startswith('/lab'):
        require(p.locator("video").evaluate("e=>e.videoWidth/e.videoHeight===e.width/e.height"),"video ratio")
    return p.evaluate("changes")


def run():
    try:
        verify_targets({"/": BeautifulSoup('<a href="/#absent">test</a>', "html.parser")})
    except RuntimeError:
        pass
    else:
        raise RuntimeError("broken fragment accepted")
    rows=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for key,port in sites.items():
            base=f"http://127.0.0.1:{port}"
            for width,height in [(390,844),(1440,900)]:
                for theme in ("light","dark"):
                    p=browser.new_page(viewport=dict(width=width,height=height),color_scheme=theme,reduced_motion="reduce")
                    p.set_default_timeout(6000)
                    print(key,width,theme,flush=True)
                    colors=system(p,base,key)
                    p.goto(base+"/lab/variable-font/")
                    minimum=lab(p)
                    for path in ("/lab/c03-fullpage/","/state-of-the-x/"):
                        events=shifts(p,base,path)
                        rows.append(dict(site=key,width=width,theme=theme,route=path,
                                         colors=colors,minimum=minimum,events=events))
                    p.close()
        browser.close()
        with tempfile.TemporaryDirectory() as work:
            ctx,worker=zoom_context(work,pw)
            for mode in ("narrow","zoom200"):
                p=ctx.new_page()
                if mode=="narrow":
                    p.set_viewport_size(dict(width=320,height=480))
                for port in sites.values():
                    for theme in ("light","dark"):
                        visit(p,f"http://127.0.0.1:{port}/lab/variable-font/",worker,mode,theme)
                        lab(p)
                        require(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),mode,theme)
                p.close()
            ctx.close()
    (OUT/"conformity.json").write_text(json.dumps(rows,indent=2))
    require(len(rows)==24 and max(sum(e[0] for e in r['events']) for r in rows)<.1,
            "investigate layout shifts", OUT/"conformity.json")
    print("PASS 60 target visits, 24 Lab statesets, 24 shift probes")


if __name__=="__main__":
    run()
