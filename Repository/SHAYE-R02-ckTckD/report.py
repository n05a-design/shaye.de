from pathlib import Path
import os,json,csv,subprocess,hashlib,shutil,re,zipfile,urllib.parse
from bs4 import BeautifulSoup
w=Path(os.environ['R'])
o=Path.home()/'SHAYE-ODA-PL3EwL'
p=w/'Review'
qa=p/'QA'
qa.mkdir(exist_ok=True)
q=next(w.glob('SHAYE_ODA_Independent*'))
def csvread(f):
 return list(csv.DictReader(f.open(encoding='utf-8-sig'),delimiter=';'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args]).decode().strip()
head=git('rev-parse','HEAD')
base=git('rev-parse','915eedf')
test=git('rev-parse','57cf575')
generation=sha(w/'next/generation.json')
pin=sha(Path('tests/projection-oda02.json'))
old={r['id']:r for r in csvread(o/'OWNER_DESIGN_AUDIT_STATUS.csv')}
first=csvread(q/'01_Einzelabnahme.csv')
extra=csvread(q/'02_Zusatzbefunde.csv')
assert len(first)==21 and len(extra)==8
assert all(r['Original_Abnahmekriterium']==old[r['ID']]['abnahmekriterium'] for r in first)
assert not git('status','--porcelain')
assert len(csvread(w/'HEADER_MATRIX_final.csv'))==204
assert all(len(json.loads(x.read_bytes()))==312 for x in (w/'qa/matrix').glob('*.json'))
assert len(list((w/'qa/matrix').glob('*.json')))==3
assert len(list((p/'Entscheidungen').glob('*.jpg')))==48
assert len(list((w/'Originalvergleich').glob('*.jpg')))==17
assert len(list((w/'qa/after').glob('*.jpg')))==144
assert len(list((p/'Bilder').glob('*.jpg')))==72
assert len(list((p/'Export').glob('*.jpg')))==12
assert len([x for x in (w/'release-views.log').read_text().splitlines() if re.match(r'^\d+ /',x)])==36
assert len(list((w/'interaction').glob('*.json')))==12
assert len(list((w/'next').glob('*receipt.json')))==3
for r in (w/'next').glob('*receipt.json'):
 d=json.loads(r.read_bytes())
 assert d['commit']==test and d['generation_manifest_before']==d['generation_manifest_after']==generation
 assert d['executed']==639 and not any(m['errors'] for m in d['measurements'])
 assert sum(m['scenario'][0]=='E' for m in d['measurements'])==213
