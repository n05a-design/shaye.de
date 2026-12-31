"""Private laboratory controls. Network conditions match the desktop profile."""

from pathlib import Path
import json, hashlib
from PIL import Image
from playwright.sync_api import sync_playwright

base = Path(".local")
db = json.loads((base / "catalog.json").read_text())
m = db["media"][next(p for p in db["pages"] if p["slug"] == "architektur")["images"][0]]
p = Path((base / "source").read_text().strip()) / "snapshot/2026-12-25" / m["original"]
if hashlib.sha256(p.read_bytes()).hexdigest() != m["sha256"]:
    raise ValueError("original")
with Image.open(p) as im:
    source = im.size
sizes = [s["width"] for s in m["sizes"]]
if max(sizes) > source[0]:
    raise ValueError("upscale")
report = dict(source=source, asset=m["id"], sha256=m["sha256"], widths=sizes, runs=[])
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for trial in range(3):
        for mode in ["normal", "no-fonts", "no-client", "neither"]:
            page = b.new_page(
                viewport=dict(width=1440, height=900), reduced_motion="reduce"
            )
            c = page.context.new_cdp_session(page)
            c.send("Network.enable")
            c.send(
                "Network.emulateNetworkConditions",
                dict(
                    offline=False,
                    latency=20,
                    downloadThroughput=3750000,
                    uploadThroughput=1250000,
                ),
            )
            c.send("Emulation.setCPUThrottlingRate", dict(rate=2))
            blocked = []

            def on_request(route, *, blocked=blocked, mode=mode):
                typ = route.request.resource_type
                if (typ == "font" and mode in ["no-fonts", "neither"]) or (
                    typ == "script" and mode in ["no-client", "neither"]
                ):
                    blocked.append(typ)
                    route.abort()
                else:
                    route.continue_()

            page.route("**/*", on_request)
            page.add_init_script(
                """window.events=[];new PerformanceObserver(l=>{for(let e of l.getEntries())if(!e.hadRecentInput) events.push({ms:e.startTime,value:e.value,sources:e.sources.map(s=>[s.node?.nodeName,s.node?.parentElement?.className,s.previousRect.y,s.currentRect.y])})}).observe({type:'layout-shift',buffered:true})"""
            )
            resp = page.goto("http://127.0.0.1:4328/rift/", wait_until="networkidle")
            page.wait_for_timeout(300)
            if (
                resp.status != 200
                or set(blocked)
                != {
                    "normal": set(),
                    "no-fonts": {"font"},
                    "no-client": {"script"},
                    "neither": {"script", "font"},
                }[mode]
            ):
                raise RuntimeError("control")
            events = page.evaluate("events")
            report["runs"].append(
                dict(
                    mode=mode,
                    trial=trial,
                    blocked=blocked,
                    events=events,
                    total=sum(e["value"] for e in events),
                )
            )
            page.close()
    b.close()
(base / "rift09.json").write_text(json.dumps(report, indent=2))
