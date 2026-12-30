"""Build the R10 offline review only. No private catalog, rights or release ZIP."""
from pathlib import Path
import hashlib,io,json,subprocess,zipfile
from review import scan_source_for_privacy
from synthetic10 import PIN, ROOT, digest, need, read_tree, claims, inputs
from evidence10 import qualify

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)

def bundle():
    local=ROOT/".local"
    run=local/"delta-review"
    allowed={"AGENTS.md","README.md","ARCHITECTURE.md","ROADMAP.md","PROJECT_STATE.md",
        "CHANGELOG.md","LICENSING.md","THIRD_PARTY_NOTICES.md","requirements.txt",
        "astro.config.mjs","tsconfig.json","package.json","package-lock.json","content/publication.json"}
    docs="ARBEIT.md DESIGNSTUDIEN.md WEBSITE-WX.md REDAKTION.md DELTA-R10.md GRAPH-0.7.0.md QUALITY-0.7.0.md INFRA-0.8.0.md GIT-STRATEGIE.md ABNAHME-0.9.0.md RELEASE-0.9.0.md FORTSETZUNG-1.0.0.md FINDINGS-0.9.0.csv GLIDE_TRANSFER.csv glide_sources.json DESIGN_RICHTLINIEN.md DOKUMENTENPFLEGE.md ENTSCHEIDUNGEN.md STUDIO_ARCHITECTURE.md FELDER.md OWNER-0.9.0.html GATES-0.9.0.md".split()
    allowed.update("docs/"+d for d in docs)
    head=git("rev-parse","HEAD").decode().strip()
    tracked=git("ls-tree","-r","--name-only",head).decode().splitlines()
    need(allowed<=set(tracked),"missing review sources")
    allowed.update(k for k in tracked if k.startswith((".agents/skills/",".claude/skills/","src/","scripts/","tests/","studio/","design/")))
    # Only study source code belongs in review, never local plates or votes.
    allowed.update("variants/" + name for name in (
        "base.css", "D.css", "E.css", "build.py", "start.mjs", "compare.html",
        "capture.py", "focus.py", "check.py", "matrix.py", "performance.py",
        "review_test.py", "verify.py", "conformity.py", "plates.py",
    ))
    need(allowed<=set(tracked),"missing study sources")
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
    report=json.loads((local/"delta-matrix.json").read_bytes())
    receipt=json.loads((local/"delta-receipt.json").read_bytes())
    qualify(ROOT,report,receipt,claims(inputs()))
    files["review/synthetic10.json"]=json.dumps(report,indent=2).encode()
    files["review/receipt10.json"]=json.dumps(receipt,indent=2).encode()
    for name in ("distribution08","rollout09","negative09","routes08","intake10","intake_studio10","codec10","living"):
        data=json.loads((run/(name+".json")).read_bytes())
        files["review/"+name+".json"]=json.dumps(data,ensure_ascii=False,indent=2).encode()
    files["REVIEW_README.md"]=f"""# SHAYE · Delta R10 · HOLD
Lokaler SHA-256-Commit {head}. Einstieg in docs/DELTA-R10.md.
Nur synthetische Fixtures. In einem leeren Verzeichnis entpacken, SHA256SUMS.txt prüfen.
Python 3.14 mit requirements.txt, Playwright Chromium, WebKit und Firefox,
Node 26 und npm ci --ignore-scripts vorbereiten. .local als leeres Verzeichnis anlegen.
python -BO scripts/evidence10.py . --selftest prüft die gespeicherte Matrix.
python -BO tests/receipt10.py review prüft Laufbindung, Eingaben und Manipulationen.
python -BO tests/synthetic10.py startet eine neue Matrix. python -BO tests/living.py
prüft Teilmengen. python -BO tests/intake10.py prüft die synthetische Fotoaufnahme.
python -BO tests/intake_studio10.py prüft die Bildauswahl bis zur Vorschau nach Neustart.
Die Variantenquellen benötigen die private Astro-Ausgabe. Bilder, Bewertungen
und private Live-Tests sind nicht Bestandteil des synthetischen Testprofils.
Die historische receipt08.json und review/findings-v0.9.0.csv gehören zum
V0.9.0-Basisreview. Hier steht die historische Matrix in docs/FINDINGS-0.9.0.csv.
Private Tests, Originale, lokale Register, ältere Screenshots und frühere
Review-Archive sind externe Voraussetzungen für historische oder private Läufe.
Die gespeicherte Quittung ist keine Signatur und keine Freigabe.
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
    target=ROOT/".local"/("SHAYE-R10-Delta-"+head[:12]+"-HOLD.zip")
    if target.exists(): need(target.read_bytes()==data,"existing artifact differs")
    else:
        with target.open("xb") as f: f.write(data)
    print(target.name,n,digest(data))