assert all('PASS' in (w/f'{f}.log').read_text() for f in ('crosscheck','synthetic','grants-final','recheck-receipt','recheck','checks'))
assert len(json.loads((w/'collisions.json').read_text()))==140
assert len((w/'motion.log').read_text().splitlines())==12
assert 'test-final 0' in (w/'commands.log').read_text()
assert 'check-final 0' in (w/'commands.log').read_text()
commands={
 'P':'python -B QA/probe.py matrix chromium firefox webkit',
 'I':'python -B QA/owner_browser.py interaction',
 'M':'python -B QA/motion.py',
 'C':'python -B QA/checks.py',
 'L':'python -B QA/crosscheck.py',
 'V':'python -B variants/qualify.py',
 'F':'python -B variants/focus.py',
 'S':'python -B QA/shots.py after',
 'H':'python -B QA/header.py',
 'D':'python -B tests/owner_distribution.py',
 'T':'python -B tests/synthetic10.py',
 'G':'python -B grants.py',
 'N':'python -B tests/negative09.py',
 'R':'python -B release_views.py',
 'B':'python -B QA/film_dense.py',
 'A':'python -B QA/collision.py',
 'Z':'python -B QA/content.py',
 'W':'python -B variants/test_owner.py',
 'J':'python -B tests/receipt10.py QA/Beleg',
 'Q':'npm run nojs',
 'E':'python -B variants/build.py --verify'
}
details=[
('K01','variants/E.css · .lead h1, .signoff','MIPS','motion.log · Bilder 03, 04, 08, 32','Frontend Magazin wechselt wdth 34 → 62 bei konstantem Gewicht und Rift. Fünf schnelle Wechsel je Kontext, Rückkehr zum Ausgangsmaß. Touch und Bewegungsreduktion geprüft.',''),
('K02','variants/E.css · .gallery, .grid','SCP','Bilder 11, 16, 25, 26, 27 · checks.log','Asymmetrische Werk- und Serienraster in den Vergleichsmotiven erhalten. Die Startseitenreihe hat ein einheitliches Format.',''),
('K03','variants/build.py · home, compose · variants/E.css','PVFR','Bilder 05, 17, 26 · focus-DE.json · release-views.log','Bildbühne, schmale Ansichten und Fokus bei 200 % Browserzoom geprüft. Synthetische E-Ansichten stimmen pixelgenau überein.','Reale Auslieferung separat prüfen.'),
('K04','variants/build.py · trim_gallery · variants/check.py · parity','CL','checks.log · Bilder 10, 15, 19, 25, 34','Modulreihenfolge, Text, Bildunterschriften und Bild-IDs der zwölf Projekte mit dem Astro-Bestand verglichen.',''),
('K05','variants/build.py · compose · variants/E.css · #primary','PIFMB','Bilder 07 · interaction.log · focus-DE.json · film3.log','Neun private Ziele, acht in der Fixture. Menü per Enter, Escape, Tab und Touch geprüft. Fokus kehrt zur Schaltfläche zurück.',''),
('K06','src/components/Case.astro · variants/build.py · trim_gallery','IMV','interaction.log · motion.log · Bilder 18, 35','Sieben Poster und Videos in zwölf Kontexten geprüft. Klick, Wiedergabe, Pause und Seek per Medien-API. Bei reduzierter Bewegung kein Autostart, Wiedergabe per Klick möglich.','Native Bedienelemente auf echten Geräten offen.'),
('A01','variants/E.css · .lead h1, .display-example, .signoff','AMIP','motion.log · FONT_QUALIFICATION.json · Messwerte','Dateiachsengrenzen und berechnete Werte geprüft. Kontakt 24 → 56, Frontend 34 → 62. Keine dekorative Animation in den reduzierten Titelproben.',''),
('A02','src/components/Media.astro · data-canvas · variants/E.css','IS','Bilder 14, 31 · Entscheidungen opaque-dialog · interaction.log','Opaque HEAVY auf dunkler Fläche. Sechs Galeriemodi mit Dialog in beiden Themes und drei Engines geöffnet.',''),
('A03','variants/build.py · compose · #primary','PMF','Bilder 07 · motion.log · focus-DE.json','N05A einzeilig, vollständiger Linkname und H1 N05A Type Foundry. Breiten 320 bis 1920 und Zoom geprüft.','Kurzname zur Bestätigung.'),
('A04','variants/E.css · .palette, .module.type, [data-page=post]','PSZ','Bilder 15, 20, 21, 34 · content.log','Farbwelt und Journal ohne abgeschnittene Titel in den Proben. Sieben vollständige Artikeltitel, natürliche Umbrüche bei langen Wörtern und Titeln.',''),
('A05','variants/build.py · compare_headers · variants/E.css · .owner-comparison','HI','HEADER_MATRIX.csv · Entscheidungen header-0 bis 3','204 Zustände erfasst. Fotografie und Architektur jeweils mit identischem Inhalt bei 390 und 1440 in beiden Themes.','Header-Regel und Ausnahmen persönlich bestätigen.'),
('A06','src/components/Tester.astro · src/client.ts · tracking','AI','collisions.json · FONT_QUALIFICATION.json · interaction.log','Zehn Dateien, 140 Rasterproben. Untergrenze und Reset geprüft. Rift zeigt bei Extremachsen Schnittflächen auch bei .2em.','Keine generelle Kollisionsfreiheit. Extremkombinationen einzeln bewerten.'),
('A07','variants/build.py · compare_headers · variants/E.css · .display-example','IS','Entscheidungen mixed und caps · Messwerte','Gleicher Titel mit identischer Größe und Achsen in beiden Satzproben. Ruhe, Hover und Tastaturfokus dokumentiert. Gemischter Satz bleibt aktiv.','Versalien für kurze Displaytitel offen.'),
('A08','scripts/snapshot.mjs · scripts/synthetic10.py · graph · scripts/release.mjs','DGT','owner-dist.log · grants-final.log · release.log · QA/Beleg','Private Lab- und Systemseiten erreichbar. 18 synthetische Routen ohne interne Seiten, Suche, Sitemap und Ressourcen geprüft. npm run release sperrt mit Exit 2.','Produktive Freigaben fehlen.'),
('A09','variants/E.css · --tracking-display, --tracking-title, --tracking-index','SIP','Bilder 03, 04, 09, 11, 13, 33 · Messwerte','Rollen .005em, .012em und .02em. Kontakt mit 1.008px bei 201.6px im Desktopvergleich. Bei Standardachsen keine Schnittflächen in der Rift-Probe.','Extremwerte siehe A06.'),
('A10','src/lib/schema.ts · heroSlides · src/components/HomeView.astro · scripts/projection09.py','IGR','Entscheidungen oase-slide · grants-final.log · release-views.log','Vier private Ziele mit Zähler. Synthetisch zwei Einzelmotive mit freigegebenen Nutzungen, ein Fototeaser. Leere Auswahl führt zum Textauftakt.','Oase und weitere Motive persönlich bestätigen. Öffentliche Rechte offen.'),
('F01','variants/build.py · home · variants/E.css · .manifest','BS','Bilder 01, 30 · Film · film3.log','Ein gelbes Manifest ohne Zwischenstreifen. Unter gedrosseltem Netz zunächst Wortmarke, kurz Ersatzschrift, danach Bild und Originalschrift.','Ladezustände zur Sichtung. Keine allgemeine Aussage über alle Netze.'),
('F02','variants/E.css · .photo-strip .frames','PS','Bilder 02 · probe.log · webkit-pixels.log','Drei gleich ausgerichtete Flächen ab 1024 px. WebKit bei 1920 px mit 1/64 CSS-Pixel Abweichung. Gerundete Kanten identisch. Mobil einspaltig.','Exakte Subpixelgleichheit in WebKit verfehlt.'),
('F03','variants/E.css · .profile-intro · variants/build.py · compose','IS','Bilder 13 · Messwerte · interaction.log','800 × 400 px vollständig mit contain. 691 × 346 CSS-Pixel bei 1440 und DPR 1. Bei 390 und DPR 2 passt die Darstellung in die Quellauflösung.','Kein größeres identisches Original gefunden. Größere Retina-Darstellung offen.'),
('F04','variants/build.py · compose · variants/E.css · [data-page=post]','ZSP','Bilder 20, 21 · content.log','Sieben Journal-Links mit Titel zuerst. Überschriften und Absatztexte aller sieben Artikel mit der Astro-Ausgabe verglichen.',''),
('F05','variants/build.py · trim_gallery, asset_id · variants/check.py · parity','WCL','repro.log · checks.log · crosscheck.log · Bilder 15, 18, 19, 24, 25','60 doppelte Tafeln entfallen, 49 Zusatztafeln bleiben. Alle 109 ursprünglichen Ziele erreichbar. Fünf isolierte Fälle einschließlich leerer Galerie und unterschiedlicher Derivate.',''),
('N01','variants/build.py · compose_distribution · scripts/synthetic10.py · render, graph','RDTE','release-views.log · Export · QA/Beleg · generation.json','18 E-Dokumente, 27 Dateien. Titel, Styles, DOM und 36 Bildschirmbilder stimmen mit der separat komponierten E-Referenz desselben Fixtures überein. R-Markierung wird abgelehnt.','Aussage gilt für die synthetischen Inhalte.'),
('N02','variants/build.py · trim_gallery · variants/test_owner.py','WCL','repro.log · checks.log · crosscheck.log','Vollüberdeckung verlor ursprünglich #strategie und #tafel-1, teilweise #tafel-1. Leerer Fall löste TypeError aus. IDs und Ziele nach Korrektur geprüft.',''),
('N03','QA/probe.py · QA/owner_browser.py','PI','neg-overflow.log · neg-axe.log · neg-error.log · commands.log','Fehlerhafte Breite, fehlender Menüname und JS-Ausnahme mit Exit 1. Positive Läufe ohne pageerrors und ohne axe-Befund in den geprüften Zuständen.','Lokale Prüfskripte im Paket.'),
('N04','tests/inputs08.sha256 · scripts/public08.py · tests/negative09.py · tests/projection-oda02.json','NTJ','negative09-original.log · synthetic10-original.log · negative-fresh.log · synthetic.log · recheck-receipt.log','Hash- und Routenfehler reproduziert. Frischer Transporttest mit elf Zurückweisungen. 162 HTTP-Fälle und 453 Mutationen sowie acht Quittungsmanipulationen geprüft.','Historische Quittungen gelten nur für ihre eigenen Stände.'),
('N05','src/lib/schema.ts · scripts/snapshot.mjs · scripts/inventory.mjs · scripts/projection09.py','GDR','grants-final.log · owner-dist.log · release-views.log','Private Motive aus Inventar und Projektion ausgeschlossen. Fehlende Bild- oder Schriftfreigabe, fehlendes Ziel und falsche Bytes abgewiesen.','Nur synthetische Freigaben.'),
('N06','QA/film_dense.py · variants/E.css · .hero','B','Film/events.json · Film/*.webm · film3.log','Kontinuierliches Video mit 386 Frames bei 25 fps. 108 zusätzliche Messpunkte mit maximal 0.626 s Abstand. Kaltstart, Scroll, Wechsel, Reload und Navigation.','Kurz sichtbare Ersatzschrift. Akzeptanz des Übergangs offen.'),
('N07','variants/qualify.py · variants/focus.py · QA/probe.py · QA/motion.py','VPFIMQL','QA/*receipt.json · QA/Messwerte · webkit-pixels.log · motion.log','Je Engine 213 E-Fälle aus 639 R/D/E-Fällen. Zusätzlich 312 E-Proben mit unabhängigen Themes und Bewegungseinstellungen. Zoom, Touch, NoJS, DPR, Dialog und Video geprüft.','Playwright-Engines. Geräteabnahme bleibt offen.'),
('N08','tests/projection-oda02.json · scripts/evidence10.py · Fixture/','EWGDJ','generation.json · recheck.log · recheck-grants.log · recheck-build.log · recheck-receipt.log','Kopie der synthetischen Quellen außerhalb des Projekts mit vorhandenen Abhängigkeiten gebaut. Galerie, Rechte, Ausschlüsse und Quittung erneut geprüft.','Private Originale und produktive Assets bleiben lokal.')]
partial={'A03','A05','A06','A07','A08','A10','F01','F03','N06'}
rows=[]
for item,source in zip(details,first+extra,strict=True):
 key,code,cmd,evidence,result,block=item
 assert key==source['ID']
 rows.append({'ID':key,'Priorität':old[key]['prioritaet'] if key in old else source['Prioritaet'],'Anforderung':old[key]['soll'] if key in old else source['Befund'],'Kriterium':source.get('Original_Abnahmekriterium') or source['Abnahmekriterium'],'Review R02 vorher':source.get('Review_Status','NEU'),'Status':'PARTIAL' if key in partial else 'PASS','Code':code,'Testbefehl':' | '.join(commands[k] for k in cmd),'Ergebnis':result,'Nachweis':evidence,'Offen':block})
