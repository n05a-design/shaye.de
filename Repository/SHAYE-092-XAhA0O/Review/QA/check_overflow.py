from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 for engine in ('firefox','chromium','webkit'):
  b=getattr(pw,engine).launch()
  for mode in ('normal','missing'):
   p=b.new_page(viewport=dict(width=390,height=890),java_script_enabled=False,color_scheme='light')
   if mode=='missing':p.route('**/*.woff2',lambda req:req.abort())
   p.goto('http://127.0.0.1:4350/frontend/',wait_until='domcontentloaded')
   for t in (0,150,500):
    p.wait_for_timeout(t)
    print(engine,mode,t,p.evaluate('''()=>[document.fonts.status,document.documentElement.scrollWidth,
      [...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>391).slice(0,5).map(e=>[e.tagName,e.className,e.getBoundingClientRect().right])]'''),flush=True)
   p.close()
  b.close()
