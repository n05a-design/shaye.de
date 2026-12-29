"""Synthetic DOM exercising actual exported client.ts and CSS (not a full Astro build)."""
import sys, tempfile, subprocess, json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
rows=[]
def record(name,expected,actual):
    rows.append(dict(name=name,expected=expected,actual=actual,verdict='PASS' if expected==actual else 'GAP'))
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(['tsc','--ignoreConfig',str(root/'src/client.ts'),'--target','es2022','--lib','dom,dom.iterable,es2022','--module','es2022','--outDir',tmp,'--skipLibCheck'],check=True)
    code=Path(tmp,'client.js').read_text(); css='\n'.join((root/'src/styles'/n).read_text() for n in ('system.css','identity.css'))
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':768,'height':900},color_scheme='dark')
        # Same order of header elements and representative navigation links as Header.astro.
        markup='<header><a class="brand" href="/">SHAYE</a><button id="menu" hidden aria-controls="primary" aria-expanded="false">Menü</button><nav id="primary">'+''.join(f'<a href="/{i}/">{label}</a>' for i,label in [('work','Selected Work'),('blog','Journal'),('type','N05A Type Foundry'),('fotografie','Fotografie'),('projects','Projekte'),('lab','Lab'),('about','Profil'),('kontakt','Kontakt'),('suche','Suche')])+'</nav><button hidden id="theme">◐</button></header>'
        markup+='<main><div class="gallery-widget"><div class="modes" hidden><button data-mode="0">Editorial</button><button data-mode="4">Single</button></div><div class="single" hidden><button data-move="-1">Prev</button><span data-single-status></span><button data-move="1">Next</button></div><div class="gallery">'+''.join(f'<figure id="tafel-{i}" data-asset="m-{i}"><a href="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"><img alt="Bild {i}"></a></figure>' for i in [1,2,3])+'</div><dialog><button data-close>Close</button><img alt=""><span></span><button data-step="-1">Prev</button><button data-step="1">Next</button></dialog></div><div data-filter-group><div class="filters" hidden><button data-filter="all">All</button><button data-filter="b">B</button></div><output data-filter-status></output><a data-series="a">A</a><a data-series="b">B</a></div></main>'
        page.set_content('<style>'+css+'</style>'+markup);page.add_script_tag(content=code)
        record('D26 initial dark','false',page.locator('#theme').get_attribute('aria-pressed'))
        page.emulate_media(color_scheme='light');page.wait_for_timeout(100)
        record('D26 OS theme sync','true',page.locator('#theme').get_attribute('aria-pressed'))
        page.locator('[data-mode="4"]').click();page.locator('figure[data-asset="m-1"] a').click();page.locator('dialog [data-step="1"]').click();page.locator('dialog [data-close]').click();page.wait_for_timeout(100)
        record('R03 synced asset','m-2',page.locator('figure:visible').get_attribute('data-asset'))
        record('R03 focus on visible image','m-2',page.evaluate('document.activeElement.closest("figure")?.dataset.asset'))
        page.evaluate('let g=document.querySelector("[data-filter-group]");g.append(g.querySelector("[data-series=a]"))');page.locator('[data-filter=b]').click()
        record('D28 stable filter','b',page.locator('[data-series]:visible').get_attribute('data-series'))
        # Compare actual visual position with header focus order (not simply link order within nav).
        for width in [768,1024,1440]:
            page.set_viewport_size({'width':width,'height':900})
            points=page.evaluate('''() => [...document.querySelectorAll('header a,header button')].filter(e=>e.getClientRects().length).map(e=>({label:e.id||e.textContent.trim(),x:e.getBoundingClientRect().x,y:e.getBoundingClientRect().y}))''')
            # At compact breakpoint nav occupies a full second row; theme physically precedes nav.
            theme=next(i for i in points if i['label']=='theme');first=next(i for i in points if i['label']=='Selected Work')
            record(f'R04 theme not visually before first nav item at {width}',True,not (theme['y']+10<first['y']))
        page.set_viewport_size({'width':320,'height':640});page.locator('#menu').click();page.keyboard.press('Escape')
        record('R04 menu Escape','false',page.locator('#menu').get_attribute('aria-expanded'))
        print(json.dumps({'chromium':browser.version,'rows':rows},indent=2));browser.close()
if any(x['verdict']=='GAP' for x in rows):sys.exit(1)
