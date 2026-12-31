#!/usr/bin/env python3
"""Synthetic Chromium browser tests against exact HTML bytes. No external traffic."""
from pathlib import Path
import hashlib,json,os,traceback,base64,re
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; O=R/'reference/SHAYE-Content-Desk-V1.1.html'; E=R/'evidence'; E.mkdir(exist_ok=True)
results=[]; errors=[]; requests=[]
def check(name,fn):
 try: fn();results.append({'name':name,'status':'PASS'});print('PASS',name,flush=True)
 except Exception as e: results.append({'name':name,'status':'FAIL','detail':str(e)});print('FAIL',name,str(e),flush=True);traceback.print_exc()
def eq(a,b): assert a==b,(a,b)
def panel(p,id):
 if p.locator('#mobilePanel').is_visible():p.locator('#mobilePanel').select_option(id)
 else:p.locator(f'.side nav a[href="#{id}"]').click()
 assert p.locator('#'+id).is_visible()
def fill(p,id,val):p.locator('#'+id).fill(val)
def sel(p,id,val):
 if id.startswith('m-') and not p.locator('#'+id).count():p.get_by_role('button',name=id.split('-')[1]+' bearbeiten',exact=True).click()
 p.locator('#'+id).select_option(val)
def depth(p,d):p.locator(f'[data-depth="{d}"]').click()
def snap(p):return p.evaluate('snapshot()')
def missing(p):return p.evaluate('validate().missing')
def dl(p,id):
 with p.expect_download(timeout=7000) as d:p.locator('#'+id).click()
 return d.value.suggested_filename,Path(d.value.path()).read_bytes()
def media(p,name):
 panel(p,'medien');p.locator('#addMedia').click();m=p.evaluate('state.media.at(-1).id');fill(p,'m-'+m+'-filename',name);return m
def upload(p,raw):
 p.locator('#status').evaluate("el=>el.textContent=''");p.locator('#draftFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':raw});expect(p.locator("#status")).to_contain_text(re.compile("Entwurf geöffnet|nicht geöffnet"),timeout=5000)
