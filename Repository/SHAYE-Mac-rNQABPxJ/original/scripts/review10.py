"""Build the R10 offline review only. No private catalog, rights or release ZIP."""
from pathlib import Path
import hashlib,io,json,subprocess,zipfile
from review import scan_source_for_privacy
from synthetic10 import PIN, ROOT, digest, need, read_tree

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)

def bundle():
    local=ROOT/".local"
    run=local/"r10-final"
    allowed={"AGENTS.md","README.md","ARCHITECTURE.md","ROADMAP.md","PROJECT_STATE.md",
        "CHANGELOG.md","LICENSING.md","THIRD_PARTY_NOTICES.md","requirements.txt",
        "astro.config.mjs","tsconfig.json","package.json","package-lock.json","content/publication.json"}
    docs="ABNAHME-0.9.0.md RELEASE-0.9.0.md FORTSETZUNG-1.0.0.md FINDINGS-0.9.0.csv GLIDE_TRANSFER.csv glide_sources.json DESIGN_RICHTLINIEN.md DOKUMENTENPFLEGE.md ENTSCHEIDUNGEN.md STUDIO_ARCHITECTURE.md FELDER.md OWNER-0.9.0.html GATES-0.9.0.md".split()
    allowed.update("docs/"+d for d in docs)
    head=git("rev-parse","HEAD").decode().strip()
    tracked=git("ls-tree","-r","--name-only",head).decode().splitlines()
    need(allowed<=set(tracked),"missing review sources")
    allowed.update(k for k in tracked if k.startswith((".agents/skills/",".claude/skills/","src/","scripts/","tests/","studio/","design/")))
    names=sorted(allowed)
    stream=io.BytesIO(subprocess.check_output(["git","cat-file","--batch"],cwd=ROOT,
        input="".join(head+":"+k+"\n" for k in names).encode()))
    files={}
    for k in names:
        _,kind,size=stream.readline().split()
        need(kind==b"blob","source type")
        files[k]=stream.read(int(size))
        need(stream.read(1)==b"\n","source framing")
    need(not git("status","--porcelain"),"commit the reviewed sources first")
    pin=json.loads(PIN.read_bytes())
    for k,data in read_tree(ROOT/"fixture").items():
        need(pin["inputs"].get(k)==digest(data),"unexpected fixture")
        files["fixture/"+k]=data
    for k,h in pin["inputs"].items():
        if k.startswith(("content/","public/")) or k=="catalog.json":
            need(digest(files["fixture/"+k])==h,k)
        if k.startswith("src/") and k!="src/render.ts": need(digest(files[k])==h,k)
    for k,path in {"synthetic10.json":local/"full10.json","distribution08.json":run/".local/distribution08.json",
                   "rollout09.json":run/".local/rollout09.json","transport.json":run/"probes.json",
                   "routes08.json":run/"routes08.log","glide.json":local/"glide-compare10.json"}.items():
        files["review/"+k]=json.dumps(json.loads(path.read_bytes()),ensure_ascii=False,sort_keys=True,indent=2).encode()
    report=json.loads(files["review/synthetic10.json"])
    need(report["pin"]==digest(PIN.read_bytes()) and len(report["cases"])==180 and report["release"]=="HOLD","test report")
    files["REVIEW_README.md"]=f"""# SHAYE · R10 · HOLD
Lokaler SHA-256-Commit {head}. Keine reale Distribution. Einstieg in docs/FORTSETZUNG-1.0.0.md.
Nur synthetische Fixtures. In einem leeren Verzeichnis entpacken, lokale Python-3.12-Umgebung mit requirements.txt,
Playwright Chromium, WebKit und Firefox sowie Node 26 und npm ci --ignore-scripts vorbereiten.
.local als leeres Verzeichnis anlegen. python -BO tests/synthetic10.py prüft das fixierte Profil neu.
python -B tests/test_group_owner_register.py und python -BO tests/projection09.py prüfen die Auswahl.
Private Builds, URL-Rohdaten, Owner-Dateien und Produktionspakete sind bewusst ausgeschlossen.
review/ enthält Messungen dieses Windows-Laufs. WebKit-Video BLOCKED, keine neue Gesamtquittung.
""".encode()
    for k,data in files.items():
        if k.startswith("fixture/public/"): continue
        hits=scan_source_for_privacy(k,data.decode("utf8"))
        need(not hits,"privacy "+k)
    files["SHA256SUMS.txt"]="".join(digest(files[k])+"  "+k+"\n" for k in sorted(files)).encode()
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as archive:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name)
            info.create_system=3
            info.external_attr=0o100600<<16
            archive.writestr(info,data)
    result=buf.getvalue()
    with zipfile.ZipFile(io.BytesIO(result)) as archive:
        need(archive.namelist()==sorted(files) and all(archive.read(k)==v for k,v in files.items()),"zip drift")
    return result,head,len(files)-1

if __name__=="__main__":
    data,head,n=bundle()
    target=ROOT/".local"/("SHAYE-R10-"+head[:12]+"-HOLD.zip")
    if target.exists(): need(target.read_bytes()==data,"existing artifact differs")
    else:
        with target.open("xb") as f: f.write(data)
    print(target.name,n,digest(data))
