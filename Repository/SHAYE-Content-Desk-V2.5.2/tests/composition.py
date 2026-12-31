#!/usr/bin/env python3
"""Actual browser interactions against the exact V2.0 HTML; synthetic fixtures only."""
from pathlib import Path
import hashlib, json, os, traceback, time
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
from media import raster,fixture,save,open_json
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; results=[]; errors=[]; foreign=[]
def check(name,fn):
 try: detail=fn();results.append({'name':name,'status':'PASS','detail':detail});print('PASS',name,detail or '',flush=True)
 except Exception as e:results.append({'name':name,'status':'FAIL','detail':str(e)});print('FAIL',name,str(e),flush=True);traceback.print_exc()
def eq(a,b):assert a==b,(a,b)
def panel(p,id):
 if p.locator('#mobilePanel').is_visible():p.locator('#mobilePanel').select_option(id)
 else:p.locator(f'.side nav a[href="#{id}"]').click()
def click(p,id):p.locator('#'+id).click()
def add(p,t):p.get_by_role('button',name='Modul '+t+' hinzufügen',exact=True).click()
def choose(p,id,verb='zuordnen'):p.get_by_role('button',name=id+' '+verb,exact=True).click()
def setup(p):
 panel(p,'medien');p.locator('#mediaFiles').set_input_files([fixture('01-hero.png',raster(0),'image/png'),fixture('02-process.png',raster(1),'image/png'),fixture('03-result.png',raster(2),'image/png'),fixture('04-film.webm',b'video','video/webm')]);panel(p,'module')
