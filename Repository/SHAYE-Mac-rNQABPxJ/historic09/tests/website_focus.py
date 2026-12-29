from browser import BASE,OUT,require
from playwright.sync_api import sync_playwright
import json

rows=[]
with sync_playwright() as pw:
    for engine in ('chromium','firefox','webkit'):
        browser=getattr(pw,engine).launch()
        p=browser.new_page(color_scheme='dark',reduced_motion='reduce')
        for width in (320,768,1440):
            p.set_viewport_size(dict(width=width,height=900))
            p.goto(BASE+'/')
            for study in 'abc':
                p.locator('.edition a[href="#home-'+study+'"]').click()
                p.wait_for_selector('.edition a[aria-current="location"][href="#home-'+study+'"]')
                for _ in range(2):
                    p.locator('#theme').click()
                    state=p.evaluate("""() => {
                      let a=document.querySelector('.studies section:target .action');
                      a.focus(); a.scrollIntoView({block:'center'});
                      const r=a.getBoundingClientRect();
                      return [document.documentElement.dataset.theme,getComputedStyle(document.body).backgroundColor,
                        a.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)),document.activeElement===a];
                    }""")
                    expected='rgb(224, 224, 224)' if state[0]=='light' else 'rgb(18, 18, 18)'
                    require(state[1]==expected and state[2] and state[3],str(state))
                    rows.append([engine,width,study,*state])
        browser.close()
(OUT.parent/'focus6.json').write_text(json.dumps(rows))
print('PASS',len(rows),'theme, focus, study visibility')
