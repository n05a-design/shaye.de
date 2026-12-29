from pathlib import Path
import os,json,csv,subprocess,hashlib,zipfile,shutil,re
from PIL import Image,ImageOps
w=Path(os.environ['ODA'])
pkg=w/'Review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args]).decode().strip()
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter=';'))
head=git('rev-parse','HEAD')
from bs4 import BeautifulSoup
page=BeautifulSoup((w/'oda/E/digitale-skulptur/index.html').read_bytes(),'html.parser')
assert len(page.select('video[playsinline][muted][controls][poster]'))==7
proofs=sorted((w/'confirmed').glob('*.json'))
assert len(proofs)==12
for p in proofs:
 d=json.loads(p.read_bytes())
 assert not any(d[k] for k in ['index','dialog','gallery','slider','tester','errors']),p
 assert (isinstance(d['play'],str) and 'NotAllowedError' in d['play'] or d['play'][0]>0 and d['play'][1]) and len(d['videos'])==7
 assert all(v[0] and v[1] and v[3]>0 for v in d['videos'])
 for state in ['mixed','caps']:
  a,b,c=d[state]
  assert a[7]==b[7]==c[7] and a[1]!=b[1] and b[1]==c[1],(p,state)
 shutil.copyfile(p,pkg/'Pruefung'/p.name)
shutil.copyfile(w/'owner_browser.py',pkg/'Pruefung/owner_browser.py')
shutil.copyfile(w/'confirmed.log',pkg/'Pruefung/confirmed.log')
for p in sorted((w/'confirmed').glob('chromium-*.jpg')):
 ImageOps.contain(Image.open(p).convert('RGB'),(900,680)).save(pkg/'Entscheidungen'/p.name,quality=87)
p=pkg/'Pruefung/retry.log'
if p.exists():p.rename(w/'retry-archiv.log')
results=rows(w/'OWNER_DESIGN_AUDIT_STATUS.csv')
assert len(results)==21 and len({r['id'] for r in results})==21
npass=sum(r['status']=='PASS' for r in results)
assert len(rows(pkg/'HEADER_MATRIX.csv'))==102
for folder,count in [(w/'Vergleiche',17),(pkg/'Bilder',36),(pkg/'Film',97),(pkg/'Schriftproben',10),(pkg/'Mobil',36),(w/'final-shots',108),(w/'before',108),(pkg/'Entscheidungen',48)]:
 assert len(list(folder.glob('*.jpg')))==count,folder
