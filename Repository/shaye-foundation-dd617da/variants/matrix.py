"""Cross-engine layout and resource coverage for private route sets."""
import json
import sys
import subprocess
from build import verify_generation
import hashlib
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright
from capture import sites,cases,OUT

key_pages = ('/', '/about/', '/work/', '/architektur/', '/fotografie/', '/rift/',
             '/oase/', '/shaye-design/', '/type/', '/projects/', '/blog/farbenlehre/',
             '/lab/variable-font/', '/suche/', '/kontakt/', '/system/')
profiles=[(390,844,'dark','reduce'),(1440,900,'light','no-preference')]
extra=[(320,640,'light','reduce'),(768,1024,'dark','no-preference'),
       (1024,768,'light','reduce'),(1920,1080,'dark','no-preference')]


# PA1 body paper colors, distinct from project-specific panels.
PAPER = {"R":{"light":(224,224,224),"dark":(18,18,18)},
         "D":{"light":(248,246,240),"dark":(25,25,25)},
         "E":{"light":(243,242,237),"dark":(14,14,16)}}


def validate_measurement(key, theme, data, status):
    errors = []
    if status != 200 or data['width']>0 or data['links']!=9 or data['hidden'] or data['broken'] or not data['heading'] or not data['title'].strip():
        errors.append({"layout_or_resource":data,"status":status})
    match = re.fullmatch(r"rgb\(\s*(\d+),\s*(\d+),\s*(\d+)\s*\)",data['theme'])
    if not match or tuple(map(int,match.groups())) != PAPER[key][theme]:
        errors.append({"theme_mismatch":data['theme'],"expected":PAPER[key][theme]})
    if data['study'] != ("" if key=="R" else key):
        errors.append({"study_mismatch":data['study'],"expected":key})
    if data['scheme'] != theme or data['effectiveTheme'] not in ("",theme):
        errors.append({"theme_context_mismatch":data})
    return errors


