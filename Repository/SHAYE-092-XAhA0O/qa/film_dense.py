from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import json,os,time,hashlib,base64
out=Path(os.environ['R'])/'film92'
out.mkdir(exist_ok=True)
base='http://127.0.0.1:4330'
with sync_playwright() as pw:
 b=pw.chromium.launch()
 p=b.new_page(viewport=dict(width=1440,height=900),color_scheme='dark',record_video_dir=str(out),record_video_size=dict(width=720,height=450))
 c=p.context.new_cdp_session(p)
 c.send('Network.enable')
 c.send('Network.emulateNetworkConditions',dict(offline=False,latency=100,downloadThroughput=500000,uploadThroughput=500000))
 frames=[]
 def capture(name,count):
  for i in range(count):
   tick=time.monotonic()
   raw=base64.b64decode(c.send('Page.captureScreenshot',dict(format='jpeg',quality=65,fromSurface=True))['data'])
   im=Image.open(BytesIO(raw))
   im.thumbnail((720,450))
   im.save(out/f'{len(frames):03}.jpg',quality=85)
   frames.append(dict(stage=name,t=tick,sha=hashlib.sha256(raw).hexdigest(),top=im.getpixel((1,1))))
   p.wait_for_timeout(max(1,100-(time.monotonic()-tick)*1000))
 p.goto(base+'/',wait_until='commit')
 p.wait_for_selector('.word',state='attached')
 capture('cold',22)
 p.locator('.manifest').evaluate('e=>e.scrollIntoView()')
 capture('scroll',10)
 p.locator('.manifest').hover()
 capture('hover',10)
 p.evaluate('document.querySelector("#theme").click()')
 capture('light',10)
 p.reload(wait_until='commit')
 p.wait_for_selector('.word',state='attached')
 capture('reload',22)
 p.goto(base+'/work/',wait_until='commit')
 p.wait_for_selector('main',state='attached')
 capture('work',12)
 p.goto(base+'/',wait_until='commit')
 p.wait_for_selector('.word',state='attached')
 capture('home',22)
 gaps=[b['t']-a['t'] for a,b in zip(frames,frames[1:])]
 (out/'events.json').write_text(json.dumps(frames,indent=2))
 print('Frames',len(frames),'max gap',max(gaps),'distinct',len({x['sha'] for x in frames}))
 p.close()
 print(p.video.path())
 p=b.new_page(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True)
 p.goto(base+'/')
 p.locator('[data-slide="1"]').tap()
 assert p.locator('[data-slide-count]').inner_text()=='2 / 4'
 p.locator('#menu').tap()
 assert p.locator('#primary a:visible').count()==9
 p.locator('#primary a[href="/type/"]').tap()
 p.wait_for_url(base+'/type/')
 print('Touch',p.url)
 b.close()
