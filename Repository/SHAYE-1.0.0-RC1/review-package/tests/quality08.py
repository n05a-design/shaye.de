"""Measure selected image resolution and attribute layout movement in the private preview."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import json, statistics, math
from PIL import Image

out = Path(".local")
report = {"samples": [], "lab": []}
for stage in ("before", "after"):
    raw = json.loads((out / f"lab-{stage}.json").read_text())["rows"]
    for p, u, c in sorted({(x["profile"], x["route"], x["cache"]) for x in raw}):
        row = dict(stage=stage, profile=p, route=u, cache=c)
        for key in ["transferSize", "encodedBodySize", "lcp", "cls", "themeFrameMs"]:
            values = sorted(
                x[key]
                for x in raw
                if (x["profile"], x["route"], x["cache"]) == (p, u, c)
            )
            if len(values) != 3:
                raise ValueError("scope")
            row[key] = dict(
                samples=values,
                median=statistics.median(values),
                p75=statistics.quantiles(values, n=4, method="inclusive")[2],
                maximum=max(values),
            )
        report["lab"].append(row)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for d in [1, 2]:
        for slug in ["work", "architektur"]:
            p = b.new_page(
                device_scale_factor=d,
                viewport={"width": 1440, "height": 900},
                reduced_motion="reduce",
            )
            p.add_init_script(
                """window.shifts=[];new PerformanceObserver(l=>{for(let e of l.getEntries())if(!e.hadRecentInput) shifts.push([e.value,e.sources.map(s=>[s.node?.nodeName,s.node?.className,s.previousRect.y,s.currentRect.y])])}).observe({type:'layout-shift',buffered:true})"""
            )
            cd = p.context.new_cdp_session(p)
            cd.send("Network.enable")
            cd.send(
                "Network.emulateNetworkConditions",
                dict(
                    offline=False,
                    latency=20,
                    downloadThroughput=3750000,
                    uploadThroughput=1250000,
                ),
            )
            cd.send("Emulation.setCPUThrottlingRate", dict(rate=2))
            r = p.goto("http://127.0.0.1:4328/" + slug + "/", wait_until="networkidle")
            if r.status != 200 or "0.9.4" not in p.locator("footer").inner_text():
                raise RuntimeError("preview")
            w, path = p.locator("main img").first.evaluate(
                "e=>[e.getBoundingClientRect().width,new URL(e.currentSrc).pathname]"
            )
            f = Path("dist") / path.lstrip("/")
            with Image.open(f) as im:
                width = im.width
            p.locator("main img").first.screenshot(path=out / f"{slug}{d}.png")
            report["samples"].append(
                dict(
                    slug=slug,
                    dpr=d,
                    cache=r.headers.get("cache-control"),
                    shifts=p.evaluate("shifts"),
                    css=w,
                    pixels=width,
                    bytes=f.stat().st_size,
                )
            )
            p.close()
    b.close()
(out / "quality08.json").write_text(json.dumps(report, indent=2))
print(report["samples"])