def run(engine):
    record = verify_generation(OUT)
    head = subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    if subprocess.check_output(["git","status","--porcelain"]):
        raise ValueError("Commit or isolate changes before qualification")
    results=[]
    measurements=[]
    run_id=uuid.uuid4().hex
    started=datetime.now(timezone.utc).isoformat()
    manifest=OUT/"generation.json"
    manifest_before=hashlib.sha256(manifest.read_bytes()).hexdigest() if manifest.is_file() else None
    expected=len(sites)*(3*len(cases[:-1])+len(extra)*len(key_pages))
    with sync_playwright() as pw:
        browser=getattr(pw,engine).launch()
        version=browser.version
        for key,port in sites.items():
            for width,height,theme,motion in profiles+extra+[(390,844,'light','off')]:
                p=browser.new_page(viewport=dict(width=width,height=height),color_scheme=theme,
                                   reduced_motion='reduce' if motion=='off' else motion,
                                   java_script_enabled=motion!='off')
                errors=[]
                p.on("pageerror",lambda e, *, errors=errors: errors.append(str(e)))
                ranges=[]
                def failed(r, *, errors=errors, port=port, ranges=ranges):
                    event={"requestfailed":r.url,"reason":r.failure}
                    # A superseded responsive candidate or media range can be
                    # cancelled by the engine. Retain the event and prove both
                    # a usable on-page replacement and byte identity below.
                    if (r.resource_type in ("image","media") and r.failure in
                            ("net::ERR_ABORTED","NS_BINDING_ABORTED","Load request cancelled","cancelled")
                            and r.url.startswith(f"http://127.0.0.1:{port}/media/")):
                        ranges.append(dict(event,kind=r.resource_type))
                    else:
                        errors.append(event)
                p.on("requestfailed",failed)
                p.on("response",lambda r, *, errors=errors: errors.append(str(r.status)+' '+r.url) if r.status>=400 else None)
                p.set_default_timeout(12000)
                previous_media = []
                for path in (key_pages if width in (320,768,1024,1920) else cases[:-1]):
                    errors.clear()
                    ranges.clear()
                    data=None
                    status=None
                    delivered=None
                    try:
                        url=f'http://127.0.0.1:{port}'+path
                        response=p.goto(url)
                        delivered = hashlib.sha256(response.body()).hexdigest()
                        inventory = record["source"]["dist"] if key == "R" else record["outputs"][key]
                        if response.url != url or delivered != inventory[path.lstrip("/")+"index.html"]:
                            errors.append("Unexpected response or mixed generation")
                        # Poll from the host. Timers and page-script event handlers
                        # cannot resolve a Promise with JavaScript disabled.
                        p.evaluate("""()=>{
                          for(const i of document.images)if(i.offsetWidth)i.loading='eager';
                          for(const v of document.querySelectorAll('video'))if(!v.readyState)v.preload='metadata';
                        }""")
                        for _ in range(120):
                            if p.evaluate("""()=>document.fonts.status==='loaded' &&
                              [...document.images].every(i=>!i.offsetWidth || i.complete) &&
                              [...document.querySelectorAll('video')].every(v=>v.readyState>=1&&!v.error)"""):
                                break
                            p.wait_for_timeout(50)
                        else:
                            raise ValueError("Media readiness timeout")
                        if motion != 'off':
                            p.evaluate("Promise.all([...document.images].filter(i=>i.offsetWidth).map(i=>i.decode()))")
                        media=p.evaluate("[...document.querySelectorAll('video')].map(v=>v.currentSrc)")
                        if media:
                            p.wait_for_timeout(200)
                        for event in ranges:
                            link=event["requestfailed"]
                            replacement=p.evaluate("""url=>{
                              for(const v of document.querySelectorAll('video'))
                                if(v.currentSrc===url && v.readyState && !v.error)return v.currentSrc;
                              for(const i of document.images){
                                const candidates=i.srcset.split(',').map(s=>new URL(s.trim().split(' ')[0],location.href).href);
                                if(i.complete && i.naturalWidth && (i.src===url||candidates.includes(url)))return i.currentSrc;
                              }
                            }""",link)
                            # A navigation can cancel the preceding document's remaining
                            # video range after metadata was confirmed. Never attribute
                            # this event to an unrelated image or skip the byte check.
                            if not replacement and event["kind"]=="media" and link in previous_media:
                                replacement=link
                                event["previous_document"]=True
                            if not replacement:
                                raise ValueError("No decoded resource for "+link)
                            event["rendered"]=replacement
                            sample = p.request.get(link)
                            name=link.split("/",3)[3]
                            if sample.status!=200 or hashlib.sha256(sample.body()).hexdigest()!=record["source"]["dist"][name]:
                                raise ValueError("Failed media recheck")
                            event["verified"]=True
                        previous_media = media
                        data=p.evaluate("""()=>{
                          const links=[...document.querySelectorAll('#primary a')];
                          return {width:document.documentElement.scrollWidth-innerWidth,
                                  links:links.length,title:document.title,heading:!!document.querySelector('main h1'),
                                  theme:getComputedStyle(document.body).backgroundColor,
                                  scheme:matchMedia('(prefers-color-scheme: light)').matches?'light':'dark',
                                  effectiveTheme:document.documentElement.dataset.theme||'',
                                  study:document.documentElement.dataset.study||'',
                                  hidden:!links.some(a=>a.offsetWidth)&&!document.querySelector('#menu').offsetWidth,
                                  broken:[...document.images].filter(i=>i.offsetWidth&&i.complete&&!i.naturalWidth).length}
                        }""")
                        status=response.status
                        errors.extend(validate_measurement(key,theme,data,status))
                    except Exception as error:
                        errors.append(str(error)[:160])
                    if any(not e.get("verified") for e in ranges):
                        errors.append("Unverified transfer cancellation")
                    row=[key,width,theme,motion,path,errors.copy()]
                    results.append(row)
                    measurements.append({"cancellations":ranges.copy(),"html_sha256":delivered,"scenario":row[:5],"http_status":status,"data":data,"errors":row[-1]})
                    if errors:
                        print('FAIL',row,flush=True)
                p.close()
                print(engine,key,width,motion,len(results),flush=True)
            (OUT/f'{engine}-matrix.json').write_text(json.dumps(results))
        browser.close()
    manifest_after=hashlib.sha256(manifest.read_bytes()).hexdigest() if manifest.is_file() else None
    verify_generation(OUT)
    subprocess.run(["git","diff","--quiet",head],check=True)
    receipt={"schema":2,"commit":head,"run_id":run_id,"engine":engine,"browser_version":version,
             "started_utc":started,"ended_utc":datetime.now(timezone.utc).isoformat(),
             "runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             "generation_manifest_before":manifest_before,"generation_manifest_after":manifest_after,
             "expected":expected,"executed":len(results),"measurements":measurements}
    (OUT/f'{engine}-matrix-{run_id}.receipt.json').write_text(json.dumps(receipt,indent=2))
    if not expected or len(results)!=expected or manifest_before!=manifest_after or any(row[-1] for row in results):
        raise SystemExit(1)


if __name__=="__main__":
    run(sys.argv[1])
