"""Generate private comparison plates, never a public asset directory."""
import io
import hashlib
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright
from build import OUT

sites = {"R":4328,"D":4329,"E":4330}
cases = ["/" + p.relative_to("dist").as_posix().removesuffix("index.html")
         for p in sorted(Path("dist").rglob("index.html"))] + ["menu"]


def capture(key, wanted):
    from build import verify_generation
    record = verify_generation(OUT)
    generation = hashlib.sha256((OUT/"generation.json").read_bytes()).hexdigest()
    folder = OUT/"compare"/"pa2"/key
    folder.mkdir(parents=True,exist_ok=True)
    file = OUT/f"{key}.json"
    rows = json.loads(file.read_text()) if wanted and file.exists() else {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width, height in [(390,844),(1440,900)]:
            for scheme in ("light","dark"):
                page = browser.new_page(viewport=dict(width=width,height=height),device_scale_factor=1,
                                        color_scheme=scheme,locale="de-DE",reduced_motion="reduce")
                page.add_init_script("""window.jumps=0;new PerformanceObserver(l=>{
                    for(const e of l.getEntries()) if(!e.hadRecentInput)jumps+=e.value
                }).observe({type:'layout-shift',buffered:true})""")
                page.set_default_timeout(12000)
                for path in cases:
                    name = path.strip("/").replace("/","_") or "home"
                    if wanted and name not in wanted:
                        continue
                    ident = f"{width}-{scheme}-{name}"
                    url = "/" if path=="menu" else path
                    response = page.goto(f"http://127.0.0.1:{sites[key]}{url}")
                    if response.status != 200:
                        raise ValueError(url)
                    name_in_build = url.lstrip("/") + "index.html"
                    expected = record["source"]["dist"] if key == "R" else record["outputs"][key]
                    delivered = hashlib.sha256(response.body()).hexdigest()
                    if delivered != expected[name_in_build]:
                        raise ValueError(f"Mixed generation {key} {url}")
                    if path=="menu" and page.locator("#menu").is_visible():
                        page.locator("#menu").click()
                    page.evaluate("""async()=>{
                      await document.fonts.ready;
                      // Keep the responsive candidate stable when leaving native lazy mode.
                      const images=[...document.images].filter(i=>i.offsetWidth);
                      const sizes=images.map(i=>i.clientWidth);
                      await Promise.all(images.map((i,n)=>{
                        i.decoding='sync';i.sizes=sizes[n]+'px';i.loading='eager';return i.decode()
                      }));
                      document.querySelectorAll('video').forEach(v=>{v.pause();v.currentTime=0});
                    }""")
                    page.wait_for_timeout(90)
                    full = path!="menu"
                    data = page.screenshot(full_page=full,animations="disabled",type="jpeg",quality=90)
                    image = Image.open(io.BytesIO(data))
                    uniform=[]
                    if full:
                        for x,y,w,h,src in page.evaluate("""[...document.images].filter(i=>i.offsetWidth).map(i=>{
                          const r=i.getBoundingClientRect();return [r.left,r.top,r.width,r.height,i.getAttribute('src')]
                        })"""):
                            if w>40 and h>40 and y>=0 and y+h<=image.height+1:
                                crop=image.crop((x+4,y+4,x+w-4,y+h-4))
                                crop.thumbnail((90,90))
                                if sum(ImageStat.Stat(crop).stddev)<1:
                                    uniform.append(src)
                    image.thumbnail((width,16000))
                    image.save(folder/(ident+".webp"),quality=81,method=1)
                    rows[ident] = page.evaluate("""()=>({
                      overflow:document.documentElement.scrollWidth-innerWidth,
                      bad:[...document.images].filter(i=>i.offsetWidth&&!i.naturalWidth).length,
                      shift:jumps,height:document.documentElement.scrollHeight,
                      transfer:performance.getEntriesByType('resource').reduce((n,r)=>n+r.transferSize,0),
                      mode:document.documentElement.dataset.theme
                    })""")
                    rows[ident].update(uniform=uniform, build=generation, html=delivered,
                                       image=hashlib.sha256((folder/(ident+".webp")).read_bytes()).hexdigest(),
                                       browser=browser.version, utc=datetime.now(timezone.utc).isoformat())
                    print(ident,rows[ident],flush=True)
                file.write_text(json.dumps(rows,indent=2))
                page.close()
        browser.close()


if __name__=="__main__":
    capture(sys.argv[1],set(sys.argv[2:]))
