"""Loopback lab. Same throttling as lab07, private no-store, no inferred field values."""
from pathlib import Path
from statistics import median
import json
import sys
from playwright.sync_api import sync_playwright
from capture import OUT,sites
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from lab07 import profiles,observe

records=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for profile,(width,height,cpu,mbps,latency) in profiles.items():
        for route in ("","work/","state-of-the-x/","architektur/","rift/","oase/","shaye-design/"):
            for trial in range(3):
                for key,port in sites.items():
                    p=browser.new_page(viewport=dict(width=width,height=height),reduced_motion="reduce")
                    cd=p.context.new_cdp_session(p)
                    cd.send("Network.enable")
                    cd.send("Network.emulateNetworkConditions",dict(offline=False,latency=latency,
                            downloadThroughput=mbps*125000,uploadThroughput=1250000))
                    cd.send("Emulation.setCPUThrottlingRate",dict(rate=cpu))
                    p.add_init_script(observe)
                    response=p.goto(f'http://127.0.0.1:{port}/'+route)
                    if response.status!=200:
                        raise ValueError(route)
                    p.evaluate("document.fonts.ready")
                    p.wait_for_load_state("networkidle")
                    p.wait_for_timeout(300)
                    row=p.evaluate("""()=>({lcp:lab.lcp,cls:lab.cls,bytes:['navigation','resource'].flatMap(t=>
                        performance.getEntriesByType(t)).reduce((n,r)=>n+r.transferSize,0)})""")
                    row.update(profile=profile,route=route,trial=trial,site=key)
                    records.append(row)
                    p.close()
            print(profile,route,len(records),flush=True)
    browser.close()
(OUT/'performance.json').write_text(json.dumps(records,indent=2))
if len(records)!=126 or any(not r['lcp'] or not r['bytes'] or r['cls'] is None for r in records):
    raise ValueError("incomplete")
for profile in profiles:
    for key in sites:
        sample=[r for r in records if r['profile']==profile and r['site']==key]
        print(profile,key,{m:round(median(r[m] for r in sample),3) for m in ['lcp','cls','bytes']},
              'peak',max((r['cls'],r['route']) for r in sample))