def main():
 with sync_playwright() as pw:
  b=pw.chromium.launch(**chromium_options(pw),headless=True,args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},color_scheme='dark',accept_downloads=True);c.route('http://**/*',lambda r:r.abort());c.route('https://**/*',lambda r:r.abort())
  def fresh(old=False):
   p=c.new_page();p.set_default_timeout(3000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content((O if old else H).read_text());
   if not old:panel(p,'auftrag')
   return p
  p=fresh()
  def structure():
   eq(p.evaluate('[types.length,moduleTypes.length,routes.length]'),[10,16,44]);eq(p.locator('.section:not([hidden])').count(),1);assert p.locator('#downloadBottom').is_disabled();assert p.evaluate('(()=>{const a=[...document.querySelectorAll("[id]")].map(e=>e.id);return a.length===new Set(a).size&&[...document.querySelectorAll(".field input,.field select,.field textarea")].every(e=>e.labels.length)})()')
  check('Struktur: 10 Profile, 16 Module, 44 Routen, IDs/Labels und Export-Gate',structure)
  def modes():
   fill(p,'f-title','Rift – synthetischer Test');eq(p.locator('#f-id').input_value(),'rift-synthetischer-test');fill(p,'f-summary','Test');assert 'Ungesicherte' in p.locator('#saveState').inner_text();panel(p,'inhalt');depth(p,'expert');fill(p,'f-research','Testrecherche');before=snap(p);counts=[]
   for d in ['quick','standard','expert']:
    depth(p,d);counts.append(p.locator('#inhalt .field:not([hidden])').count());eq(snap(p),before);assert p.locator('#f-research').is_visible()
   assert counts[0]<counts[1]<counts[2],counts;depth(p,'quick');assert not p.locator('#f-strategy').is_visible();p.locator('#inhalt .more-fields').click();assert p.locator('#f-strategy').is_visible();p.locator('#inhalt .more-fields').click();assert not p.locator('#f-strategy').is_visible();panel(p,'auftrag');sel(p,'f-type','software');panel(p,'inhalt');depth(p,'expert');fill(p,'f-purpose','Zweck');panel(p,'auftrag');sel(p,'f-type','case');panel(p,'inhalt');eq(p.locator('#f-research').input_value(),'Testrecherche');panel(p,'auftrag');sel(p,'f-type','software');panel(p,'inhalt');eq(p.locator('#f-purpose').input_value(),'Zweck')
  check('3 Eingabetiefen, optionale Felder, Navigation, Profilerhalt, Slug und Dirty-Status',modes)
  def review():
   panel(p,'inhalt');depth(p,'expert');fill(p,'f-verifiedHead','abc');depth(p,'quick');panel(p,'review');eq(p.locator('#reviewGroups .review-group').count(),4);p.locator('#reviewGroups .issue-link').filter(has_text='Software-Commit').click();eq(p.evaluate('document.activeElement.id'),'f-verifiedHead');fill(p,'f-verifiedHead','a'*40);assert not any('Software-Commit' in x for x in missing(p));panel(p,'review');p.locator('#reviewGroups .issue-link').filter(has_text='KI-Weitergabe nicht ausdrücklich').click();eq(p.evaluate('document.activeElement.id'),'f-aiPermission');sel(p,'f-aiPermission','allowed');panel(p,'review');p.locator('#reviewGroups .issue-link').filter(has_text='Zulässigen KI-Dienst').click();eq(p.evaluate('document.activeElement.id'),'f-aiService');fill(p,'f-aiService','Synthetisch');panel(p,'review');p.locator('#reviewGroups .issue-link').filter(has_text='Übergeordnete Nutzungsrechte').click();eq(p.evaluate('document.activeElement.id'),'f-rightsBasis');assert 'HOLD' in p.locator('.inspector').inner_text()
  check('Review: vier Dimensionen und direkte Feldnavigation',review)
  def med():
   panel(p,'medien');png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0uYAAAAASUVORK5CYII=');p.locator('#mediaFiles').set_input_files({'name':'test.png','mimeType':'image/png','buffer':png});eq(p.evaluate('state.media[0].id'),'M01');eq(p.locator('.thumb').count(),1);fill(p,'m-M01-filename','test-neu.png');eq(p.locator('.thumb').count(),0);assert p.evaluate('state.media[0].bytes===null');m=media(p,'TEST-NEU.png');assert any('doppelter Dateiname' in x for x in missing(p));panel(p,'review');p.locator('#reviewGroups .issue-link').filter(has_text='doppelter Dateiname').click();eq(p.evaluate('document.activeElement.id'),'m-'+m+'-filename');fill(p,'m-'+m+'-filename','second.jpg');p.get_by_role('button',name=m+' nach oben').click();eq(p.evaluate('state.media.map(m=>m.id)'),['M02','M01']);p.get_by_role('button',name='M01 bearbeiten').click();p.get_by_role('button',name='M01 entfernen').click();eq(media(p,'third.jpg'),'M03');eq(media(p,'clip.mp4'),'M04')
  check('Medien: Auswahl, Vorschauinvalidierung, Dublette, Sortierung, stabile IDs',med)
  def modules():
   panel(p,'module');p.locator('#addModule').click();sel(p,'mod-0-type','comparison');fill(p,'mod-0-refs','M02,M02');assert any('verschiedene Bilder' in x for x in missing(p));fill(p,'mod-0-refs','M02,M03');assert not any('Abschnitt 1' in x for x in missing(p));panel(p,'medien');p.get_by_role('button',name='M03 bearbeiten').click();sel(p,'m-M03-selected','no');panel(p,'review');p.locator('#reviewGroups .issue-link').filter(has_text='nicht zur Einbindung ausgewählt').click();eq(p.evaluate('document.activeElement.id'),'mod-0-refs');panel(p,'medien');p.get_by_role('button',name='M03 bearbeiten').click();sel(p,'m-M03-selected','yes');p.get_by_role('button',name='M04 bearbeiten').click();fill(p,'m-M04-posterRef','M99');panel(p,'review');p.locator('#reviewGroups .issue-link').filter(has_text='Video-Poster').click();eq(p.evaluate('document.activeElement.id'),'m-M04-posterRef');fill(p,'m-M04-posterRef','M02');panel(p,'module');p.evaluate('state.modules=[];renderModules();refresh()');types=p.evaluate('moduleTypes')
   for i,t in enumerate(types):
    p.locator('#addModule').click();sel(p,f'mod-{i}-type',t);refs='M02' if t in {'cover','split','poster','palette','type','full','grid','process','sketch','moodboard','spreads'} else 'M02,M03' if t=='comparison' else 'M04' if t=='video' else '';fill(p,f'mod-{i}-refs',refs)
   eq(p.evaluate('state.modules.map(m=>m.type)'),types);assert not any(x.startswith('Abschnitt ') for x in missing(p)),missing(p)
  check('Alle 16 Modultypen; Vergleich, nicht ausgewählte Medien und Posterprüfung',modules)
  p.close()
  minimum={'case':{'role':'Eigenleistung','idea':'Konzept'},'professional':{'employer':'Testorganisation','contribution':'Eigenleistung','workContext':'Kontext'},'series':{'photoStory':'Testserie'},'family':{'fontStory':'Testschrift'},'software':{'purpose':'Zweck','features':'Merkmal'},'post':{'intro':'Einleitung'},'profile':{'positioning':'Testposition'},'experiment':{'concept':'Konzept'},'download':{'downloadName':'Testdatei','downloadDescription':'Zweck'},'other':{'changeContent':'Änderung'}}
  for t,fields in minimum.items():
   def profile(t=t,fields=fields):
    q=fresh();sel(q,'f-type',t);fill(q,'f-title','Synthetic '+t);fill(q,'f-summary','Synthetic summary');panel(q,'inhalt');depth(q,'expert')
    for k,value in fields.items():fill(q,'f-'+k,value)
    if t=='series':
     m=media(q,'photo.jpg');fill(q,'m-'+m+'-alt','Motiv');fill(q,'m-'+m+'-caption','Testaufnahme');fill(q,'m-'+m+'-rightsBasis','Nur synthetisch')
    if t=='family':media(q,'test.woff2')
    eq(missing(q),[]);panel(q,'export');name,data=dl(q,'downloadReport');assert name.endswith('-LOKAL.md') and b'**Release:** HOLD' in data and b'Content Desk 2.5.2' in data;q.close()
   check('Profil '+t+' – Pflichtfelder und echter Markdown-Download',profile)
  def migration():
   old=fresh(True);fill(old,'f-title','Legacy Test');fill(old,'f-summary','Legacy Summary');fill(old,'f-role','Legacy Rolle');fill(old,'f-idea','Legacy Idee');old.locator('#addMedia').click();fill(old,'m-M01-filename','old.jpg');_,raw=dl(old,'saveDraft');legacy=json.loads(raw);old.close();q=fresh();upload(q,raw);eq(q.evaluate('state.fields.title'),'Legacy Test');_,new=dl(q,'saveDraft');new=json.loads(new);eq(new['version'],'1.6')
   for k in ['fields','media','modules','nextMedia']:eq(new[k],legacy[k])
   legacy['version']='1.0';upload(q,json.dumps(legacy).encode());eq(snap(q)['fields'],new['fields']);upload(q,json.dumps(new).encode());eq(snap(q),new);panel(q,'medien');q.get_by_role('button',name='M01 entfernen').click();_,raw2=dl(q,'saveDraft');upload(q,raw2);eq(media(q,'next.jpg'),'M02');q.close()
  check('Original-V1.1-Export, synthetische V1.0-Migration, V2.0-Roundtrip und ID-Fortführung',migration)
  def invalid():
   q=fresh();fill(q,'f-title','Unverändert');before=snap(q)
   for mutation in ['invalid-select','wrong-type','too-long','duplicate-media','bad-date','bad-number']:
    obj=json.loads(json.dumps(before))
    if mutation=='invalid-select':obj['fields']['type']='unknown'
    if mutation=='wrong-type':obj['fields']['title']=['bad']
    if mutation=='too-long':obj['fields']['title']='a'*301
    if mutation=='duplicate-media':obj['media']=[{'id':'M01'},{'id':'M01'}]
    if mutation=='bad-date':obj['fields']['postDate']='2026-02-31'
    if mutation=='bad-number':obj['fields']['weight']='not-a-number'
    upload(q,json.dumps(obj).encode());assert 'nicht geöffnet' in q.locator('#status').inner_text();eq(snap(q),before)
   assert 'Ungesicherte' in q.locator('#saveState').inner_text();q.close()
  check('Ungültige Importe transaktional abgewiesen; Daten und Dirty-Status erhalten',invalid)
  def exports():
   q=fresh();fill(q,'f-title','<img src=x onerror=alert(1)>');panel(q,'export');assert q.locator('#downloadReport').is_disabled();name,data=dl(q,'downloadDraftReport');assert name.endswith('-ENTWURF-LOKAL.md');q.locator('#previewReport').click();assert '<img src=x' in q.locator('#report').inner_text();eq(q.locator('#report img').count(),0);q.locator('#copyReport').click();expect(q.locator("#status")).to_contain_text(re.compile("Bericht (kopiert|markiert)"),timeout=5000);q.locator('#reset').click();eq(q.locator('#workspaceTitle').inner_text(),'Unbenannter Entwurf');panel(q,'export');eq(q.locator('#previewReport').inner_text(),'Bericht anzeigen');assert not q.locator('#report').is_visible();q.close()
  check('Entwurfsdownload, Vorschau als Text, Kopierweg und Reset',exports)
  def update():
   q=fresh();sel(q,'f-operation','update');fill(q,'f-title','Update');fill(q,'f-summary','Test');fill(q,'f-target','/%2e%2e/x');assert any('Traversal' in x for x in missing(q));fill(q,'f-target','/oase/#tafel-3');fill(q,'f-targetDetail','Gezielte Änderung');eq(missing(q),[]);sel(q,'f-type','software');panel(q,'inhalt');depth(q,'expert');fill(q,'f-repo','https://user:pass@example.com/');assert any('HTTPS' in x for x in missing(q));fill(q,'f-repo','https://example.com/');eq(missing(q),[]);q.close()
  check('Änderungsauftrag, Pfadvalidierung und URL-Zugangsdaten',update)
  def sharing():
   q=fresh();fill(q,'f-title','Sharing');fill(q,'f-summary','synthetic');panel(q,'inhalt');depth(q,'expert');fill(q,'f-role','Test');fill(q,'f-idea','Test');a=media(q,'allowed.jpg');d=media(q,'restricted.jpg');e=media(q,'evidence.jpg')
   panel(q,'rechte');fill(q,'f-aiService','synthetisch');sel(q,'f-aiPermission','allowed');panel(q,'medien')
   for m in [a,d,e]:sel(q,'m-'+m+'-aiShare','allowed')
   sel(q,'m-'+d+'-rights','restricted');sel(q,'m-'+e+'-role','evidence');panel(q,'export');q.locator('#previewReport').click();text=q.locator('#report').inner_text();part=text.split('Privater Prüfvermerk: vorgemerkte Dateien')[1].split('Nicht ausgewählte Medien')[0];assert 'allowed.jpg' in part and 'restricted.jpg' not in part and 'evidence.jpg' not in part;assert '**Release:** HOLD' in text;q.close()
  check('KI-Medienliste schließt beschränkte Medien und reine Belege aus; HOLD bleibt',sharing)
  def dimensions():
   q=fresh();fill(q,'f-title','RIFT – Typografische Studie (synthetisch)');fill(q,'f-summary','Synthetisches Beispiel für die visuelle Qualifikation.');q.evaluate('window.scrollTo(0,0)');q.screenshot(path=str(E/'desktop-dark.png'));q.locator('#theme').click();eq(q.evaluate('document.documentElement.dataset.theme'),'light');q.screenshot(path=str(E/'desktop-light.png'));q.locator('#theme').click();panel(q,'review');q.evaluate('window.scrollTo(0,0)');q.screenshot(path=str(E/'review-dark.png'))
   for w in [320,390,768,1024,1440]:
    q.set_viewport_size({'width':w,'height':900})
    for id in ['projects','auftrag','inhalt','praesentation','medien','module','rechte','review','export']:
     panel(q,id);assert q.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,id,q.evaluate('document.documentElement.scrollWidth'))
    if w==390:panel(q,'auftrag');q.screenshot(path=str(E/'mobile-dark.png'))
   q.set_viewport_size({'width':1440,'height':900});panel(q,'auftrag');q.locator('#f-title').focus();q.keyboard.press('Tab');eq(q.evaluate('document.activeElement.id'),'f-id');q.emulate_media(reduced_motion='reduce');eq(q.evaluate("getComputedStyle(document.documentElement).scrollBehavior"),'auto');q.close()
  check('5 Viewports × 9 Bereiche, Light/Dark, Tastaturfolge, Reduced Motion',dimensions)
  check('Keine unbeabsichtigten HTTP(S)-Anfragen und JavaScript-Laufzeitfehler',lambda:(eq(requests,[]),eq(errors,[])))
  browser=b.version;b.close()
 report={'browser':browser,'method':'Chromium set_content, HTTP(S) intercepted; file:// blocked by environment','sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'results':results,'runtime_errors':errors,'http_requests':requests};(E/'test-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(f"{sum(r['status']=='PASS' for r in results)}/{len(results)} PASS")
 if any(r['status']!='PASS' for r in results):raise SystemExit(1)
if __name__=='__main__':main()