assert not git('status','--porcelain')
assert len(list((pkg/'Pruefung').glob('*.json')))==15
source=git('rev-parse','a19b91e')
gen=sha(w/'oda/generation.json')
report=f'''# SHAYE · Abnahmebericht ODA-01 · 29.12.2026

**Private Designabnahme PARTIAL · Veröffentlichung HOLD.** Variante E ist die bestätigte Arbeitsrichtung. {npass} Anforderungen bestehen im geprüften technischen und visuellen Umfang. {21-npass} bleiben teilweise offen. Die Statuswerte beschreiben diese Prüfung. Die persönliche Freigabe steht aus.

## Stand und Rückweg

Version 0.9.0, inneres Repository auf development. Ausgang {source}, Ziel {head}. Arbeitsbaum sauber. Der äußere Git-Bestand hatte bereits Verschiebungen und Löschungen. Das private Bundle wurde separat geklont, mit git fsck und HEAD-Abgleich überprüft. Bundle SHA-256 {sha(w/'base.bundle')}. Die PA2-Generation wurde kopiert und anhand des Quell- und Ausgabemanifests verifiziert. SHA-256 {sha(w/'live/generation.json')}. Aktuelle Generation {gen}.

Lokal auf dem Mac im Foundation-Verzeichnis SHAYE_STUDIES auf den verifizierten Generationenordner setzen und node variants/start.mjs --existing ausführen. E auf http://127.0.0.1:4330/ und Vergleich auf http://127.0.0.1:4330/system/#vergleich. R auf 4328, D auf 4329, Studienvergleich auf 4331. Für einen Neubau zuerst npm run build, dann einen neuen absoluten Ordner außerhalb von Git für SHAYE_STUDIES wählen und node variants/start.mjs ausführen. Die Studien verwenden eine gemeinsame eingefrorene Assetbasis. Private HTML-Dateien und Medien bleiben lokal.

## Quellen und Bildbelege

Die neun PDF-Seiten und die beiden gleichlautenden Listen im HTML wurden geprüft. 42 Listeneinträge ergeben 21 Anforderungen. Die 17 PNGs sind bytegleich mit den ZIP-Nutzdateien. 18 Verweise verwenden Bild 1 zweimal. ZIP-CRC und fünf Paketprüfsummen bestanden. Die 22 ergänzenden Screenshots wurden ebenfalls gesichtet. PA1-R4 ist die frühere Entscheidungshilfe, GHA1-R2 ein früherer Korrekturkandidat. PA2 ist die Vergleichsbasis. Der Glide-Abgleich gegen 933ce806 ergab gegenüber PA2 keine Änderung der 17 Referenzpfade. Der bestehende Pin gilt weiter.

Die lokale Vergleichsseite zeigt Original, PA2 und ODA-01. Die portable Fassung enthält nur die beiden Browseraufnahmen. Die Nummern 01–17 folgen der Owner-Quelle. 18–36 ergänzen die textlichen Befunde. Die Aufnahmen zeigen entsprechende Bereiche, bei abweichenden Ausschnitten oder Zuständen keine pixelgenaue Reproduktion. Bild 8 zeigt im Original einen Kartenlink, die Gegenprobe zeigt die Projektüberschrift. Bild 15 betrifft Oase. 108 Aufnahmen je Stand mit 1440 × 930 dunkel/hell und 390 × 930 hell. Die Header-Matrix erfasst 51 Seiten in zwei Ansichten. Die gelben Abschnitte wurden zu einer einzigen Aussage mit erhaltenen Links zusammengeführt. Der Film enthält 97 Chromium-Frames unter begrenzter Bandbreite. Während des Ladens sind Ersatzsatz und später eintreffende Bilder sichtbar. Die ursprüngliche statische Naht ist beseitigt.

## Einzelabnahme

| ID | Status | Umsetzung | Offene Punkte und Grenzen |
|---|---|---|---|
'''
for r in results:
 report+=f"| {r['id']} | {r['status']} | {r['implementierung']} | {r['offene_entscheidung_blocker']} |\n"
