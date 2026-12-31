"""Use the project's verified browser zoom extension. Inspect Tab boundaries without scroll repairs."""
import json
from pathlib import Path
import tempfile
import sys
from playwright.sync_api import sync_playwright
from build import OUT
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tests"))
from focus_r06 import zoom_context,visit

rows=[]
with tempfile.TemporaryDirectory() as work,sync_playwright() as pw:
    ctx,worker=zoom_context(work,pw)
    for mode in ("narrow","text200","zoom200"):
        p=ctx.new_page()
        p.set_default_timeout(5000)
        if mode!="zoom200":
            p.set_viewport_size(dict(width=320 if mode=="narrow" else 768,height=430))
        for key in ("D","E"):
            for theme in ("light","dark"):
                for path,selector in [("","#primary a"),("suche/",".finder .row :is(input,select,button)"),
                                      ("rift/",".tester :is(input,select,button)"),
                                      ("architektur/",".modes button"),("about/","footer nav a")]:
                    visit(p,f"http://127.0.0.1:{4329 if key=="D" else 4330}/"+path,worker,mode,theme)
                    if not path:
                        if not p.locator("#primary").is_visible():
                            p.locator("#menu").click()
                        p.locator("#primary a").nth(2).evaluate("e=>e.textContent='Schriftgestaltung und experimentelle Typografie'")
                    targets=p.locator(selector)
                    targets.nth(-2).focus()
                    p.keyboard.press("Tab")
                    p.wait_for_timeout(80)
                    row=targets.last.evaluate("""e=>{
                      const r=e.getBoundingClientRect(),s=getComputedStyle(e);
                      const ring=parseFloat(s.outlineWidth)+parseFloat(s.outlineOffset);
                      const gap=Math.min(r.left,innerWidth-r.right,r.top,innerHeight-r.bottom)-ring;
                      return {visible:e===document.activeElement && e.matches(':focus-visible') && ring>0,
                       clear:e.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)),
                       gap:Math.floor(gap),overflow:document.documentElement.scrollWidth-innerWidth}
                    }""")
                    row.update(study=key,theme=theme,mode=mode,target=selector)
                    rows.append(row)
                    if row["overflow"] or row["gap"]<0 or not row["clear"] or not row["visible"]:
                        print("FAIL",row,flush=True)
        p.close()
    ctx.close()
(OUT/"focus-DE.json").write_text(json.dumps(rows,indent=2))
if len(rows)!=60 or any(r["overflow"] or r["gap"]<0 or not r["clear"] or not r["visible"] for r in rows):
    raise SystemExit(1)
print("PASS",len(rows))