def main():
 with sync_playwright() as pw:
  b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},color_scheme='dark',accept_downloads=True)
  def fresh(old=False):
   p=c.new_page();p.set_default_timeout(6000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content((R/'reference/SHAYE-Content-Desk-V1.4.html' if old else H).read_text());panel(p,'module');return p
  def library():
   p=fresh();setup(p);eq(p.locator('#moduleLibrary button').count(),16);types=p.evaluate('moduleTypes')
   for i,t in enumerate(types):
    add(p,t)
    if t in ['cover','split','poster','palette','type','full','grid','process','sketch','moodboard','spreads','comparison']:choose(p,'M01')
    if t=='comparison':choose(p,'M02')
    if t=='video':choose(p,'M04')
    eq(p.locator('#moduleEditor .field').count(),5)
   eq(p.evaluate('state.modules.map(m=>m.type)'),types);assert not any(x.startswith('Abschnitt ') for x in p.evaluate('validate().missing'));eq(p.locator('.comp-module').count(),16);p.close();return 'Alle 16 über sichtbare Bibliothek hinzugefügt, passende Medien visuell zugeordnet.'
  check('16 visuelle Modultypen / RC1-Kardinalitäten',library)
  def eligibility():
   p=fresh();setup(p);panel(p,'medien');p.get_by_role('button',name='M02 bearbeiten').click();p.locator('#m-M02-role').select_option('evidence');p.get_by_role('button',name='M03 bearbeiten').click();p.locator('#m-M03-selected').select_option('no');panel(p,'module');add(p,'cover');eq(p.locator('.comp-candidate').count(),1);choose(p,'M01');eq(p.evaluate('state.modules[0].refs'),'M01');eq(p.locator('.comp-candidate').count(),0);p.locator('#mod-0-type').select_option('video');eq(p.evaluate('state.modules[0].refs'),'M01');assert any('Medientyp video' in x for x in p.evaluate('validate().missing'));choose(p,'M04');eq(p.evaluate('state.modules[0].refs'),'M01, M04');p.get_by_role('button',name='Referenz 1 entfernen').click();eq(p.evaluate('state.modules[0].refs'),'M04');assert not any(x.startswith('Abschnitt ') for x in p.evaluate('validate().missing'));p.close();return 'Beleg, nicht ausgewählt und falscher Typ ausgeschlossen; Typwechsel erhält Daten und prüft erneut.'
  check('Medientypen, Belege und Referenzkonflikte',eligibility)
  def replace_order():
   p=fresh();setup(p);add(p,'cover');choose(p,'M01');before=p.evaluate('state.media.map(m=>[m.rights,m.aiShare])');choose(p,'M02','ersetzen');eq(p.evaluate('state.modules[0].refs'),'M02');add(p,'comparison');choose(p,'M01');choose(p,'M03');p.get_by_role('button',name='Referenz 2 nach oben').click();eq(p.evaluate('state.modules[1].refs'),'M03, M01');p.get_by_role('button',name='Referenz 1 entfernen').click();assert any('mindestens zwei verschiedene Bilder' in x for x in p.evaluate('validate().missing'));choose(p,'M02');eq(p.evaluate('state.media.map(m=>[m.rights,m.aiShare])'),before);p.close();return 'Bestätigter Austausch, Tastatur-Schaltflächen und unveränderte Nutzungsangaben.'
  check('Einzelmedium ersetzen, Mehrfachreferenzen umordnen',replace_order)
  def drag():
   p=fresh();setup(p);add(p,'cover');choose(p,'M01');add(p,'overview');p.locator('#mod-1-title').fill('Konzept');add(p,'full');choose(p,'M02');click(p,'compCompact');p.locator('[data-module-index="2"] .comp-grip').drag_to(p.locator('[data-module-index="0"] .comp-module-head'));eq(p.evaluate('state.modules.map(m=>m.type)'),['full','cover','overview']);p.get_by_role('button',name='Abschnitt 1 nach unten').focus();p.keyboard.press('Enter');eq(p.evaluate('state.modules.map(m=>m.type)'),['cover','full','overview']);eq(p.evaluate('state.modules.map(m=>m.refs)'),['M01','M02','']);p.close();return 'Tatsächliches Drag & Drop und Enter über Pfeil-Button.'
  check('Sequenzierung via Maus und Tastatur',drag)
  def templates():
   p=fresh();add(p,'cover');p.locator('#mod-0-title').fill('Nicht verlieren');p.locator('#compTemplate').select_option('type');click(p,'compApplyTemplate');eq(p.evaluate('state.modules.length'),7);eq(p.evaluate('state.modules[0].title'),'Nicht verlieren');p.get_by_role('button',name='Abschnitt 1 bearbeiten').click();p.get_by_role('button',name='Duplizieren',exact=True).click();eq(p.evaluate('state.modules[1].title'),'Nicht verlieren');p.locator('#mod-1-title').fill('Unabhängig');eq(p.evaluate('state.modules[0].title'),'Nicht verlieren');p.get_by_role('button',name='Abschnitt 2 entfernen').click();eq(p.evaluate('state.modules.length'),7);click(p,'starterModules');eq(p.evaluate('state.modules.map(m=>m.type)'),['cover','overview','process','full','closing']);p.close();return 'Additive Vorlage, unabhängiges Duplikat, bestätigte Löschung und Grundfolge.'
  check('Vorlagen / Duplikat / Entfernen',templates)
  def review():
   p=fresh();setup(p);add(p,'cover');choose(p,'M01');add(p,'comparison');p.locator('#mod-1-refs').fill('M99, M01, M01');add(p,'overview');panel(p,'review');p.locator('#reviewGroups .issue-link').filter(has_text='unbekannte Medienreferenz M99').click();eq(p.evaluate('document.activeElement.id'),'mod-1-refs');eq(p.locator('#mod-1-refs').input_value(),'M99, M01, M01');p.locator('#mod-1-refs').fill('M01, M02');assert not any(x.startswith('Abschnitt 2') for x in p.evaluate('validate().missing'));p.close();return 'Lazy Inspector; keine stille Entfernung ungültiger oder doppelter Alt-Referenzen.'
  check('Review-Sprung bei nicht aktivem Modul',review)
  def migration():
   old=fresh(True);click(old,'addModule');old.locator('#mod-0-type').select_option('comparison');old.locator('#mod-0-refs').fill('legacy.png, M02');old.locator('#mod-0-title').fill('Original 1.4');old.locator('#mod-0-notes').fill('Alte Notiz');panel(old,'medien');click(old,'addMedia');old.locator('#m-M01-filename').fill('legacy.png');click(old,'addMedia');old.locator('#m-M02-filename').fill('other.png');panel(old,'projects');raw=save(old,'backupWorkspace');old.close();p=fresh();open_json(p,'workspaceFile',raw);expect(p.locator('#status')).to_contain_text('Backup geöffnet');panel(p,'module');eq(p.locator('#mod-0-refs').input_value(),'legacy.png, M02');eq(p.evaluate('state.modules'),raw['projects'][0]['draft']['modules']);eq(p.evaluate('state.media'),raw['projects'][0]['draft']['media']);new=save(p,'saveDraft');eq(new['version'],'1.6');eq(new['modules'],raw['projects'][0]['draft']['modules']);p.close();return 'Tatsächlicher V1.4-Workspace-Export; semantisch unveränderte Medien- und Modulobjekte.'
  check('V1.4-Backup und Modulvertrag',migration)
  def session():
   p=fresh();setup(p);add(p,'cover');choose(p,'M01');active=p.evaluate('library.active');panel(p,'projects');click(p,'newProject');panel(p,'module');eq(p.locator('.comp-module').count(),0);add(p,'overview');panel(p,'projects');p.evaluate('id=>openProject(projectById(id))',active);panel(p,'module');eq(p.evaluate('state.modules[0].type'),'cover');eq(p.locator('.comp-module img').count(),1);eq(p.evaluate('mediaLinks.size'),4);p.close();return 'Keine Vermischung von Modulen, M-IDs und Medienvorschauen.'
  check('Projektisolation und Vorschau nach Wechsel',session)
  def capacity():
   p=fresh();p.evaluate("()=>{for(let i=0;i<1000;i++)makeMedia('asset-'+i+'.png');state.modules=Array.from({length:300},()=>newModule('overview'));renderAll();showPanel('module')}" );eq(p.locator('.comp-module').count(),300);before=p.evaluate('snapshot()');click(p,'addModule');eq(p.evaluate('snapshot()'),before);p.get_by_role('button',name='Abschnitt 300 bearbeiten').click();p.locator('#mod-299-type').select_option('grid');eq(p.locator('.comp-candidate').count(),24);p.locator('#compMediaSearch').fill('asset-999.png');eq(p.locator('.comp-candidate').count(),1);choose(p,'M1000');eq(p.evaluate('state.modules[299].refs'),'M1000');eq(p.locator('#moduleEditor .field').count(),5);p.close();return '300 Module, 1000 Referenzen, maximal 24 Kandidaten pro Seite, ein Editor.'
  check('Kapazität, Suchfilter und Modulgrenze',capacity)
  def visuals():
   p=fresh();setup(p);panel(p,'auftrag');p.locator('#f-title').fill('SYNTHETIC / EDITORIAL STUDY');panel(p,'module');add(p,'cover');choose(p,'M01');p.locator('#mod-0-title').fill('A visual study.');add(p,'overview');p.locator('#mod-1-title').fill('Concept / Context');p.locator('#mod-1-notes').fill('Synthetische Inhalte zur UI-Prüfung.');add(p,'comparison');choose(p,'M02');choose(p,'M03');before=p.evaluate('snapshot()');p.locator('.comp-library').evaluate('(e)=>e.open=false');p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(E/'composition-dark.png'));click(p,'theme');p.screenshot(path=str(E/'composition-light.png'));click(p,'theme');click(p,'compMobile');assert 'mobile-preview' in p.locator('#moduleList').get_attribute('class');eq(p.evaluate('snapshot()'),before);p.screenshot(path=str(E/'composition-mobile-preview.png'));click(p,'compDesktop');p.get_by_role('button',name='Abschnitt 3 bearbeiten').click();p.screenshot(path=str(E/'composition-inspector.png'))
   for w in [320,390,768,1024,1440]:
    p.set_viewport_size({'width':w,'height':900});panel(p,'module');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w;click(p,'compMobile');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w;click(p,'compDesktop')
    if w==390:p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(E/'composition-mobile.png'))
   eq(p.evaluate('snapshot()'),before);p.close();return '5 Viewports × 2 Vorschauen; Dark/Light; Vorschau verändert Daten nicht.'
  check('Schematische responsive Vorschau',visuals)
  def preview_details():
   p=fresh();setup(p);panel(p,'medien');p.get_by_role('button',name='M01 bearbeiten').click();p.locator('#m-M01-focal').fill('26% / 43%');p.locator('#m-M01-fit').select_option('contain');p.get_by_role('button',name='M04 bearbeiten').click();p.locator('#m-M04-posterRef').fill('M01');panel(p,'module');add(p,'cover');choose(p,'M01');img=p.locator('[data-module-index="0"] .comp-preview img');eq(img.evaluate('e=>e.style.objectPosition'),'26% 43%');eq(img.evaluate('e=>e.style.objectFit'),'contain');p.locator('#mod-0-fit').select_option('cover');eq(img.evaluate('e=>e.style.objectFit'),'cover');add(p,'video');choose(p,'M04');eq(p.locator('[data-module-index="1"] .comp-video-poster img').count(),1);panel(p,'medien');p.get_by_role('button',name='M01 bearbeiten').click();p.locator('#m-M01-selected').select_option('no');panel(p,'module');eq(p.locator('[data-module-index="1"] .comp-video-poster img').count(),0);p.close();return 'Fokuspunkt, Medien-/Modul-Fit und qualifizierter Posterbezug; keine Wiedergabe.'
  check('Vorschau berücksichtigt Fit, Fokus und Video-Poster',preview_details)
  def security():
   p=fresh();setup(p);add(p,'overview');p.locator('#mod-0-title').fill('<img src=https://example.invalid/x onerror=alert(1)>');p.locator('#mod-0-notes').fill('<script>alert(1)</script>');eq(p.locator('.comp-preview img').count(),0);assert '<img src=' in p.locator('.comp-preview-title').inner_text();assert '<script>' in p.locator('.comp-note').inner_text();assert 'HOLD' in p.evaluate('generateReport()');p.close();eq(errors,[]);eq(foreign,[]);return 'Textinjektion bleibt Text; keine Netzwerkaufrufe und Laufzeitfehler.'
  check('Sicherheit und keine automatische Freigabe',security)
  browser=b.version;b.close()
 report={'browser':browser,'sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'results':results,'runtime_errors':errors,'http_requests':foreign};(E/'composition-results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(f"{sum(x['status']=='PASS' for x in results)}/{len(results)} PASS");return 0 if all(x['status']=='PASS' for x in results) else 1
if __name__=='__main__':raise SystemExit(main())
