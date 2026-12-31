import os,json
from pathlib import Path
from qa_suite import DEFAULT_REF
from qa_checks_runtime import StaticServer
from playwright.sync_api import sync_playwright
from qa_product import identity
from synthetic10 import digest
r=Path(os.environ['R'])
site=Path((r/'full/private-2.log').read_text().splitlines()[-1])
data=dict(current=identity(site),freezeManifest=digest((DEFAULT_REF.parent/'private-manifest.json').read_bytes()),runs=[])
with StaticServer(site) as current, StaticServer(DEFAULT_REF) as freeze, sync_playwright() as pw:
 browser=pw.chromium.launch()
 data.update(browser=browser.version,profile='desktop 1440x900 DPR1 cold Chromium 10 Mibit/s 40ms, first sample load+120ms, second networkidle+550ms')
 for i in range(5):
  for key,url in ([('freeze',freeze),('current',current)] if i%2==0 else [('current',current),('freeze',freeze)]):
   page=browser.new_page(viewport=dict(width=1440,height=900))
   c=page.context.new_cdp_session(page)
   c.send('Network.enable')
   c.send('Network.emulateNetworkConditions', dict(offline=False,latency=40,downloadThroughput=1310720,uploadThroughput=655360))
   page.add_init_script('''window.lcps=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>lcps.push([e.startTime,e.renderTime,e.url,e.element?.tagName,e.size]))).observe({type:'largest-contentful-paint',buffered:true})''')
   page.goto(url+'/suche/')
   def sample():
    return page.evaluate('''() => ({t:performance.now(),lcps,resources:[...performance.getEntriesByType("navigation"), ...performance.getEntriesByType("resource")].map(r=>({name:r.name,transfer:r.transferSize,encoded:r.encodedBodySize,end:r.responseEnd,start:r.startTime})),images:[...document.images].slice(0,2).map(i=>[i.currentSrc,i.width,i.loading,i.fetchPriority,i.complete])})''')
   page.wait_for_timeout(120)
   early=sample()
   page.wait_for_load_state('networkidle')
   page.wait_for_timeout(550)
   late=sample()
   data['runs'].append(dict(version=key,early=early,settled=late))
   (r/'search.json').write_text(json.dumps(data,indent=2))
   page.close()
 browser.close()
