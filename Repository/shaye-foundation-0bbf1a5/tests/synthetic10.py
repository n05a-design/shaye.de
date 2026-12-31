"""Independent HTTP and mutation checks for the closed synthetic Astro profile."""
import json, sys, threading, uuid, subprocess
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen
from mimetypes import guess_type
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from synthetic10 import PIN, ROOT, ROUTES, graph, inputs, claims, authorize, digest, need

from evidence10 import qualify, case_id, sha
run=str(uuid.uuid4())
http={}
resources={}
pin=json.loads(PIN.read_bytes())
files=inputs()
uses=claims(files)
proof=pin["authority"]
authorize(files,uses,proof)
denied=[]
def reject(name,fn):
    try:
        fn()
    except ValueError:
        denied.append(name)
        return
    raise RuntimeError("accepted "+name)

for name in files:
    reject("input:"+name,lambda *, name=name:authorize(files|{name:files[name]+b"!"},uses,proof))
for change in ({"holder":""},{"revoked":True},{"profile":"DRAFT"},{"inventory":"bad"},
               {"expires":"2000-01-01"},{"approved":True},{"profile":"real"}):
    reject("authority:"+("real" if change.get("profile")=="real" else next(iter(change))),lambda *, change=change:authorize(files,uses,proof|change))
for key in uses:
    modified=uses.copy()
    del modified[key]
    reject("use:"+key,lambda *, modified=modified:authorize(files,modified,proof))
reject("foreign",lambda:authorize(files|{"public/studio/index.html":b""},uses,proof))
run_output = subprocess.check_output(["node", "scripts/release.mjs", "--synthetic"], cwd=ROOT, text=True)
site = Path(run_output.splitlines()[-1])
manifest = json.loads((site.parent/"manifest.json").read_bytes())
need(manifest == dict(profile="SYNTHETIC_ONLY", release="HOLD", design="E",
                      pin=digest(PIN.read_bytes()), **graph(site)), "adapter manifest")
def verify():
    actual=graph(site)
    need(all(actual[k]==pin[k] for k in actual),"manifest")
for name in pin["outputs"]:
    path=site/name
    old=path.read_bytes()
    try:
        path.write_bytes(old+b'<!-- unapproved -->')
        reject("output:"+name,verify)
    finally:
        path.write_bytes(old)
verify()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        key=self.path[1:]+("index.html" if self.path in ROUTES else "")
        if key not in pin["outputs"]: return self.send_error(404)
        data=(site/key).read_bytes()
        if key.endswith(".webm") and "Range" in self.headers:
            first,last=self.headers["Range"].removeprefix("bytes=").split("-")
            start=int(first or 0)
            end=min(int(last or len(data)-1),len(data)-1)
            if not 0<=start<=end: return self.send_error(416)
            self.send_response(206)
            self.send_header("Content-Range",f"bytes {start}-{end}/{len(data)}")
            data=data[start:end+1]
        else:
            self.send_response(200)
        self.send_header("Accept-Ranges","bytes")
        self.send_header("Content-Type","text/html; charset=utf-8" if key.endswith(".html") else
                         "video/webm" if key.endswith(".webm") else "text/javascript" if key.endswith(".js") else guess_type(key)[0] or "application/octet-stream")
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Content-Security-Policy","default-src 'self'; img-src 'self' data:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'")
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(data)