out=p/'OWNER_DESIGN_AUDIT_STATUS.csv'
with out.open('w',encoding='utf-8-sig',newline='') as stream:
 writer=csv.DictWriter(stream,fieldnames=rows[0],delimiter=';')
 writer.writeheader()
 writer.writerows(rows)
print('Rows',len(rows),'partial',len(partial))
def copy(f,d):
 d.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(f,d)
def sanitize(text):
 for folder,label in [(Path.cwd(),'[Projekt]'),(w,'[Prüfordner]'),(o,'[ODA-01]')]:
  for name in (str(folder),urllib.parse.quote(str(folder))):
   text=text.replace(name,label)
 return re.sub(r'/Users/shaye/[^\s"\']+', '[lokaler Pfad]',text)
for f in ['HEADER_MATRIX_final.csv','collisions.json']:
 copy(w/f,p/f.replace('_final',''))
copy(o/'FONT_QUALIFICATION.json',p/'FONT_QUALIFICATION.json')
copy(Path('docs/CREATIVE_DIRECTION.md'),p/'CREATIVE_DIRECTION.md')
copy(Path('docs/ENTSCHEIDUNGEN.md'),p/'OWNER_DECISIONS.md')
copy(w/'next/generation.json',p/'generation.json')
copy(w/'qa/grants.py',qa/'grants.py')
for f in ('probe','probe-strict','owner_browser','film_dense','header','motion','shots','geometry','content','verify_http'):
 copy(w/f'qa/{f}.py',qa/f'{f}.py')
