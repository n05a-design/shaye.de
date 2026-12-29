import os,csv,json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(os.environ['R'])
routes=json.load(open(os.environ['SHAYE_STUDIES']+'/generation.json'))['routes']
with sync_playwright() as pw, (root/'HEADER_MATRIX_final.csv').open('w',encoding='utf-8-sig') as f:
 b=pw.chromium.launch()
 writer=csv.writer(f,delimiter=';')
 writer.writerow(['Route','Seitentyp','Einstieg','Titel','Titelrolle','Bild','Position','Overlay','Höhe px','Beschreibung','Farbe','Fläche','Fallback','Theme','Breite'])
 for width,scheme in [(1440,'dark'),(390,'light'),(1440,'light'),(390,'dark')]:
  p=b.new_page(viewport=dict(width=width,height=900),color_scheme=scheme)
  for route in routes:
   p.goto('http://127.0.0.1:4330'+route)
   p.evaluate('document.fonts.ready')
   data=p.evaluate('''()=>{
    let h=document.querySelector('main h1'),box=h.closest('.cover-page,.lead,.profile-intro,.intro,.foundry-hero'),img=box.querySelector('img'),s=getComputedStyle(h),a=getComputedStyle(box)
    let image=img?getComputedStyle(img):null
    return [document.body.dataset.page,box.className,h.innerText,s.fontSize+' / '+s.fontVariationSettings,
     img?img.src.split('/').pop():'–',img?image.objectFit+' '+image.objectPosition:'–',
     box.querySelector('.hero')?'Verlauf':image?.filter||'–',Math.round(box.getBoundingClientRect().height),
     box.querySelector('p')?.innerText||'–',s.color,a.backgroundColor==='rgba(0, 0, 0, 0)'?getComputedStyle(document.body).backgroundColor:a.backgroundColor,
     img?'H1 + Alt-Text':'H1']
   }''')
   writer.writerow([route,*data,scheme,width])
  p.close()
 b.close()
