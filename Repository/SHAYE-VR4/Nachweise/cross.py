import os,json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
v=Path(os.environ['V'])
routes=json.loads((v/'private-manifest.json').read_bytes())['snapshot']['routes']
base=sys.argv[1]
with sync_playwright() as pw:
 for engine in ['chromium','firefox','webkit']:
  b=getattr(pw,engine).launch()
  p=b.new_page(reduced_motion='reduce')
  p.set_default_timeout(10000)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  for r in routes:
   assert p.goto(base+r).ok
   p.evaluate('document.fonts.ready')
   for width,theme in [(320,'light'),(1366,'dark')]:
    p.set_viewport_size(dict(width=width,height=820))
    p.emulate_media(color_scheme=theme)
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(r,width)
    assert p.evaluate("""()=>[...document.querySelectorAll('p,li,blockquote')].filter(e=>e.offsetWidth).every(e=>['start','left'].includes(getComputedStyle(e).textAlign))"""),r
   for e in p.locator('main .category-link').all():
    e.hover()
    assert e.evaluate("""e=>{let t=e.querySelector('h2')||e;return getComputedStyle(t).textDecorationLine==='underline' && (e===t||getComputedStyle(e).textDecorationLine==='none')&&getComputedStyle(e.querySelector('.flw-wrap')).textDecorationLine==='none'&&getComputedStyle(e.querySelector('.flw-cap')).fontVariationSettings.includes('"wdth" 90')}"""),(engine,r)
   p.mouse.move(1,1)
  assert len(routes)==44 and not errors,errors
  print(engine,b.version,len(routes),'routes, 320 light and 1366 dark, all category links, no JS exceptions',flush=True)
  b.close()
