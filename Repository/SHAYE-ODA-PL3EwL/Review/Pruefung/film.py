from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageOps
from io import BytesIO
import json,os,sys,time
root=Path(os.environ['ODA'])
out=root/sys.argv[1]
out.mkdir(exist_ok=True)
base='http://127.0.0.1:4330'
with sync_playwright() as pw:
 b=pw.chromium.launch()
 p=b.new_page(viewport=dict(width=1440,height=900),color_scheme='dark')
 c=p.context.new_cdp_session(p)
 c.send('Network.enable')
 c.send('Network.emulateNetworkConditions',dict(offline=False,latency=100,downloadThroughput=500000,uploadThroughput=500000))
 c.send('Page.enable')
 frames=[]
 c.on('Page.screencastFrame',lambda e:(frames.append((e['metadata']['timestamp'],e['data'])),c.send('Page.screencastFrameAck',{'sessionId':e['sessionId']})))
 c.send('Page.startScreencast',dict(format='jpeg',quality=78,maxWidth=720,maxHeight=450,everyNthFrame=1))
 events=[]
 def stamp(name):
  events.append([name,time.time(),len(frames)])
 stamp('cold')
 p.goto(base+'/',wait_until='commit')
 p.wait_for_timeout(1450)
 p.evaluate('document.fonts.ready')
 stamp('scroll')
 p.locator('.manifest').evaluate('e=>e.scrollIntoView()')
 p.wait_for_timeout(500)
 stamp('hover')
 p.locator('.manifest').hover()
 p.wait_for_timeout(600)
 stamp('theme')
 p.evaluate('document.querySelector("#theme").click()')
 p.wait_for_timeout(400)
 stamp('reload')
 p.reload(wait_until='commit')
 p.wait_for_timeout(1800)
 stamp('navigation')
 p.goto(base+'/work/',wait_until='commit')
 p.goto(base+'/',wait_until='commit')
 p.wait_for_timeout(1800)
 c.send('Page.stopScreencast')
 import base64
 for i,(ts,data) in enumerate(frames):
  (out/f'{i:03}.jpg').write_bytes(base64.b64decode(data))
 (out/'events.json').write_text(json.dumps(dict(events=events,frames=[t for t,_ in frames]),indent=2))
 print('Frames',len(frames),events)
 p.close()
 p=b.new_page(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True)
 p.goto(base+'/')
 p.locator('[data-slide="1"]').tap()
 print('Touch',p.locator('[data-slide-count]').inner_text())
 p.locator('#menu').tap()
 print('Touch',p.locator('#primary a:visible').count())
 p.locator('#primary a[href="/type/"]').tap()
 p.wait_for_url(base+'/type/')
 print('Touch',p.url)
 p.close()
 b.close()
