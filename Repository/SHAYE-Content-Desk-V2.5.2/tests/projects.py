#!/usr/bin/env python3
"""Synthetic V2.0 project workflows and actual loopback static hosting; never deploys."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
import json,os,hashlib,traceback,tempfile,shutil,urllib.request
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; results=[]; errors=[]; foreign=[]
def check(name,fn):
 try:fn();results.append({'name':name,'status':'PASS'});print('PASS',name,flush=True)
 except Exception as e:results.append({'name':name,'status':'FAIL','detail':str(e)});print('FAIL',name,str(e),flush=True);traceback.print_exc()
def eq(a,b):assert a==b,(a,b)
def panel(p,id):
 if p.locator('#mobilePanel').is_visible():p.locator('#mobilePanel').select_option(id)
 else:p.locator(f'.side nav a[href="#{id}"]').click()
 assert p.locator('#'+id).is_visible()
def fill(p,k,v):p.locator('#'+k).fill(v)
def click(p,k):p.locator('#'+k).click()
def snap(p):return p.evaluate('workspaceSnapshot()')
def upload(p,k,data):p.locator('#'+k).set_input_files({'name':'test.json','mimeType':'application/json','buffer':json.dumps(data).encode()})
def dl(p,k):
 with p.expect_download() as d:click(p,k)
 return json.loads(Path(d.value.path()).read_bytes())
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
with tempfile.TemporaryDirectory() as tmp:
 shutil.copyfile(H,Path(tmp)/'index.html')
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=tmp));Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/'
 with sync_playwright() as pw:
  b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},color_scheme='dark',accept_downloads=True)
  def fresh():
   p=c.new_page();p.set_default_timeout(5000);p.on('dialog',lambda d:d.accept());p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) and not r.url.startswith(url) else None);p.set_content(H.read_text());assert p.locator('#projects').is_visible();p.evaluate('''()=>{const data=new Map();Object.defineProperty(window,'localStorage',{configurable:true,value:{get length(){return data.size},getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k)}})}''');return p
  p=fresh()
  def initial():
   eq(p.evaluate('localStorage.length'),0);eq(len(snap(p)['projects']),1);assert p.locator('#persistWorkspace').is_disabled();eq(p.evaluate('routes.length'),44);assert 'HOLD' in p.locator('.inspector').inner_text();eq(urllib.request.urlopen(url).read(),H.read_bytes())
  check('Loopback HTTP-Bytevergleich und Browserkontext: Projektstart, keine automatische Ablage',initial)
  def project_work():
   panel(p,'auftrag');fill(p,'f-title','Rift Test');fill(p,'f-summary','Erster Entwurf');panel(p,'medien');click(p,'addMedia');fill(p,'m-M01-filename','test.jpg');panel(p,'module');click(p,'addModule');fill(p,'mod-0-refs','M01');panel(p,'projects');click(p,'checkpointProject');click(p,'newProject');fill(p,'f-title','Glide Test');fill(p,'f-summary','Zweiter Entwurf');panel(p,'projects');eq(len(snap(p)['projects']),2);fill(p,'projectSearch','Rift');eq(p.locator('.project-row').count(),1);p.get_by_role('button',name='Rift Test öffnen').click();eq(p.locator('#f-summary').input_value(),'Erster Entwurf');eq(p.evaluate('state.media[0].filename'),'test.jpg');eq(p.evaluate('state.modules[0].refs'),'M01');panel(p,'projects');fill(p,'projectSearch','');eq(p.locator('.project-row').count(),2);eq(p.evaluate('localStorage.length'),0)
  check('Projektisolation, Referenzen, Arbeitsstand und Suche',project_work)
  def versions():
   panel(p,'auftrag');fill(p,'f-summary','Neuere Fassung');panel(p,'projects');p.get_by_role('button',name='Version 1 wiederherstellen').click();eq(p.evaluate('state.fields.summary'),'Erster Entwurf');eq(p.evaluate('projectById().history.length'),2);eq(p.evaluate('projectById().history[1].draft.fields.summary'),'Neuere Fassung');p.get_by_role('button',name='Version 2 wiederherstellen').click();eq(p.evaluate('state.fields.summary'),'Neuere Fassung');eq(p.evaluate('projectById().history.length'),3)
  check('Versionswiederherstellung mit Schutzversion und Rückrollung',versions)
  def dup_archive():
   panel(p,'rechte');fill(p,'f-aiService','Testdienst');p.locator('#f-aiPermission').select_option('allowed');panel(p,'medien');p.locator('#m-M01-aiShare').select_option('allowed');p.locator('#m-M01-rights').select_option('restricted');panel(p,'projects');p.get_by_role('button',name='Rift Test duplizieren').click();eq(p.evaluate('state.fields.aiPermission'),'unknown');eq(p.evaluate('state.media[0].aiShare'),'unknown');eq(p.evaluate('state.media[0].rights'),'restricted');eq(p.evaluate('state.modules[0].refs'),'M01');panel(p,'projects');p.get_by_role('button',name='Rift Test – Kopie archivieren').click();p.locator('#projectFilter').select_option('archived');eq(p.locator('.project-row').count(),1);p.get_by_role('button',name='Zurückholen').click();eq(p.locator('.project-row').count(),0);p.locator('#projectFilter').select_option('all');eq(p.locator('.project-row').count(),3);p.locator('#projectFilter').select_option('active');p.get_by_role('button',name='Rift Test öffnen',exact=True).click();eq(p.evaluate('state.fields.aiPermission'),'allowed');panel(p,'projects')
  check('Duplikat ohne Freigabeübernahme, Archivierung, Rückholung',dup_archive)
  def catalog():
   raw={'format':'shaye-route-inventory','version':1,'reference':'synthetischer HEAD','routes':['/','/neu/']};upload(p,'catalogFile',raw);expect(p.locator('#catalogStatus')).to_contain_text('synthetischer HEAD');eq(p.evaluate('routes'),['/','/neu/']);panel(p,'auftrag');p.locator('#f-operation').select_option('update');fill(p,'f-target','/neu/');assert not any('Referenzinventar' in x for x in p.evaluate('validate().warnings'));fill(p,'f-target','/oase/');assert any('importierten Referenzinventar' in x for x in p.evaluate('validate().warnings'));panel(p,'projects');before=snap(p);raw['routes']=['/%2e%2e/test/'];upload(p,'catalogFile',raw);expect(p.locator('#status')).to_contain_text('nicht geöffnet');eq(snap(p),before);click(p,'resetCatalog');eq(p.evaluate('routes.length'),44)
  check('Versionierter Inventarimport, Vorschläge und Warnungen, unsicherer Pfad abgelehnt',catalog)
  def backup():
   data=dl(p,'backupWorkspace');eq(data,snap(p));click(p,'newProject');fill(p,'f-title','Nur temporär');panel(p,'projects');before=snap(p);bad=json.loads(json.dumps(data));bad['projects'][1]['id']=bad['projects'][0]['id'];upload(p,'workspaceFile',bad);expect(p.locator('#status')).to_contain_text('nicht geöffnet');eq(snap(p),before);upload(p,'workspaceFile',data);expect(p.locator('#status')).to_contain_text('Backup geöffnet');eq(snap(p),data);eq(p.evaluate('localStorage.length'),0)
  check('Tatsächlicher Gesamtbackup-Download, atomare Validierung und Wiederherstellung',backup)
  def storage():
   click(p,'enableStorage');assert p.locator('#persistWorkspace').is_enabled();eq(p.evaluate('localStorage.length'),0);click(p,'persistWorkspace');expect(p.locator('#storageStatus')).to_contain_text('Gesichert');saved=snap(p);q=fresh();q.evaluate('v=>localStorage.setItem(STORAGE_KEY,v)',p.evaluate('localStorage.getItem(STORAGE_KEY)'));eq(len(snap(q)['projects']),1);click(q,'enableStorage');eq(snap(q),saved);panel(q,'auftrag');fill(q,'f-summary','Änderung im zweiten Tab');panel(q,'projects');click(q,'persistWorkspace');p.evaluate('v=>localStorage.setItem(STORAGE_KEY,v)',q.evaluate('localStorage.getItem(STORAGE_KEY)'));click(p,'persistWorkspace');expect(p.locator('#status')).to_contain_text('anderen Tab');eq(p.evaluate('JSON.parse(localStorage.getItem(STORAGE_KEY)).projects.find(x=>x.id===library.active).draft.fields.summary'),'Änderung im zweiten Tab');click(p,'enableStorage');eq(p.evaluate('state.fields.summary'),'Änderung im zweiten Tab');click(p,'forgetStorage');eq(p.evaluate('localStorage.length'),0);assert p.locator('#persistWorkspace').is_disabled();q.close()
  check('Simulierte Browserablage: Opt-in, zweiter Kontext, Konfliktschutz, Löschung',storage)
  def failed_write():
   click(p,'enableStorage');before=snap(p);p.evaluate("()=>{localStorage.setItem=function(){throw new DOMException('synthetic quota','QuotaExceededError')}}");click(p,'persistWorkspace');expect(p.locator('#status')).to_contain_text('synthetic quota');eq(snap(p),before);eq(p.evaluate('localStorage.length'),0)
  check('Simulierte Speicherquotenüberschreitung ohne Datenverlust',failed_write)
  def migration12():
   old=c.new_page();old.set_content((R/'reference/SHAYE-Content-Desk-V1.2.html').read_text());old.locator('#f-title').fill('Original 1.2');original=dl(old,'saveDraft');old.close();panel(p,'projects');upload(p,'draftFile',original);expect(p.locator('#status')).to_contain_text('Entwurf geöffnet');eq(p.evaluate('state.fields.title'),'Original 1.2');for_compare=p.evaluate('snapshot()');eq(for_compare['fields'],original['fields']);eq(for_compare['version'],'1.6');panel(p,'projects')
  check('Tatsächlicher V1.2-Export in V2.0 importiert',migration12)
  def visual():
   p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(E/'projects-dark.png'));click(p,'theme');p.screenshot(path=str(E/'projects-light.png'));click(p,'theme');p.set_viewport_size({'width':390,'height':900});panel(p,'projects');p.screenshot(path=str(E/'projects-mobile.png'));assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.set_viewport_size({'width':1440,'height':1000});eq(errors,[]);eq(foreign,[])
  check('Dashboard Dark/Light, Mobil, keine Fremdanfragen oder Laufzeitfehler',visual)
  def denied_storage():
   q=c.new_page();q.on('dialog',lambda d:d.accept());q.set_content(H.read_text());click(q,'enableStorage');expect(q.locator('#status')).to_contain_text('nicht ausgeführt');assert q.locator('#persistWorkspace').is_disabled();q.close()
  check('Native Speicherverweigerung im originlosen Browserkontext abgefangen',denied_storage)
  browser=b.version;b.close()
 server.shutdown()
(E/'projects-results.json').write_text(json.dumps({'browser':browser,'sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'method':'Chromium set_content, storage shim with simulated cross-tab change; actual loopback HTTP bytes via urllib; browser navigation blocked by administrator; external hosting not tested','results':results,'runtime_errors':errors,'external_requests':foreign},ensure_ascii=False,indent=2)+'\n');print(f'{sum(r["status"]=="PASS" for r in results)}/{len(results)} PASS')
if any(r['status']!='PASS' for r in results):raise SystemExit(1)