report+='''
## Typografie und Bildqualität

Die zehn Fontdateien wurden mit FontTools, fvar, STAT, Register und Ausgabehash abgeglichen. Der aktive SE-Rift-Schnitt besitzt bei wght 650 für ABCDEF mit wdth 0/50/100 die Vorschübe 3248/4410/5321 und für abcdef 2859/2851/2855 bei 1000 Einheiten pro em. Die Breitenwirkung konzentriert sich auf Großbuchstaben. Die Proben zeigen die alte negative Laufweite, Null, die neue Untergrenze und das Maximum. Nicht alle beliebigen Kombinationen sind qualifiziert. Die Rechte bleiben unknown und HOLD.

Opaque zeigt in der ersten Tafel transparentes Hellgrau auf nahezu gleichem Grau. Die dunkle Fläche #121212 macht die Schrift sichtbar. Die sechs Motive wurden mit ihren Quellen abgeglichen. Das Profiloriginal portrait7.webp und die größte Ableitung messen 800 × 400. Die frühere 691 × 744 Fläche beschnitt die Seiten. Jetzt ist der Bildausschnitt vollständig. Bei 1440 CSS-Pixeln und DPR 1 wird das Bild mit rund 691 × 346 dargestellt, bei 390 und DPR 2 mit 390 × 195. Der Browser kann naturalWidth entsprechend der Pixeldichte korrigieren. Die physische Auflösung wurde separat geprüft. Mehr Auflösung für große Retina-Flächen erfordert eine neue Vorlage.

Bei zwölf Projekten wurden die oberen Bildmodule und die unteren Tafeln über Asset-ID und Quellhash abgeglichen. 60 von 109 Wiederholungen entfallen. Oase, Frontend Magazin und Kinderbuch benötigen keine weitere Galerie. Die Sprungziele bleiben erhalten. Die übrigen neun Galerien zeigen 49 zusätzliche Tafeln. Die sieben Videos und ihre Poster verbleiben in der Digitalen Skulptur. Die Poster erfüllen eine andere Funktion als die Bildstrecke.

## Ausgeführte Prüfungen

- npm run check, npm test, npm run design, npm run build:fixture, npm run probes, node tests/test_schema.mjs, node tests/test_release_policy.mjs und node tests/probe_public_policy.mjs bestanden. 22 Schematests, neun Policytests. python -B scripts/repeat_build.py ergab zweimal 661 bytegleiche Dateien. python -B variants/build.py --verify bestätigte die Generation.
- python -B variants/qualify.py am finalen Commit bestand mit 639 Fällen je Chromium 161.0.8219.4, Firefox 162.0.1 und WebKit 27.2. Die Quittungen binden HTML und Generation. 102 Chromium- und zwei Firefox-Abbrüche wurden anhand der verwendbaren Ressourcen und erneuter Byteprüfung verifiziert. WebKit meldete im abschließenden Lauf keine Abbrüche.
- npm run browser bestand mit 234/234 Fällen und 65/65 Funktionsprüfungen einschließlich Video-Seek. npm run nojs bestand für 51 Routen. tests/website_wx.py bestand in vier Ansichten. variants/check.py bestand für 51 Seiten und 18 Interaktionskontexte. Der E-Scan prüfte 204 Seitenzustände ohne Befund. variants/focus.py bestand mit 60 Randprüfungen. variants/conformity.py bestand mit 60 Zielaufrufen, 24 Lab-Zuständen und 24 Verschiebungsmessungen.
- Die ergänzende HTTP-Prüfung bestätigte je R, D und E 51 HTML-Seiten, 610 weitere Dateien, sieben Videobereiche und fünf gesperrte Pfade. variants/test_owner.py bestand für vollständige, teilweise, fehlende und leere Überlappung. Die Browserproben prüfen sechs Breiten von 320 bis 1920, beide Farbschemata, Tastatur, Touch und reduzierte Bewegung. Die zusätzliche Interaktionsprüfung umfasst zwölf Kontexte und axe in geöffnetem Index, Slider, Dialog, Galerie und Tester.
- Die Vorläufe mit npm run visual (1008/1008), tests/studies.py (63), variants/plates.py (696 Flächen, zwölf Dialoge, zwölf Negativkontrollen) und tests/quality08.py stammen aus der Zwischenrevision W4. Sie ergänzen die finale Qualifikation. Ein früherer Fokustimeout bestand bei Wiederholung. Die Sprünge zum Manifest verschoben sich beim Nachladen von Karten. Das Entfernen der überschreibenden aspect-ratio-Regel stellt die intrinsischen Bildproportionen beim Layout wieder her. Zwei zusätzliche Interaktionsläufe scheiterten zunächst an einem verfrühten Bilddecode und einer CSP-blockierten Testwartebedingung. Die Wiederholung verwendet direkte Locator-Abfragen.
- tests/owner_distribution.py prüfte 18 synthetische HTML-Seiten und fünf referenzierte Medien einschließlich Navigation, Suche, Sitemap und Nutzungsregister. npm run release lieferte erwartungsgemäß Exit 2. Die älteren tests/negative09.py und tests/synthetic10.py scheiterten an abweichenden Ausgabehashes beziehungsweise am früheren Routenvertrag. Die historische Quittung wurde nicht erneuert. Eine neue vollständige Releasequalifikation bleibt erforderlich.

## Grenzen

Im WebKit-Kontext 390 px hell blockierte der Browser einen programmatischen Wiedergabestart. Mit einem Klick auf das Video und daran gebundenem play() lief die Wiedergabe bis 0,753 s und pausierte anschließend. Der HTML-Vertrag enthält playsinline bei allen sieben Videos. Firefox liefert für die gleichnamige DOM-Eigenschaft keinen Wert.

Die persönliche Bewertung von Satz, Header, Kurzname, Kuration und Bildqualität ist offen. Browserautomation ersetzt keine native Geräteabnahme. Safari, Windows, Hosting und reale Veröffentlichung sind hier ungeprüft. Die Prüfungen ergeben keine umfassende WCAG-Zertifizierung. Die historische Veröffentlichungssperre und Rechteprüfung gelten weiter. Die Einzelmatrix, Entscheidungsvarianten, Schriftproben und der Bildvergleich ergänzen diesen Bericht.
'''
for dest in (w,pkg):
 (dest/'ABNAHME.md').write_text(report)
 (dest/'START_HIER.md').write_text('''# SHAYE · ODA-01

1. ABNAHME.md und OWNER_DESIGN_AUDIT_STATUS.csv lesen.
2. Vergleich.html lokal öffnen. Nummern 01–17 folgen den Auditmotiven. Weitere Bildpaare ergänzen die Textbefunde.
3. OWNER_DECISIONS.md mit den Aufnahmen unter Entscheidungen, HEADER_MATRIX.csv und FONT_QUALIFICATION.json abgleichen.
4. Code.patch beschreibt die Änderungen relativ zum privaten Ausgangspunkt a19b91e. Pruefung enthält Testzusammenfassungen und die drei finalen Matrixquittungen. Die Scripts benötigen den privaten Projektstand und dort vorhandene Abhängigkeiten.
5. SHA256SUMS.txt im entpackten Review anhand von shasum -a 256 -c SHA256SUMS.txt prüfen. Nur zur privaten Beurteilung. HOLD.
''')
(pkg/'Pruefung/Kommandos.txt').write_text((w/'commands.txt').read_text().replace(str(w),'[Prüfordner]'))
for f in [w/'oda-check.log',w/'oda-test.log']:
 (pkg/'Pruefung'/f.name).write_text(f.read_text().replace(str(Path.cwd()),'[Projekt]').replace(str(w),'[Prüfordner]'))
