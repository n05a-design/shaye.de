"""Audit each instance in the private E tree. CDP states complement real pointer captures."""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve()
base = sys.argv[2]
routes = json.loads((root / "private-manifest.json").read_bytes())["snapshot"]["routes"]
selector = "a[href],button,input,textarea,select,summary,[data-axis-demo]"
measure = """nodes => nodes.map(e=>{
 const t = e.querySelector('[data-title],.signoff-word,.callout-word') || e;
 const c = e.querySelector('.flw-cap') || t, s=getComputedStyle(t), f=getComputedStyle(c);
 const img=e.querySelector('img');
 return {color:s.color,background:s.backgroundColor,line:s.textDecorationLine,decoration:s.textDecorationStyle,
 axes:f.fontVariationSettings,bodyAxes:s.fontVariationSettings,duration:f.transitionDuration,
 easing:f.transitionTimingFunction,align:s.textAlign,size:f.fontSize,outline:getComputedStyle(e).outlineStyle,shadow:getComputedStyle(e).boxShadow,
 fit:img && getComputedStyle(img).objectFit};
})"""
inventory = """nodes => nodes.map(e=>({
 tag:e.tagName,semantic:e.getAttribute('role')||e.type||e.tagName,
 name:e.getAttribute('aria-label')||e.innerText?.trim().slice(0,65)||e.name,
 target:e.getAttribute('href'),component:[e.parentElement.className,e.className,e.id].join('/'),
 role:e.dataset.ui||e.dataset.axisDemo||e.id||e.closest('.modes,.switch,.filters,.tester,dialog')?.className||e.type||e.tagName,
 current:e.getAttribute('aria-current')||e.getAttribute('aria-pressed'),disabled:!!e.disabled,
 visible:!!e.getClientRects().length
}))"""
typography = """()=>[...document.querySelectorAll('h1,h2,h3,p,li,blockquote,dd,figcaption,.result-summary')].filter(e=>e.getClientRects().length).map(e=>{
 const s=getComputedStyle(e);
 return {tag:e.tagName,component:e.parentElement.className+' / '+e.className,text:e.innerText.slice(0,60),
 family:s.fontFamily,axes:s.fontVariationSettings,align:s.textAlign,size:s.fontSize,line:s.lineHeight}
})"""
issues = []
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(
        viewport={"width": 1366, "height": 920}, reduced_motion="no-preference"
    )
    cdp = page.context.new_cdp_session(page)
    cdp.send("DOM.enable")
    cdp.send("CSS.enable")
    for theme in ("dark", "light"):
        page.emulate_media(color_scheme=theme)
        result = {}
        for route in routes:
            page.goto(base + route)
            page.evaluate("document.fonts.ready")
            rows = page.eval_on_selector_all(selector, inventory)
            # A wrapper inserted by the renderer must not acquire metadata or CTA styles.
            assert page.eval_on_selector_all(
                '[data-title] .flw-wrap',
                """els=>els.every(e=>{
                  const wrapper=getComputedStyle(e), title=getComputedStyle(e.closest('[data-title]'));
                  return wrapper.fontSize===title.fontSize && wrapper.fontFamily===title.fontFamily &&
                         wrapper.textDecorationLine==='none'
                })""",
            ), route
            copy = page.evaluate(typography)
            result[route] = {"controls": rows, "typography": copy}
            for block in copy:
                if block["tag"] in ("P", "LI", "DD", "BLOCKQUOTE") and block[
                    "align"
                ] not in ("start", "left"):
                    issues.append([theme, route, block])
            doc = cdp.send("DOM.getDocument")["root"]["nodeId"]
            ids = cdp.send(
                "DOM.querySelectorAll", {"nodeId": doc, "selector": selector}
            )["nodeIds"]
            for state in ("rest", "hover", "focus-visible", "active"):
                if state != "rest":
                    for node in ids:
                        cdp.send(
                            "CSS.forcePseudoState",
                            {"nodeId": node, "forcedPseudoClasses": [state]},
                        )
                page.evaluate(
                    "void document.body.offsetWidth;document.getAnimations().filter(a=>a.transitionProperty).forEach(a=>a.finish())"
                )
                assert page.eval_on_selector_all(
                    '[data-ui=title]:has([data-title])',
                    "els=>els.every(e=>getComputedStyle(e).textDecorationLine==='none')",
                ), (route, state, "duplicate title underline")
                for entry, observation in zip(
                    rows, page.eval_on_selector_all(selector, measure), strict=True
                ):
                    entry[state] = observation
                    if state == "rest" or entry["role"] not in (
                        "primary",
                        "text",
                        "title",
                        "sample",
                    ):
                        continue
                    normal = entry["rest"]
                    if (
                        observation["color"] == normal["color"]
                        or ("underline" in observation["line"]) != (entry["role"] != "sample")
                        or (
                            entry["role"] == "title"
                            and '"wdth" 90' not in observation["axes"]
                        )
                        or (
                            entry["role"] == "primary"
                            and observation["background"] == normal["background"]
                        )
                    ):
                        issues.append(
                            [
                                theme,
                                route,
                                state,
                                entry["component"],
                                entry["name"],
                                normal,
                                observation,
                            ]
                        )
        (root / f"roles-{theme}.json").write_text(
            json.dumps(result, ensure_ascii=False)
        )
    browser.close()
print(json.dumps(issues, ensure_ascii=False, indent=2))
if issues or len(routes) != 44:
    raise SystemExit(1)