cases=[]
with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server,sync_playwright() as pw:
    origin="http://127.0.0.1:"+str(server.server_port)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    for key,h in pin["outputs"].items():
        with urlopen(origin+"/"+key.removesuffix("index.html")) as response:
            http[key]=digest(response.read())
            need(http[key]==h,"HTTP "+key)
    from urllib.error import HTTPError
    for route in sorted(ROUTES):
        with urlopen(origin+route+"index.html") as response:
            need(digest(response.read()) == pin["outputs"][route[1:]+"index.html"], "direct document")
    for route in ("/unknown/", "/lab/", "/system/", "/studio/", "/variants/", "/.local/catalog.json"):
        try:
            urlopen(origin+route)
        except HTTPError as error:
            need(error.code==404, route)
        else:
            raise ValueError("unexpected route "+route)
    video = next(k for k in pin["outputs"] if k.endswith(".webm"))
    from urllib.request import Request
    with urlopen(Request(origin+"/"+video, headers={"Range":"bytes=0-31"})) as response:
        need(response.status == 206 and response.read() == (site/video).read_bytes()[:32], "video range")
    for engine in ("webkit","chromium","firefox"):
        browser=getattr(pw,engine).launch()
        for width,dpr,js in ((360,2,True),(1440,1,True),(768,1,False)):
            for route in sorted(ROUTES):
                print(engine,width,route,flush=True)
                page=browser.new_page(viewport=dict(width=width,height=850),device_scale_factor=dpr,
                                      java_script_enabled=js,service_workers="block")
                allowed={route,*pin["edges"][route]}
                seen=set()
                finished=set()
                failed=[]
                pending=set()
                def start(request, *, pending=pending, seen=seen):
                    if request.url.startswith(origin+"/"):
                        pending.add(request)
                        seen.add(request.url[len(origin):])
                def fail(request, *, failed=failed, pending=pending):
                    if request in pending:
                        failed.append(request.url[len(origin):])
                        pending.discard(request)
                page.on("request",start)
                page.on("requestfailed",fail)
                page.on("requestfinished",pending.discard)
                page.on("requestfinished",lambda request, *, finished=finished:finished.add(request.url.removeprefix(origin)))
                bad=[]
                blobs=[]
                def intercept(req, *, allowed=allowed, bad=bad, seen=seen):
                    url=req.request.url
                    key=url.removeprefix(origin)
                    if key not in allowed:
                        bad.append(url)
                        return req.abort()
                    seen.add(key)
                    req.continue_()
                if engine=="webkit":
                    def observe(req, *, allowed=allowed, bad=bad, blobs=blobs, route=route, seen=seen):
                        if (route=="/oase/" and req.url.startswith("blob:"+origin+"/")
                            and req.resource_type=="image"):
                            blobs.append(req.resource_type)
                            return
                        key=req.url.removeprefix(origin)
                        if key not in allowed: bad.append(req.url)
                        seen.add(key)
                    page.on("request",observe)
                else:
                    page.route("**/*",intercept)
                page.on("pageerror",lambda e, *, bad=bad:bad.append(str(e)))
                page.on("response",lambda r, *, bad=bad:bad.append(r.url) if r.status>=400 else None)
                page.goto(origin+route,wait_until="domcontentloaded",timeout=12000)
                if js:
                    page.evaluate("Promise.race([Promise.all(Array.from(document.fonts,f=>f.load())),new Promise((_,fail)=>setTimeout(()=>fail(Error('fonts')),5000))])")
                page.evaluate("Array.from(document.images,i=>{i.loading='eager'})")
                for attempt in range(100):
                    missing=page.evaluate("""Array.from(document.images)
                        .filter(i=>(i.hasAttribute('src') || i.hasAttribute('srcset')) && !i.naturalWidth)
                        .map(i=>i.currentSrc || i.src)""")
                    if not missing: break
                    page.wait_for_timeout(50)
                need(not missing,(engine,route,missing,bad))
                if js:
                    for url in allowed:
                        if url.endswith(".woff2"): need(url in seen,(route,"missing font",url))
                required={route}|{k for k in allowed if k.endswith(".css") or (js and k.endswith(".js"))}
                page.wait_for_load_state("networkidle",timeout=12000)
                for attempt in range(100):
                    if not pending and seen<=finished: break
                    page.wait_for_timeout(50)
                required.update(k for k in seen if k.endswith((".webp",".woff2",".js")))
                need(not pending and not failed and seen<=finished,(engine,route,failed,seen-finished))
                need(not bad and required<=seen and required<=finished,(engine,route,bad,required-seen,required-finished))
                cases.append(dict(engine=engine,width=width,dpr=dpr,js=js,route=route,requests=sorted(seen),completed=sorted(seen),internalBlobs=blobs))
                resources[case_id(cases[-1])]=dict(required=sorted(required),optional=sorted(seen-required),failed=failed)
                page.close()
            print(engine,width,len(cases),flush=True)
        browser.close()
    server.shutdown()
need(len(cases)==len(ROUTES)*9,"incomplete matrix")
out=dict(run=run,http=http,resources=resources,denied=denied,profile="SYNTHETIC_ONLY",release="HOLD",negatives=len(denied),cases=cases,
         pin=digest(PIN.read_bytes()),files=len(pin["outputs"]),edges=sum(map(len,pin["edges"].values())))
receipt=dict(run=run,report=sha(out),runner=digest(Path(__file__).read_bytes()))
qualify(ROOT,out,receipt,uses)
evidence_dir = ROOT / ".local" / ("oda02-" + run)
evidence_dir.mkdir()
for name,value in [("synthetic10",out),("receipt10",receipt)]:
    (evidence_dir/(name+".json")).write_text(json.dumps(value,indent=2))
print(evidence_dir)
print("PASS",len(cases),len(denied))
