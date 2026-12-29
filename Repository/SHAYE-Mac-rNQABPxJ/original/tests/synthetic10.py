"""Independent HTTP and mutation checks for the closed synthetic Astro profile."""
import json, sys, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen
from mimetypes import guess_type
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from synthetic10 import PIN, ROOT, ROUTES, build, graph, inputs, claims, authorize, digest, need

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
    reject(name,lambda:authorize(files|{name:files[name]+b"!"},uses,proof))
for change in ({"holder":""},{"revoked":True},{"profile":"DRAFT"},{"inventory":"bad"},
               {"expires":"2000-01-01"},{"approved":True},{"profile":"real"}):
    reject(str(change),lambda:authorize(files,uses,proof|change))
for key in uses:
    modified=uses.copy()
    del modified[key]
    reject(key,lambda:authorize(files,modified,proof))
reject("foreign",lambda:authorize(files|{"public/studio/index.html":b""},uses,proof))
site=build()
def verify():
    actual=graph(site)
    need(all(actual[k]==pin[k] for k in actual),"manifest")
for name in pin["outputs"]:
    path=site/name
    old=path.read_bytes()
    try:
        path.write_bytes(old+b'<!-- unapproved -->')
        reject(name,verify)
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
            need(digest(response.read())==h,"HTTP "+key)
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
                page.on("requestfinished",lambda request:finished.add(request.url.removeprefix(origin)))
                bad=[]
                blobs=[]
                def intercept(req):
                    url=req.request.url
                    key=url.removeprefix(origin)
                    if key not in allowed:
                        bad.append(url)
                        return req.abort()
                    seen.add(key)
                    req.continue_()
                if engine=="webkit":
                    def observe(req):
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
                page.on("pageerror",lambda e:bad.append(str(e)))
                page.on("response",lambda r:bad.append(r.url) if r.status>=400 else None)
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
                required.update(k for k in seen if k.endswith((".webp",".woff2")))
                for attempt in range(100):
                    if required<=finished: break
                    page.wait_for_timeout(50)
                need(not bad and required<=seen and required<=finished,(engine,route,bad,required-seen,required-finished))
                cases.append(dict(engine=engine,width=width,dpr=dpr,js=js,route=route,requests=sorted(seen),completed=sorted(required),internalBlobs=blobs))
                page.close()
            print(engine,width,len(cases),flush=True)
        browser.close()
    server.shutdown()
need(len(cases)==len(ROUTES)*9,"incomplete matrix")
out=dict(profile="SYNTHETIC_ONLY",release="HOLD",negatives=len(denied),cases=cases,
         pin=digest(PIN.read_bytes()),files=len(pin["outputs"]),edges=sum(map(len,pin["edges"].values())))
(ROOT/".local/full10.json").write_text(json.dumps(out,indent=2))
print("PASS",len(cases),len(denied))
