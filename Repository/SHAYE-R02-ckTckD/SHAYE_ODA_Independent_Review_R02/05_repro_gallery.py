"""Reproduziert die isolierte Funktion aus dem geprüften ODA-01-Patch.
Nur auf das bekannte Archiv anwenden; keine beliebigen fremden Patches ausführen.
Aufruf: python 05_repro_gallery.py /Pfad/SHAYE-Owner-Design-Review-Result.zip
Abhängigkeit: beautifulsoup4. Keine Änderungen an Projektdateien.
"""
import sys, zipfile, hashlib
from pathlib import Path
from bs4 import BeautifulSoup
p=Path(sys.argv[1])
if hashlib.sha256(p.read_bytes()).hexdigest() != "9a621e407291af430616d1fb64f0f2fe28fd7b754342c2c266038a1056874702":
    raise SystemExit("Unerwartete Archivversion; Reproduktion abbrechen")
with zipfile.ZipFile(p) as z:
    lines=z.read("Code.patch").decode().splitlines()
start=lines.index("+def trim_gallery(main):")
end=lines.index(" def compose(d, variant):")
ns={"Path":Path}; exec("\n".join(line[1:] for line in lines[start:end] if line.startswith("+")),ns)
for label,lower,expected in [("full", "", ["#strategie", "#tafel-1"]), ("partial", '<figure data-asset="m-two" id="tafel-2"></figure>', ["#tafel-1"])]:
    html='<main><div class="project-story"><section class="module" id="strategie"><img src="/media/m-one-480.webp"></section></div><section id="strecke"><div data-single-status></div><figure data-asset="m-one" id="tafel-1"></figure>'+lower+'</section><a href="#strategie">Strategie</a><a href="#tafel-1">Tafel</a></main>'
    d=BeautifulSoup(html,"html.parser"); ns["trim_gallery"](d)
    broken=[a["href"] for a in d.select('a[href^="#"]') if not d.find(id=a["href"][1:])]
    if broken!=expected: raise SystemExit(f"unexpected {label}: {broken}")
    print(label, "reproduced:", broken)
d=BeautifulSoup('<main><section id="strecke"><div data-single-status></div></section></main>',"html.parser")
try: ns["trim_gallery"](d)
except TypeError: print("empty without target: TypeError reproduced")
else: raise SystemExit("Expected TypeError not reproduced")
