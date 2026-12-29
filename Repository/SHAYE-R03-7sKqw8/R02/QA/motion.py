from playwright.sync_api import sync_playwright
base='http://127.0.0.1:4330'
with sync_playwright() as pw:
 for engine in ('chromium','firefox','webkit'):
  b=getattr(pw,engine).launch()
  for width in (390,1440):
   for theme in ('light','dark'):
    p=b.new_page(viewport=dict(width=width,height=900),color_scheme=theme,reduced_motion='reduce')
    p.goto(base+'/digitale-skulptur/')
    videos=p.locator('video')
    assert videos.count()==7
    assert videos.evaluate_all('a=>a.every(v=>v.paused&&!v.autoplay&&v.controls&&v.muted&&v.poster&&v.currentTime===0)')
    for v in videos.all():
     v.scroll_into_view_if_needed()
     v.evaluate('v=>v.addEventListener("click",()=>v.play(),{once:true})')
     v.click(position={'x':90,'y':40})
     p.wait_for_function('v=>v.currentTime>0',arg=v.element_handle(),timeout=5000)
     v.evaluate('v=>v.pause()')
    p.goto(base+'/type/')
    p.locator('#menu').press('Enter')
    assert p.locator('#primary a').count()==9
    foundry=p.get_by_role('link',name='N05A Type Foundry',exact=True)
    assert foundry.count()==1
    foundry.click()
    assert 'N05A' in p.locator('main h1').inner_text()
    p.goto(base+'/frontend-magazin/')
    p.evaluate('document.fonts.ready')
    h=p.locator('.lead h1')
    h.scroll_into_view_if_needed()
    h.hover()
    assert not h.evaluate('e=>e.getAnimations().length')
    p.emulate_media(reduced_motion='no-preference')
    p.mouse.move(1,1)
    p.wait_for_timeout(500)
    def measure():
     return h.evaluate('e=>[getComputedStyle(e).fontVariationSettings,e.offsetWidth,e.scrollWidth,e.offsetHeight]')
    start=measure()
    for i in range(5):
     h.hover()
     p.wait_for_timeout(25)
     p.mouse.move(1,1)
     assert h.evaluate('e=>e.scrollWidth<=e.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth')
    p.wait_for_timeout(500)
    assert measure()==start,(start,measure())
    h.hover()
    p.wait_for_timeout(500)
    end=measure()
    assert start[0]!=end[0],(start,end)
    print(engine,width,theme,'7 videos reduced + index + rapid hover',start,end,flush=True)
    p.close()
  b.close()
