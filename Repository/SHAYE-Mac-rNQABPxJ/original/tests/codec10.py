"""Run after distribution08, even when playback blocks the full release gate."""
import gzip, json, sys
from pathlib import Path
from release09 import verify, verify_transport, need
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from public08 import PROFILE, transport_gzip, digest

folder=Path(sys.argv[1])
d=json.loads((folder/"distribution08.json").read_bytes())
site=Path((folder/"qualified08").read_text())
verify_transport(".",folder=folder)
count=0
for section in ("browser","responsive"):
    for case in d[section]:
        for t in case["transfers"]:
            if t["encoding"]!="gzip": continue
            key=t["path"][1:]+("index.html" if t["path"].endswith("/") else "")
            raw=(site/key).read_bytes()
            if key.endswith(".html"): raw=raw.replace(b"https://portfolio.invalid",b"https://stage.invalid")
            wire=transport_gzip(raw)
            need(wire[:10].hex()=="1f8b08000000000002ff" and gzip.decompress(wire)==raw
                 and digest(wire)==t["responseHash"] and len(wire)==t["size"],key)
            count+=1
need(count>0,"empty gzip scope")
for field,value in (("gzipProfile",None),("gzipProfile",PROFILE+"-other"),("playback",{})):
    try: verify_transport(".",data=d|{field:value},folder=folder)
    except ValueError: continue
    raise RuntimeError(field)
try: verify(".",data=d|{"playback":d["playback"]|{"webkit":"BLOCKED"}},folder=folder)
except ValueError as exc: need(str(exc)=="missing WebM playback","unexpected error")
else: raise RuntimeError("blocked playback accepted")
print("PASS",count,PROFILE,"transport only",d["playback"])
