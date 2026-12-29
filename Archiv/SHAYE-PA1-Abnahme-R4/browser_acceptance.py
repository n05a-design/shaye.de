#!/usr/bin/env python3
"""Mac-local smoke test. Requires already installed Python Playwright/browser; no installation."""
import argparse, json, threading, functools
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HELPER='SHAYE-Entscheidung-R4.html'
INCOMPLETE='.shaye-installation-unvollstaendig'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def require(ok,message):
    if not ok: raise AssertionError(message)

def check(pw, engine, url):
    browser=getattr(pw,engine).launch()
    try:
        ctx=browser.new_context(viewport={'width':1440,'height':900},accept_downloads=True)
        page=ctx.new_page(); page.set_default_timeout(12000)
        errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
        response=page.goto(url); require(response is not None and response.ok,'HTTP-Navigation'); require(page.locator('#shots article').count()==5,'Start A–E')
        routes=page.locator('#route option').evaluate_all('els=>els.map(e=>e.value)')
        require(len(routes)==52,'Routenabdeckung')
        for p in 'ABCDE':
            page.select_option('#pick',p);page.fill('#note','Synthetische Prüfung '+p);page.click('#save');page.reload()
            require(page.input_value('#pick')==p,'Startpräferenz '+p)
        page.fill('#note','Entwurfswechsel');page.select_option('#route','/oase/');page.select_option('#route','/')
        require(page.input_value('#note')=='Entwurfswechsel','Notiz beim Wechsel')
        with page.expect_download() as downloaded: page.click('#export')
        data=json.loads(downloaded.value.path().read_bytes())
        require(data['schema']==2 and data['review']=='PA1' and data['commit'].startswith('80189349235d') and data['votes'][0]['note']=='Entwurfswechsel','Versionsgebundener Export')
        page.click('#clear');require(page.input_value('#pick')=='open','Löschen')
        page.locator('#import').set_input_files({'name':'QA.json','mimeType':'application/json','buffer':json.dumps(data).encode()})
        page.wait_for_function("document.getElementById('status').textContent.includes('Import abgeschlossen')")
        require(page.input_value('#note')=='Entwurfswechsel','Rückimport')
        empty={**data,'votes':[]}
        page.select_option('#import-mode','restore')
        page.once('dialog',lambda dialog: dialog.dismiss())
        page.locator('#import').set_input_files({'name':'QA-empty.json','mimeType':'application/json','buffer':json.dumps(empty).encode()})
        page.wait_for_function("document.getElementById('status').textContent.includes('abgebrochen')")
        require(page.input_value('#note')=='Entwurfswechsel','Abbruch schützt Bewertung')
        page.once('dialog',lambda dialog: dialog.accept())
        page.locator('#import').set_input_files({'name':'QA-empty.json','mimeType':'application/json','buffer':json.dumps(empty).encode()})
        page.wait_for_function("document.getElementById('status').textContent.includes('Import abgeschlossen')")
        require(page.input_value('#pick')=='open' and page.input_value('#note')=='','Wiederherstellung einer Löschung')
        page.select_option('#import-mode','merge')
        page.locator('#variant-A').focus();page.keyboard.press('Space')
        require(page.evaluate("document.activeElement.id")=='variant-A','Fokus nach Variantenfilter')
        require(page.locator('#shots article').count()==4,'Variante ausgeblendet')
        page.keyboard.press('Space');require(page.locator('#shots article').count()==5,'Variante wieder eingeblendet')
        seen=set();contexts=0
        for width,height in [(1440,900),(390,844)]:
            page.set_viewport_size({'width':width,'height':height});page.select_option('#size',str(width))
            for theme in ['light','dark']:
                page.select_option('#theme',theme)
                for route in routes:
                    page.select_option('#route',route)
                    names=page.evaluate('async()=>Promise.all([...document.images].map(async i=>{i.loading="eager";await i.decode();if(!i.naturalWidth)throw Error(i.src);return i.getAttribute("src")}))')
                    require(len(names)==(5 if route=='/' else 3),f'Bildanzahl {route} {width} {theme}')
                    require(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),f'Überlauf {route} {width} {theme}')
                    seen.update(names);contexts+=1
        require(len(seen)==632 and contexts==208 and not errors, f'Abdeckung/Browserfehler: {len(seen)} {contexts} {errors}')
        return {'engine':engine,'status':'PASS','contexts':contexts,'unique_images':len(seen),'export_import':'PASS','errors':errors}
    finally: browser.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--review',type=Path,required=True);p.add_argument('--engine',choices=['chromium','webkit','firefox'],nargs='+',default=['chromium','webkit']);a=p.parse_args()
    review=a.review.resolve();require(not (review/INCOMPLETE).exists(),'Unvollständige Installation – keine Browserabnahme');require((review/HELPER).is_file(),'Vorbereiteter Review-Ordner fehlt')
    try: from playwright.sync_api import sync_playwright
    except ImportError: p.exit(2,'BLOCKED: Python Playwright nicht vorhanden; vorhandene SHAYE-Testumgebung verwenden.\n')
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(review)))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();results=[]
    try:
        with sync_playwright() as pw:
            for e in a.engine:
                try: results.append(check(pw,e,f'http://127.0.0.1:{server.server_port}/{HELPER}'))
                except Exception as exc:
                    message=str(exc)
                    blocked="Executable doesn't exist" in message or 'Host system is missing dependencies' in message or 'ERR_BLOCKED_BY_ADMINISTRATOR' in message
                    results.append({'engine':e,'status':'BLOCKED' if blocked else 'FAIL','error':message})
    finally: server.shutdown();server.server_close();thread.join()
    print(json.dumps(results,ensure_ascii=False,indent=2));raise SystemExit(0 if results and all(r['status']=='PASS' for r in results) else 2)