for f in ('checks.py','crosscheck.py','collision.py','commands.log'):
 copy(w/f,qa/f)
for f in ('qualify.py','focus.py','check.py','verify.py','capture.py'):
 copy(Path('variants')/f,qa/'variants'/f)
for f in ('synthetic10.json','receipt10.json'):
 run=Path((w/'synthetic.log').read_text().splitlines()[-2])
 copy(run/f,qa/'Beleg'/f)
for f in ('negative09-original synthetic10-original negative-fresh negative09 08 synthetic release-views owner-dist living release grants-final grants-initial recheck recheck-build recheck-grants recheck-receipt probe webkit-pixels neg-overflow neg-error neg-axe motion interaction checks crosscheck content film3 film2 focus conformity qualify nojs browser http test-final check-final build repro parity collision'.split()):
 path=w/(f+'.log')
 (qa/path.name).write_text(sanitize(path.read_text()))
for x in [*list((w/'next').glob('*receipt.json')),w/'next/focus-DE.json',w/'next/conformity.json']:
 copy(x,qa/x.name)
for folder in ('qa/after','qa/matrix','interaction'):
 for x in (w/folder).glob('*.json'):
  copy(x,qa/'Messwerte'/folder.split('/')[-1]/x.name)
for file in ['scripts/public08.py','tests/inputs08.sha256','tests/negative09.py','tests/distribution08.py']:
 copy(Path(file),qa/'Transport'/file)
