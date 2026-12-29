"""Loopback-only lab. Serve immutable copies of the private build with a controlled cache."""

import json, sys, threading, statistics
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from playwright.sync_api import sync_playwright

profiles = {"mobile": (390, 844, 4, 10, 60), "desktop": (1440, 900, 2, 30, 20)}
routes = [
    "/architektur/",
    "/rift/",
    "/digitale-skulptur/",
    "/state-of-the-x/",
    "/work/",
]


class Lab(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "private, max-age=600")
        super().end_headers()

    def log_message(self, *args):
        pass

    def list_directory(self, path):
        self.send_error(403)


observe = """window.lab={lcp:null,cls:null};
new PerformanceObserver(l=>{for(let e of l.getEntries())lab.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});
if(PerformanceObserver.supportedEntryTypes.includes('layout-shift')){
lab.cls=0;let start=-Infinity,last=-Infinity,sum=0;
new PerformanceObserver(l=>{for(let e of l.getEntries())if(!e.hadRecentInput){
if(e.startTime-last>=1000||e.startTime-start>=5000){sum=0;start=e.startTime}
last=e.startTime;sum+=e.value;lab.cls=Math.max(lab.cls,sum)}}).observe({type:'layout-shift',buffered:true})}"""


def main(stage):
    if stage not in ["before", "after"]:
        raise ValueError(stage)
    rows = []
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), partial(Lab, directory="dist")) as http,
        sync_playwright() as pw,
    ):
        threading.Thread(target=http.serve_forever, daemon=True).start()
        b = pw.chromium.launch()
        for profile, (width, height, cpu, mbps, latency) in profiles.items():
            for route in routes:
                for repeat in range(3):
                    p = b.new_page(
                        viewport=dict(width=width, height=height),
                        reduced_motion="reduce",
                    )
                    c = p.context.new_cdp_session(p)
                    c.send("Network.enable")
                    c.send(
                        "Network.emulateNetworkConditions",
                        dict(
                            offline=False,
                            latency=latency,
                            downloadThroughput=mbps * 125000,
                            uploadThroughput=1250000,
                        ),
                    )
                    c.send("Emulation.setCPUThrottlingRate", dict(rate=cpu))
                    p.add_init_script(observe)
                    for cache in ["cold", "warm"]:
                        response = p.goto(
                            f"http://127.0.0.1:{http.server_port}" + route
                        )
                        if response.status != 200:
                            raise RuntimeError(route)
                        p.evaluate("document.fonts.ready")
                        p.wait_for_load_state("networkidle")
                        p.wait_for_timeout(300)
                        metrics = p.evaluate("""()=>{let entries=['navigation','resource'].flatMap(t=>performance.getEntriesByType(t)).filter(e=>e.name.startsWith(location.origin+'/'));
        const total=k=>entries.every(e=>Number.isFinite(e[k]))?entries.reduce((a,e)=>a+e[k],0):null;
        return {...lab,transferSize:total('transferSize'),encodedBodySize:total('encodedBodySize'),count:entries.length,resources:entries.map(e=>[new URL(e.name).pathname,e.transferSize??null,e.encodedBodySize??null])}}""")
                        p.evaluate(
                            """()=>document.querySelector('#theme').addEventListener('click',e=>requestAnimationFrame(()=>requestAnimationFrame(()=>window.delay=performance.now()-e.timeStamp)),{once:true})"""
                        )
                        p.locator("#theme").click()
                        p.wait_for_function("window.delay!==undefined")
                        rows.append(
                            dict(
                                profile=profile,
                                route=route,
                                repeat=repeat,
                                cache=cache,
                                themeFrameMs=p.evaluate("delay"),
                                **metrics,
                            )
                        )
                    p.context.close()
                print(profile, route, flush=True)
        b.close()
        http.shutdown()
    if len(rows) != 60:
        raise RuntimeError("missing runs")
    Path(".local/lab-" + stage + ".json").write_text(
        json.dumps(dict(profiles=profiles, rows=rows, chromium=b.version), indent=2)
    )


if __name__ == "__main__":
    main(sys.argv[1])