(pkg/'Pruefung/Video.txt').write_text('WebKit 27.2 · 390 × 900 · DPR 2 · hell · programmatisch NotAllowedError · Klick mit play() · 0.752550042 s · pausiert · playsinline vorhanden')
files=sorted(p for p in pkg.rglob('*') if p.is_file() and p.name!='SHA256SUMS.txt')
for p in files:
 assert p.suffix in ('.md','.txt','.csv','.json','.html','.log','.py','.patch','.jpg')
 assert not p.is_symlink()
 if p.suffix=='.jpg':
  with Image.open(p) as im:im.verify()
 else:
  raw=p.read_text()
  assert not re.search(r'/Users/|OneDrive|file://|[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}|BEGIN .*PRIVATE KEY|ghp_|github_pat_',raw),p
manifest=''.join(f'{sha(p)}  {p.relative_to(pkg).as_posix()}\n' for p in files)
(pkg/'SHA256SUMS.txt').write_text(manifest)
zipfile_path=w/'SHAYE-Owner-Design-Review-Result.zip'
with zipfile.ZipFile(zipfile_path,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in files+[pkg/'SHA256SUMS.txt']:z.write(p,p.relative_to(pkg).as_posix())
with zipfile.ZipFile(zipfile_path) as z:
 assert not z.testzip() and len(set(z.namelist()))==len(files)+1
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  h,name=line.split('  ',1)
  assert hashlib.sha256(z.read(name)).hexdigest()==h
(w/'SHA256-Review.txt').write_text(sha(zipfile_path)+'  '+zipfile_path.name+'\n')
print(npass,21-npass,len(files),sha(zipfile_path))
