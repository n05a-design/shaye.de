#!/usr/bin/env python3
"""V2.0 browser tests: synthetic media only; no external resources."""
from pathlib import Path
import hashlib, json, os, traceback, time, io, tempfile, subprocess
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; results=[]; errors=[]; foreign=[]
def check(name,fn):
 try: detail=fn();results.append({'name':name,'status':'PASS','detail':detail});print('PASS',name,detail or '',flush=True)
 except Exception as e:results.append({'name':name,'status':'FAIL','detail':str(e)});print('FAIL',name,str(e),flush=True);traceback.print_exc()
def eq(a,b):assert a==b,(a,b)
def panel(p,id):
 if p.locator('#mobilePanel').is_visible():p.locator('#mobilePanel').select_option(id)
 else:p.locator(f'.side nav a[href="#{id}"]').click()
def click(p,id):p.locator('#'+id).click()
def edit(p,id):p.get_by_role('button',name=id+' bearbeiten',exact=True).click()
def upload(p,files,id='mediaFiles'):p.locator('#'+id).set_input_files(files)
def fixture(name,data,mime):return {'name':name,'mimeType':mime,'buffer':data}
def raster(i=0):
 im=Image.new('RGB',(480,300),[(232,229,220),(45,45,48),(222,192,76),(140,146,153)][i%4]);d=ImageDraw.Draw(im);d.rectangle((20,20,460,280),outline=(110,110,110),width=2);d.text((40,130),f'SYNTHETIC / {i:02d}',fill=(90,90,90));out=io.BytesIO();im.save(out,format='PNG');return out.getvalue()
def wait_media(p):expect(p.locator('#mediaHash')).to_be_enabled(timeout=30000)
def save(p,id):
 with p.expect_download() as d:click(p,id)
 return json.loads(Path(d.value.path()).read_bytes())
