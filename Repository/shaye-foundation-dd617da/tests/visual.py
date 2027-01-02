"""Private cross-engine composition checks. Run after starting the preview."""
import sys
import json
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from playwright.sync_api import sync_playwright
from browser import BASE, OUT, require
from capture import prepare

WIDTHS = {320:640,390:844,768:1024,1024:768,1440:960,1920:1080}
ROUTES = ['#home-a','#home-b','#home-c','work','oase','state-of-the-x',
          'shaye-design','frontend-magazin','architektur','rift','blog/farbenlehre',
          'projects/glide-to-do','suche','lab/variable-font']


def focus_order(page, key):
    menu = page.locator('#menu')
    page.locator('.brand').focus()
    if menu.is_visible():
        page.keyboard.press(key)
        require(menu.evaluate('el=>el===document.activeElement'), 'menu focus')
        page.keyboard.press('Enter')
    links = page.locator('#primary a, #theme')
    points = links.evaluate_all('els=>els.map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.y+r.height/2),r.x]})')
    require(points == sorted(points), f'visual order {points}')
    for link in links.all():
        page.keyboard.press(key)
        require(link.evaluate('el=>el===document.activeElement'), 'tab sequence')


def run(engine):
    rows = []
    with sync_playwright() as pw:
        browser = getattr(pw, engine).launch()
        page = browser.new_page()
        page.set_default_timeout(4500)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('response', lambda r: errors.append(str(r.status)) if r.status >= 400 else None)
        for width, theme, motion in product(WIDTHS, ['light','dark'], ['reduce','no-preference']):
            page.set_viewport_size(dict(width=width,height=WIDTHS[width]))
            page.emulate_media(color_scheme=theme,reduced_motion=motion)
            shots = engine == 'chromium' and motion == 'reduce' and width in (390,768,1440)
            def capture(name, *, theme=theme, width=width):
                prepare(page)
                page.screenshot(path=OUT/f'v5-{width}-{theme}-{name}.png',animations='disabled')
            for slug in ROUTES:
                row = dict(engine=engine,width=width,theme=theme,motion=motion,slug=slug)
                rows.append(row)
                try:
                    url = BASE + '/' + slug + ('' if slug.startswith('#') else '/')
                    require(page.goto(url) is not None or page.url == url,'navigation')
                    page.wait_for_selector('#theme:not([hidden])')
                    page.evaluate('document.fonts.ready')
                    require(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'overflow')
                    require(page.evaluate("matchMedia('(prefers-color-scheme: dark)').matches") == (theme=='dark'),'theme')
                    require(page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches") == (motion=='reduce'),'motion')
                    if slug.startswith('#'):
                        cta = page.locator(slug+' .action')
                        require(cta.is_visible() and cta.get_attribute('href')=='/work/','work link')
                        bottom = cta.evaluate('e=>e.getBoundingClientRect().bottom')
                        row['ctaBottom'] = round(bottom)
                        require(width>390 or bottom <= WIDTHS[width], 'mobile CTA')
                    if slug in ['oase','frontend-magazin','shaye-design','state-of-the-x']:
                        fit = page.locator('.lead img').evaluate('e=>getComputedStyle(e).objectFit')
                        require(fit == ('cover' if slug=='state-of-the-x' else 'contain'), 'fit')
                    if shots:
                        capture(slug.replace('/','-').strip('#'))
                        if slug=='architektur':
                            page.locator('.gallery figure a').first.click()
                            page.wait_for_selector('dialog[open]')
                            capture('dialog')
                    if slug=='#home-c':
                        page.locator('[data-slide="1"]').click()
                        require(page.locator('.slide').nth(1).is_visible(),'next slide')
                        page.locator('[data-slide="-1"]').click()
                        require(page.locator('.slide').first.is_visible(),'previous slide')
                    if slug=='#home-a':
                        focus_order(page, 'Alt+Tab' if engine=='webkit' and sys.platform=='darwin' else 'Tab')
                        if shots and width==390:
                            capture('menu')
                        page.keyboard.press('Escape')
                    require(not errors,str(errors))
                    row['pass']=True
                except Exception as e:
                    row.update({'pass':False,'error':str(e)[:190]})
                    print(row,flush=True)
                errors.clear()
            print(engine,width,theme,motion,flush=True)
        browser.close()
    return rows


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        rows = [row for batch in pool.map(run, ['chromium', 'firefox', 'webkit']) for row in batch]
    (OUT.parent/'visual.json').write_text(json.dumps(rows,indent=2))
    print(sum(r['pass'] for r in rows), '/', len(rows))
    require(all(r['pass'] for r in rows),'visual regression')
