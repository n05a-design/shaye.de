"""Additional targeted interaction and reading checks for the private build."""
import json
from browser import BASE, OUT, run_axe, require
from playwright.sync_api import sync_playwright

results = []
with sync_playwright() as pw:
    for name in ('chromium', 'firefox', 'webkit'):
        browser = getattr(pw, name).launch()
        page = browser.new_page(viewport=dict(width=390,height=844),reduced_motion="reduce")
        page.goto(BASE + '/digitale-skulptur/')
        for index, video in enumerate(page.locator('video').all()):
            actual = video.evaluate("""async v => {
              v.preload = 'auto';
              const until = event => new Promise((ok,fail)=>{
                v.addEventListener(event,ok,{once:true});
                setTimeout(()=>fail(new Error(event)),8000);
              });
              if(v.readyState < 1) await until('loadedmetadata');
              const target = Math.min(1.5, v.duration/2);
              const done = until('seeked');
              v.currentTime = target;
              await done;
              return [target,v.currentTime];
            }""")
            require(abs(actual[0]-actual[1]) < .5, str(actual))
            results.append([name,'video',index,actual])
        for js in (False,True):
            page = browser.new_page(java_script_enabled=js,viewport=dict(width=390,height=844))
            page.goto(BASE + '/')
            for key in ['b','c','a']:
                page.locator('.edition a[href="#home-'+key+'"]').click()
                require(page.locator('#home-'+key).is_visible(),key)
                results.append([name,'native',js,key])
        if name == 'chromium':
            for width in (320,1440):
                page.set_viewport_size(dict(width=width,height=900))
                for scheme in ['dark','light']:
                    page.emulate_media(color_scheme=scheme)
                    for key in ['a','b','c']:
                        page.goto(BASE+'/#home-'+key)
                        page.evaluate('document.fonts.ready')
                        issues = run_axe(page)
                        results.append(['axe',width,scheme,key,issues])
                        page.add_style_tag(content='html{font-size:200%!important}')
                        overflow = page.evaluate('document.documentElement.scrollWidth-innerWidth')
                        results.append(['root-size',width,scheme,key,overflow])
                        page.reload()
        browser.close()
(OUT.parent/'studies.json').write_text(json.dumps(results))
issues = [r for r in results if r[0] in ('axe','root-size') and r[-1]]
print(len(results), issues)
require(not issues, 'study checks')