def open_json(p,id,data):upload(p,fixture('backup.json',json.dumps(data).encode(),'application/json'),id)
def main():
 with sync_playwright() as pw:
  b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},color_scheme='dark',accept_downloads=True)
  def fresh():
   p=c.new_page();p.set_default_timeout(6000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content(H.read_text());panel(p,'medien');return p
  p=fresh();png=raster(1); f1=fixture('01-study.png',png,'image/png');f2=fixture('02-copy.png',png,'image/png');font=fixture('demo.woff2',b'wOF2'+b'\0'*44,'font/woff2')
  def hashes():
   for n in [0,1,55,56,63,64,65,1024*1024-1,1024*1024,1024*1024+23,3*1024*1024+71]:
    expected=hashlib.sha256(bytes(i%251 for i in range(n))).hexdigest();actual=p.evaluate('async n=>await hashFile(new Blob([Uint8Array.from({length:n},(_,i)=>i%251)]))',n);eq(actual,expected)
   return '11 Größen inkl. Padding- und 1-MiB-Grenzen, hashlib-Referenz'
  check('Streaming SHA-256 gegen unabhängige Referenz',hashes)
  def ingest():
   upload(p,[f1,f2,font]);eq(p.locator('.media-card').count(),3);eq(p.locator('.thumb').count(),2);eq(p.evaluate('state.media.map(m=>m.id)'),['M01','M02','M03']);click(p,'mediaHash');wait_media(p);eq(p.evaluate('state.media[0].sha256'),hashlib.sha256(png).hexdigest());eq(p.evaluate('state.media[0].fileInfo'),'480 × 300 px');assert 'WOFF2' in p.evaluate('state.media[2].fileInfo');eq(p.evaluate('mediaDuplicates().size'),1);assert 'SHA-256' in p.evaluate('generateReport()');assert 'Arbeitskopie in dieser Sitzung geprüft' in p.evaluate('generateReport()');return 'Bildabmessungen, WOFF2-Header, doppelte Bytes trotz unterschiedlicher Namen'
  check('Mehrfachdateiauswahl, lokale Prüfung, Medienmanifest',ingest)
  def controls():
   click(p,'mediaTable');assert 'list-mode' in p.locator('#mediaList').get_attribute('class');p.locator('#mediaKind').select_option('image');eq(p.locator('.media-card').count(),2);p.locator('#mediaFilter').select_option('duplicate');eq(p.locator('.media-card').count(),2);click(p,'mediaSelectAll');eq(p.evaluate('mediaSelected.size'),2);p.locator('#batchField').select_option('credit');p.locator('#batchText').fill('Synthetic');click(p,'batchApply');eq(p.evaluate('state.media.map(m=>m.credit)'),['Synthetic','Synthetic','']);p.locator('#batchField').select_option('aiShare');assert not p.locator('#batchChoice option[value=allowed]').count();p.locator('#batchChoice').select_option('denied');click(p,'batchApply');p.locator('#batchChoice').select_option('unknown');click(p,'batchApply');eq(p.evaluate('state.media[0].aiShare'),'denied');p.locator('#batchField').select_option('rights');assert not p.locator('#batchChoice option[value=own]').count();click(p,'mediaClear');eq(p.evaluate('mediaSelected.size'),0);p.locator('#mediaKind').select_option('');p.locator('#mediaFilter').select_option('');click(p,'mediaGrid');return 'Filter, Listenmodus, sichere Massenbearbeitung, Sperren bleiben erhalten'
  check('Galerie, Liste, Filter und Mehrfachbearbeitung',controls)
  def reconnect():
   panel(p,'auftrag');p.locator('#f-title').fill('Media-Test');data=save(p,'saveDraft');panel(p,'projects');open_json(p,'draftFile',data);expect(p.locator('#status')).to_contain_text('Entwurf geöffnet');panel(p,'medien');eq(p.evaluate('mediaLinks.size'),0);before=p.evaluate('snapshot()');bad=bytearray(png);bad[-1]^=1;upload(p,[fixture('01-study.png',bytes(bad),'image/png')],'reconnectFiles');wait_media(p);eq(p.evaluate('snapshot()'),before);eq(p.evaluate('mediaLinks.size'),0);assert 'SHA-256 abweichend' in p.locator('#mediaFeedback').inner_text();upload(p,[f1,f2,font],'reconnectFiles');wait_media(p);eq(p.evaluate('mediaLinks.size'),3);eq(p.evaluate('state.media.map(m=>m.id)'),['M01','M02','M03']);assert all(p.evaluate('[...mediaLinks.values()].map(x=>x.verified)'));return 'Falsche Bytes gleicher Größe abgelehnt; Wiederverbindung nach JSON ohne ID-Verlust'
  check('Hash-gebundene Wiederverbindung nach Import',reconnect)
  def session():
   active=p.evaluate('library.active');panel(p,'projects');click(p,'newProject');panel(p,'medien');eq(p.evaluate('mediaLinks.size'),0);upload(p,[fixture('other.png',raster(2),'image/png')]);panel(p,'projects');p.evaluate('id=>openProject(projectById(id))',active);panel(p,'medien');eq(p.evaluate('mediaLinks.size'),3);eq(p.evaluate('mediaLinks.get("M01").file.name'),'01-study.png');edit(p,'M01');p.locator('#m-M01-filename').fill('renamed.png');eq(p.evaluate('!!state.media[0].sha256'),False);eq(p.evaluate('mediaLinks.has("M01")'),False);return 'Projektisolation, sitzungsgebundene Dateihandles, Invalidation bei Umbenennung'
  check('Projektwechsel und Dateinamensänderung',session)
  def focus_sort_review():
   edit(p,'M02');p.get_by_role('button',name='Fokuspunkt im Bild setzen').click();box=p.locator('.focal-preview img').bounding_box();p.mouse.click(box['x']+box['width']*.3,box['y']+box['height']*.6);assert p.locator('#m-M02-focal').input_value().startswith('30% / 60%');p.get_by_role('button',name='M02 nach oben').click();eq(p.evaluate('state.media.map(m=>m.id)'),['M02','M01','M03']);panel(p,'review');p.locator('#reviewGroups .issue-link').filter(has_text='M01: Alttext fehlt').click();eq(p.evaluate('document.activeElement.id'),'m-M01-alt');return 'Visueller Fokuspunkt, stabile IDs, direkte Navigation zu zuvor nicht gerendertem Feld'
  check('Einzelinspector, Fokuspunkt, Sortierung und Review-Link',focus_sort_review)
  def legacy():
   q=fresh();click(q,'addMedia');q.locator('#m-M01-filename').fill('legacy.png');q.locator('#m-M01-aiShare').select_option('allowed');q.locator('#m-M01-rights').select_option('own');upload(q,[fixture('legacy.png',png,'image/png')],'reconnectFiles');wait_media(q);eq(q.evaluate('[state.media[0].aiShare,state.media[0].rights]'),['unknown','unknown']);data=q.evaluate('snapshot()');data['media'][0]['sha256']='bad';before=q.evaluate('snapshot()');open_json(q,'draftFile',data);expect(q.locator('#status')).to_contain_text('nicht geöffnet');eq(q.evaluate('snapshot()'),before);q.close();return 'Keine automatische Freigabe bei Alt-Referenzen; ungültiger Hash transaktional abgewiesen'
  check('Legacy-Reconnect und Hash-Importvalidierung',legacy)
  def migration():
   q=c.new_page();q.on('dialog',lambda d:d.accept());q.set_content((R/'reference/SHAYE-Content-Desk-V1.3.html').read_text());panel(q,'auftrag');q.locator('#f-title').fill('Original 1.3');panel(q,'medien');click(q,'addMedia');q.locator('#m-M01-filename').fill('old.jpg');panel(q,'projects');data=save(q,'backupWorkspace');q.close();q=fresh();panel(q,'projects');open_json(q,'workspaceFile',data);expect(q.locator('#status')).to_contain_text('Backup geöffnet');eq(q.evaluate('state.fields.title'),'Original 1.3');eq(q.evaluate('state.media[0].filename'),'old.jpg');q.close();return 'Tatsächlicher V1.3-Gesamtbackup-Export'
  check('V1.3-Gesamtbackup importiert',migration)
  def drop_large():
   q=fresh();q.evaluate("""()=>{const d=new DataTransfer();d.items.add(new File(['drop'],'dropped.txt',{type:'text/plain'}));$('mediaDrop').dispatchEvent(new DragEvent('drop',{bubbles:true,dataTransfer:d}));}""");eq(q.evaluate('state.media[0].filename'),'dropped.txt');start=time.perf_counter();q.evaluate("()=>{for(let i=0;i<999;i++)makeMedia('file-'+i+'.jpg');renderMedia();refresh()}");elapsed=time.perf_counter()-start;eq(q.evaluate('state.media.length'),1000);eq(q.locator('.media-card').count(),60);eq(q.locator('#mediaEditor .field').count(),15);click(q,'mediaNext');eq(q.locator('.media-card').count(),60);q.locator('#mediaSearch').fill('file-998.jpg');eq(q.locator('.media-card').count(),1);q.close();return f'1000 Referenzen, max. 60 sichtbare Kacheln, 15 Editorfelder; synthetischer Aufbau {elapsed:.2f} s'
  check('Datei-Drop und großer Medienbestand',drop_large)
  def video_drag():
   q=fresh()
   with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'synthetic.webm';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i','color=c=gray:s=160x96:r=10:d=0.5','-c:v','libvpx','-y',str(path)],check=True);data=path.read_bytes()
    upload(q,[fixture('synthetic.webm',data,'video/webm'),fixture('image.png',png,'image/png')]);click(q,'mediaHash');wait_media(q);eq(q.evaluate('state.media[0].sha256'),hashlib.sha256(data).hexdigest());assert '160 × 96 px' in q.evaluate('state.media[0].fileInfo'),q.evaluate('state.media[0].fileInfo')
   q.locator('[data-media-id=M02]').drag_to(q.locator('[data-media-id=M01]'));eq(q.evaluate('state.media.map(x=>x.id)'),['M02','M01']);q.close();return 'Synthetisches WebM: Auflösung und Dauer; tatsächliche Drag-Sortierung'
  check('Videometadaten und visuelle Umordnung',video_drag)
  def large_files():
   q=fresh();files=[fixture(f'photo-{i:02}.png',raster(i),'image/png') for i in range(70)];upload(q,files);eq(q.evaluate('mediaLinks.size'),70);click(q,'mediaHash');wait_media(q);eq(q.evaluate('state.media.filter(x=>x.sha256).length'),70);eq(q.locator('.media-card').count(),60);click(q,'mediaNext');eq(q.locator('.media-card').count(),10);assert q.locator('[data-media-id=M70]').count();q.close();return '70 lokal verbundene synthetische PNG-Dateien, Hashes, 2 Seiten'
  check('Fotoserie mit 70 tatsächlichen Arbeitskopien',large_files)
  def visual():
   q=fresh();panel(q,'auftrag');q.locator('#f-title').fill('RIFT / Media Studies');panel(q,'medien');upload(q,[fixture(f'study-{i:02}.png',raster(i),'image/png') for i in range(1,10)]);click(q,'mediaHash');wait_media(q);q.evaluate('window.scrollTo(0,0)');q.screenshot(path=str(E/'media-dark.png'));click(q,'theme');q.screenshot(path=str(E/'media-light.png'));click(q,'theme');edit(q,'M01');q.screenshot(path=str(E/'media-inspector.png'))
   for w in [320,390,768,1024,1440]:
    q.set_viewport_size({'width':w,'height':900});panel(q,'medien');assert q.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,'grid');click(q,'mediaTable');assert q.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,'list');click(q,'mediaGrid');
    if w==390:q.evaluate('window.scrollTo(0,0)');q.screenshot(path=str(E/'media-mobile.png'))
   q.close();return '5 Viewports × 2 Ansichten, tatsächliche Browserbilder'
  check('Responsive Media Library und Dark/Light',visual)
  check('Keine Laufzeitfehler und keine externen HTTP(S)-Anfragen',lambda:(eq(errors,[]),eq(foreign,[])))
  browser=b.version;b.close()
 report={'browser':browser,'sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'results':results,'runtime_errors':errors,'http_requests':foreign};(E/'media-results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(f"{sum(x['status']=='PASS' for x in results)}/{len(results)} PASS");return 0 if all(x['status']=='PASS' for x in results) else 1
if __name__=='__main__':raise SystemExit(main())
