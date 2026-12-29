from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.webkit.launch()
 for w in (1024,1440,1920):
  for theme in ('light','dark'):
   p=b.new_page(viewport=dict(width=w,height=870),color_scheme=theme)
   p.goto('http://127.0.0.1:4330/')
   p.evaluate('document.fonts.ready')
   for k in range(2):
    if k:p.evaluate("Promise.all(Array.from(document.querySelectorAll('.frames img'),img=>{img.loading='eager';return img.decode()}))")
    print(w,theme,k,p.locator('.frames img').evaluate_all("a=>a.map(e=>{let b=e.getBoundingClientRect();return [b.y,b.width,b.height,e.naturalWidth]})"))
   p.close()
 b.close()
