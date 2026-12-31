"""Test grants live here only. No private inputs."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from snapshot import ROOT,plan,assemble,sha,need,digest
from synthetic10 import ROUTES,inputs

files=inputs()
db=json.loads(files["catalog.json"])
content={Path(k).stem:json.loads(v) for k,v in files.items() if k.startswith("content/")}
assets={k[6:]:v for k,v in files.items() if k.startswith("public/")}
denied=[]
def reject(label,fn):
    try: fn()
    except ValueError: denied.append(label)
    else: raise RuntimeError(label)
def trial(routes,downloads=()):
    bundle,m=plan(db,content,routes,assets,downloads)
    grant=dict(scope="SYNTHETIC_ONLY",snapshot=sha(m),approved=m["uses"],revoked=False,expires="2099-01-01")
    trust=sha(grant)
    for k,v in dict(scope="real",snapshot="",approved={},revoked=True,expires="2000-01-01").items():
        bad=dict(grant,**{k:v})
        reject(k,lambda *, bad=bad:assemble(bundle,m,bad,sha(bad)))
    reject("trust",lambda:assemble(bundle,m,grant,""))
    reject("extra",lambda:assemble(dict(bundle,extra=b""),m,grant,trust))
    site,report=assemble(bundle,m,grant,trust)
    need(b"FIXTURE-EVIDENCE" not in b"".join(p.read_bytes() for p in site.rglob("*.html")),"private evidence")
    return dict(snapshot=sha(m),uses=len(m["uses"]),**report)

small=ROUTES-{"/projects/glide-to-do/","/blog/","/blog/farbenlehre/","/lab/","/lab/variable-font/"}
reject("protected",lambda:plan(db,content,small|{"/studio/"},assets))
reject("missing pairing",lambda:plan(db,content,small-{"/opaque/"},assets))
reject("draft",lambda:plan(db,content,ROUTES|{"/lab/"},assets))
a=trial(small)
p=content["projects"][0]
asset=db["pages"][0]["images"][0]
db["shots"][p["id"]]=asset
h=db["media"][asset]["sha256"]
p["screenshots"]=[dict(repo="n05a-design/"+p["id"],path="fixture.webp",commit=p["head"],blobSha=p["head"],sha256=h)]
p["marketing"]=dict(editorial="ready",version="fixture",purpose="Demo",audience="Demo",role="Test",short="Demo",
 description="Test",limitations="Test",materials=[h],verifiedHead=p["head"],screenshotVersion="fixture",
 linksChecked=True,linkEvidence="FIXTURE-EVIDENCE")
w=dict(employer="Fixture",period="Test",context="Test",role="Test",contribution="Test",editorial="ready",
       audience="application",confidentialityChecked=True,employerEvidence="FIXTURE-EVIDENCE")
db["pages"][0]["professional"]=w
reject("application",lambda:plan(db,content,ROUTES,assets))
w["audience"]="portfolio"
download=dict(title="Test",bytes=b"Test",sha256=digest(b"Test"),rights="cleared")
reject("restricted",lambda:plan(db,content,ROUTES,assets,[dict(download,rights="restricted")]))
b=trial(ROUTES,[download])
out=dict(subset=a,extended=b,denied=denied,release="HOLD")
(ROOT/".local/delta-snapshot.json").write_text(json.dumps(out))
print(len(a["edges"]),len(b["edges"]),len(denied))