patch=subprocess.check_output(['git','diff','--no-ext-diff',base,head,'--','src','scripts','variants','tests','docs','PROJECT_STATE.md','ARCHITECTURE.md','ROADMAP.md','CHANGELOG.md'])
(p/'Code.patch').write_bytes(patch)
(p/'Stand.json').write_text(json.dumps(dict(base=base,tested=test,head=head,branch=git('branch','--show-current'),generation_sha256=generation,fixture_pin_sha256=pin,private_base_sha256=sha(w/'base.bundle'),review_input_sha256=sha(Path('../Audit/SHAYE_ODA_Independent_Review_R02.zip')),previous_sha256=sha(o/'SHAYE-Owner-Design-Review-Result.zip'),commits=git('log','--format=%H %s',base+'..HEAD').splitlines()),indent=2,ensure_ascii=False))
report=f"""# SHAYE 0.9.0 · Owner Design Audit R02

**Entwicklung lokal konsolidiert · Veröffentlichung HOLD**

Am 29.12.2026 wurden alle 21 persönlichen Anforderungen und acht Zusatzbefunde einzeln geprüft. Die [Einzelabnahme](OWNER_DESIGN_AUDIT_STATUS.csv) enthält die Originalkriterien, den vorherigen Reviewstatus, Codeorte, Befehle und Nachweise. 20 PASS und 9 PARTIAL beziehen sich auf die dokumentierten Tests. Die persönliche Abnahme steht aus.

[Vergleich](Vergleich.html) · [Creative Direction](CREATIVE_DIRECTION.md) · [Eigentümerentscheidungen](OWNER_DECISIONS.md) · [Header-Matrix](HEADER_MATRIX.csv)

## Ausgang und Sicherung

Der aktive Checkout auf development begann bei {base}. Der andere lokale Foundation-Checkout stand auf 0121b87. Die Eingangsarchive wurden anhand ihrer Prüfsummen kontrolliert. Der private Git-Bestand wurde als Bundle gesichert und in einem separaten Checkout mit Git fsck geprüft. Die vorherige E-Generation und Referenzbilder bleiben lokal. Stand.json enthält die Prüfsummen. Kein Push oder Deployment.

- Getesteter Quellstand {test}
- HEAD einschließlich Dokumentation {head}
- SHA-256 der privaten Generation {generation}
- SHA-256 des synthetischen Vertrags {pin}

Die Browserquittungen beziehen sich auf den Quellstand. Der Folgecommit verändert ausschließlich Dokumentation. npm run check und npm test liefen am finalen HEAD erneut erfolgreich. Der Arbeitsbaum war sauber.

## Galerie und Projektstruktur

Der geprüfte ODA-01-Patch verlor bei voller Überdeckung #strategie und #tafel-1, bei teilweiser Überdeckung #tafel-1. Ohne Ziel entstand ein TypeError. QA/repro.log enthält die Reproduktion. Die neue Zuordnung verwendet die Asset-ID des gemeinsamen Quellbilds über verschiedene Derivate hinweg. Anker der wegfallenden Tafeln stehen am erhaltenen Motiv. Ein vorhandener Modulname bleibt erhalten. Bei leerem Bestand bleibt ein Sprungziel ohne leere Galerie.

Die Prüfung der zwölf Projektseiten ergab 60 entfallende Wiederholungen und 49 zusätzliche Tafeln. Die Galerie entfällt bei Oase, Frontend Magazin und Kinderbuch vollständig. Alle 109 Ziele sind im DOM, als Querverweis und beim Direktaufruf mit und ohne JavaScript erreichbar. Text und Bildreihenfolge wurden gegen die Ausgangsdokumente geprüft. Sieben Journalartikel behalten ihre Titel und Absatztexte.

## Statische Auslieferung

Die ausgewählte E-Gestaltung wird nach dem Astro-Build mit derselben Komposition wie in der Vorschau angewendet. Der Prüfvertrag verlangt E an jedem HTML-Dokument und prüft feste Hashes und alle Verweise. Ein gewöhnlicher HTTP-Server lieferte die 18 Seiten direkt aus. Der Browsertest prüfte 27 Dateien und 296 Verweise. Der Vergleich mit einem separat komponierten E-Build derselben synthetischen Inhalte ergab identische Titel, Styles, DOM und 36 identische PNG-Aufnahmen. Die Vorschau im Ordner Export nutzt verkleinerte JPEGs. QA/release-views.log enthält die ursprünglichen PNG-Hashes.

Die zwei freigegebenen Testmotive verweisen auf eine Serie und einen Case. Der private Slider behält Streetart, Architektur, Landschaft und Oase. Private Einträge verschwinden aus der synthetischen Nutzungsbilanz und dem Snapshot. Ein zusätzlicher Test mit 17 Routen und ohne freigegebene Motive ergab den reinen Textauftakt. Fehlende Ziele, geänderte Bytes, fehlende Bild- oder Schriftfreigaben und interne Pfade wurden abgewiesen. Lab und System bleiben intern. Die tatsächliche Veröffentlichung bleibt mit Exit 2 gesperrt. Keine Rechte wurden erteilt.

## Historische Fehler und Vertragswechsel

QA/negative09-original.log und QA/synthetic10-original.log enthalten die Originalfehler mit ersetzten lokalen Pfaden. Die fünf HTML-Dokumente des Transportprofils sowie CSS und JS hatten nach Änderungen an Komponenten und Client andere Hashes beziehungsweise Dateinamen. Die geänderten Eingänge und sieben Ausgabedateien wurden nach zwei identischen Neubauten neu gebunden. Der frische Lauf prüfte 15 Browserfälle, 26 negative Fälle, 86 Verweise und elf zusätzliche Ablehnungen.

Die frühere R10-Routenliste verlangte zusätzlich Lab und dessen Detailseite. Der neue Vertrag umfasst 18 Routen, 52 Eingänge und 366 Nutzungen. Die frühere Quittung bleibt historisch. Der neue Lauf bestand 162 HTTP-Fälle und 453 Manipulationsversuche. Acht nachträgliche Quittungsmanipulationen wurden abgewiesen. Die Kopie der Fixture wurde außerhalb des Repositories mit vorhandenen Abhängigkeiten geprüft. Der erste Kopierversuch per git ls-files erfasste den ignorierten Fixture-Ordner nicht. Die geprüfte Kopie enthält ihn vollständig. Der erste private Slider-Test scheiterte am fehlenden Software-Nachweis. Die isolierte 17-Routen-Prüfung lässt dieses Projekt aus. Der separate 18-Routen-Test verwendet synthetische Nachweise.

## Browser und Gestaltung

- Chromium 161.0.8219.4, Firefox 162.0.1, WebKit 27.2. Je 639 Studienfälle, darunter 213 für E. Zusätzlich je 312 E-Ansichten aus 13 Seiten, sechs Breiten, zwei Themes und zwei Bewegungseinstellungen.
- Die eigenständige Basissuite meldete 234 Browserfälle und 65 Funktionsprüfungen. Der NoJS-Lauf prüfte 51 Routen. Tastatur, Fokus, Textvergrößerung und echter Chromium-Browserzoom bei 200 % wurden separat geprüft. Touch wurde in Chromium emuliert.
- Zwölf Interaktionskontexte mit sichtbarem Index, Slider, Dialog, Galerie und Tester. Keine axe-Verstöße oder Seitenfehler in diesen Zuständen. Die drei erzwungenen Fehler führten jeweils zu Exit 1. Videowiedergabe per Klick mit Testhandler, Pause und Seek über die Medien-API. Die native Bedienoberfläche auf realen Geräten bleibt zu prüfen.
- Der strikte WebKit-Lauf scheiterte bei 1920 px an einer Differenz von 0.015625 CSS-Pixel zwischen den Fototeasern. Der Nachtest protokolliert die Differenz und prüft die gerundeten oberen und unteren Bildkanten. Diese stimmen überein. Das Layout blieb unverändert. QA/probe.log und QA/webkit-pixels.log dokumentieren beide Läufe.
- 36 Motive in vier Darstellungen, 204 Header-Zustände und 48 zusätzliche Interaktionsbilder. Die lokale Vergleichsseite enthält die 17 Originalreferenzen mit PA2, ODA-01 und R02. Das portable Paket enthält ODA-01 und R02 als Bildpaare in zwei Ansichten. Die Originaldateien bleiben lokal.

## Offene Grenzen

A03, A05, A07 und A10 betreffen Kurzname, Header, Versalien und Motivwahl. Die Vorschläge stehen in OWNER_DECISIONS.md. A08 bleibt wegen der fehlenden realen Freigaben offen. A06 enthält zehn geprüfte Dateien und 140 Rasterproben. Bei Rift treten bei extremen Achsenkombinationen noch Schnittflächen auf. Die Maskenprobe bei 100 px nutzt die tatsächlich vorhandenen Zeichen und einen Schwellenwert von 100. Sie liefert keine universelle typografische Untergrenze.

F01 und N06 betreffen die Ladephase. Der Film zeigt bei 100 ms Latenz und 500000 Byte/s zuerst die Wortmarke, danach das Bild. Auf dem gelben Manifest ist kurz eine Ersatzschrift sichtbar. Akzeptabel sind lesbarer Text, stabile Flächen und ein nachvollziehbarer Bildaufbau. Der Schriftwechsel bleibt zur Sichtung offen. 386 Videoframes bei 25 fps und 108 Einzelmessungen mit maximal 0.626 s Abstand belegen diesen Lauf.

F03 bleibt durch die Profilquelle von 800 × 400 px begrenzt. Die vollständige Ansicht nutzt contain. Bei DPR 2 ist die Breite auf 400 CSS-Pixel begrenzt. Eine größere Vorlage des identischen Motivs wurde nicht gefunden. Keine künstliche Hochskalierung.

**Freigabegrenzen** bleiben persönliche Sichtung, Einzelrechte, reale Safari- und Windows-Geräte, Hosting und Prüfung der später tatsächlich freigegebenen Ausgabe.
"""
(p/'ABNAHME.md').write_text(report)
(p/'START_HIER.md').write_text("""# SHAYE · R02

ABNAHME.md und OWNER_DESIGN_AUDIT_STATUS.csv enthalten Ergebnis und Einzelprüfung. Vergleich.html öffnet die lokalen Bildpaare. Stand.json bindet den Patch und die Generation. SHA256SUMS.txt prüft die Paketdateien. QA enthält Protokolle, Messungen und die ergänzenden Testskripte. Private Prüfungen setzen den lokalen Foundation-Checkout und die E-Vorschau voraus. Für diese Prüfungen die Skripte aus QA verwenden und R sowie SHAYE_STUDIES auf den jeweiligen lokalen Prüf- und Generationenordner setzen.

## Synthetische Reproduktion

In einer frischen Kopie von Fixture mit Node 26, Python und Playwright arbeiten. Die fünf Mediendateien wurden für den Test synthetisch erzeugt. Die Testfreigaben gelten nur für diese Daten.

    npm ci --no-audit --no-fund
    python -m pip install -r requirements.txt
    python -m playwright install chromium firefox webkit
    mkdir .local
    python -B variants/test_owner.py
    python -B tests/owner_distribution.py
    python -B grants.py
    python -B scripts/synthetic10.py
    python -B tests/receipt10.py ../QA/Beleg
    python -B tests/synthetic10.py

Die Abhängigkeiten wurden bei der Paketprüfung aus der vorhandenen lokalen Installation genutzt. Für den Bildvergleich R auf einen neuen leeren Ordner setzen und python -B release_views.py einmal ausführen. Die Fixture ist ausschließlich eine Testumgebung. Die privaten Originale, Schriften und das produktive Portfolio sind nicht enthalten.
""")
for name in ['OWNER_DESIGN_AUDIT_STATUS.csv','CREATIVE_DIRECTION.md','ABNAHME.md','OWNER_DECISIONS.md','HEADER_MATRIX.csv','Stand.json']:
 copy(p/name,w/name)
local=(w/'ABNAHME.md').read_text().replace('](CREATIVE_DIRECTION.md)','](CREATIVE_DIRECTION.md)').replace('QA/','Review/QA/')
(w/'ABNAHME.md').write_text(local)
print('Prepared',len(list(p.rglob('*'))))
