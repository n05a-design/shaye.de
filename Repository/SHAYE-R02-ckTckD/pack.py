from pathlib import Path
import csv,os,zipfile,hashlib,subprocess,re,json,shutil
from bs4 import BeautifulSoup
w=Path(os.environ['R'])
p=w/'Review'
qa=p/'QA'
def digest(b):return hashlib.sha256(b).hexdigest()
for dir in (p,w):
 file=dir/'ABNAHME.md'
 s=file.read_text().replace('Keine Rechte wurden erteilt.', 'Keine Rechte wurden erteilt. scripts/release.mjs ist ein Sperrprüfer. Der reale Export erfordert eine gesondert autorisierte Anbindung an die geprüfte E-Stufe.').replace('Der Browsertest prüfte 27 Dateien und 296 Verweise.', 'Der Browsertest prüfte 27 Dateien und 296 Verweise. Die private E-Vorschau lieferte 51 HTML-Seiten und 610 Ressourcen mit geprüften Hashes sowie sieben geprüfte Video-Range-Antworten.').replace('Die vorherige E-Generation und Referenzbilder bleiben lokal.', 'Die vorherige E-Generation und Referenzbilder bleiben lokal. Der vollständige Originalvergleich liegt ausschließlich im lokalen Prüfverzeichnis.')
 file.write_text(s)
for file in (p/'START_HIER.md',):
 s=file.read_text().replace('Die privaten Originale, Schriften und das produktive Portfolio sind nicht enthalten.', 'Private Originale und produktive Schriftdateien sind ausgeschlossen. Die Bildpaare zeigen die reale Vorschau. Die lokalen Zusatzprüfungen sind als Nachweise beigefügt und benötigen bei einer Wiederholung den privaten Projektbestand. Der Transporttest ist ein Auszug. Die vollständige reproduzierbare Fixture liegt in Fixture/.')
 file.write_text(s)
for html in (p/'Vergleich.html',w/'Vergleich.html'):
 doc=BeautifulSoup(html.read_text(),'html.parser')
 for tag in doc.select('img,video,a'):
  ref=tag.get('href') or tag['src']
  assert ref.startswith('#') or (html.parent/ref).is_file(),ref
assert subprocess.run(['git','-C',str(w/'restored'),'apply','--check',str(p/'Code.patch')]).returncode==0
files=sorted(x for x in p.rglob('*') if x.is_file() and x.name!='SHA256SUMS.txt')
assert not any(x.is_symlink() or any(y in {'.local','node_modules','.git','dist','__pycache__','.DS_Store'} for y in x.relative_to(p).parts) for x in files)
for file in files:
 if file.suffix in ('.woff2','.webp','.webm'):
  assert file.is_relative_to(p/'Fixture/fixture/public/media') or file.is_relative_to(p/'Film')
 elif file.suffix not in ('.jpg','.png'):
  assert not re.search(rb'/Users/|/home/|/Volumes/|github_pat_|ghp_|-----BEGIN [A-Z ]*PRIVATE KEY',file.read_bytes()),file
assert len(list((p/'Fixture/fixture/public/media').glob('*')))==5
assert len(list(csv.DictReader((p/'OWNER_DESIGN_AUDIT_STATUS.csv').open(encoding='utf-8-sig'),delimiter=';')))==29
manifest={x.relative_to(p).as_posix():digest(x.read_bytes()) for x in files}
(p/'SHA256SUMS.txt').write_text(''.join(f'{h}  {n}\n' for n,h in manifest.items()))
z=w/'SHAYE-ODA-R02-Review.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as pack:
 for f in files+[p/'SHA256SUMS.txt']:pack.write(f,f.relative_to(p).as_posix())
with zipfile.ZipFile(z) as pack:
 assert pack.testzip() is None
 assert len(pack.namelist())==len(manifest)+1
 assert all(digest(pack.read(n))==h for n,h in manifest.items())
 assert all(pack.read(n)==(p/n).read_bytes() for n in manifest)
 assert set(pack.namelist())==set(manifest)|{'SHA256SUMS.txt'}
(w/'SHA256-Review.txt').write_text(f'{digest(z.read_bytes())}  {z.name}\n')
print(z,len(manifest)+1,z.stat().st_size,digest(z.read_bytes()))
