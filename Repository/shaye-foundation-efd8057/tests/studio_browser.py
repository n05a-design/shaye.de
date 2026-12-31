"""Private browser flows always use separate test revision directories."""
import json, os, subprocess, time, urllib.request, socket
from pathlib import Path
from contextlib import contextmanager
from playwright.sync_api import sync_playwright
from browser import require, OUT
from capture import prepare

results = []
@contextmanager
def server(*flags):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    url=f'http://127.0.0.1:{port}/'
    proc=subprocess.Popen(['node','studio/server.mjs','--test',*flags],env={**os.environ,'STUDIO_PORT':str(port)})
    try:
        for i in range(80):
            try:
                urllib.request.urlopen(url,timeout=.5).close()
                break
            except OSError:
                time.sleep(.1)
        yield url
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def run_editor(browser,url,fixture):
    p=browser.new_page(viewport=dict(width=1440,height=960),color_scheme='dark')
    p.set_default_timeout(10000)
    p.add_init_script(path='node_modules/axe-core/axe.min.js')
    def axe():
        issues=p.evaluate('async()=> (await axe.run()).violations.map(v=>[v.id,v.nodes[0].target,v.nodes[0].failureSummary])')
        require(not issues,str(issues))
    p.goto(url)
    p.locator('.feature').wait_for()
    def nav(text):
        p.get_by_role('navigation').get_by_text(text,exact=True).click()
    def shot(name):
        if not fixture:
            prepare(p)
            p.screenshot(path=OUT/f'studio-{name}.png')
    def save():
        p.locator('#save').click()
        p.get_by_text('Entwurf gespeichert',exact=True).wait_for()
    def preview(expected):
        p.locator('#preview').click()
        link=p.locator('#feedback a')
        link.wait_for(timeout=45000)
        q=browser.new_page()
        q.goto(link.get_attribute('href'))
        q.get_by_text(expected,exact=True).first.wait_for()
        q.close()
    axe()
    shot('overview')
    other=browser.new_page()
    other.goto(url)
    other.locator('.wide .line').first.click()
    other.locator('textarea').first.fill('Zweiter Entwurf')
    p.locator('.wide .line').first.click()
    text=p.locator('textarea').first
    initial=text.input_value()
    text.fill('Entwurfsprobe')
    p.locator('#undo').click()
    require(text.input_value()==initial,'Undo')
    p.locator('#redo').click()
    require(text.input_value()=='Entwurfsprobe','Redo')
    nav('Journal')
    axe()
    shot('dialog')
    p.keyboard.press('Escape')
    require(text.input_value()=='Entwurfsprobe','Dirty dialog')
    p.locator('select').first.select_option(index=1)
    p.locator('fieldset .panel').nth(1).get_by_text('Nach unten').click()
    p.evaluate('scrollTo(0,0)')
    axe()
    shot('case')
    preview('Entwurfsprobe')
    save()
    p.reload()
    p.locator('.wide .line').first.click()
    require(text.input_value()=='Entwurfsprobe','Reload')
    other.locator('#save').click()
    other.get_by_text('Versionskonflikt',exact=True).wait_for()
    require(other.locator('#save').is_disabled(),'Stale overwrite')
    other.close()
    nav('Fotografie')
    p.locator('input').fill('kein Ergebnis 987')
    p.get_by_text('Keine Treffer.').wait_for()
    p.locator('input').fill('Architektur')
    p.locator('.line').first.click()
    text.fill('')
    p.locator('#save').click()
    p.get_by_text('Prüfung fehlgeschlagen').wait_for()
    text.fill('Eine Bildunterschrift')
    axe()
    shot('series')
    preview('Eine Bildunterschrift')
    save()
    nav('Startseite')
    p.locator('select').first.select_option('b')
    if not fixture:p.get_by_text('Nach unten').first.click()
    axe()
    shot('home')
    preview('Schrift.')
    save()
    nav('Versionen')
    p.get_by_text('Wiederherstellen',exact=True).last.click()
    p.locator('#accept').click()
    p.get_by_text('Als neue Revision wiederhergestellt').wait_for()
    nav('Übersicht')
    p.locator('.wide .line').first.click()
    require(text.input_value()==initial,'Restore')
    p.close()
    results.append(dict(scope='fixture' if fixture else 'private-copy',editor='PASS',previews=3,conflict=True,restore=True))


def geometry(browser,url,name):
    p=browser.new_page(reduced_motion='reduce')
    p.set_default_timeout(5000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    for w in [320,390,768,1024,1440,1920]:
        p.set_viewport_size(dict(width=w,height=880))
        p.goto(url)
        p.locator('.feature').wait_for()
        for theme in ['light','dark']:
            p.emulate_media(color_scheme=theme)
            p.evaluate('document.fonts.ready')
            actual=p.evaluate("getComputedStyle(document.documentElement).backgroundColor")
            require(actual==('rgb(224, 224, 224)' if theme=='light' else 'rgb(18, 18, 18)'),actual)
            require(p.locator('.stats button').first.evaluate('e=>getComputedStyle(e).backgroundColor')==
                    ('rgb(249, 249, 249)' if theme=='light' else 'rgb(50, 50, 55)'),'surface')
            require(p.locator('#preview').evaluate("e=>getComputedStyle(e).transitionDuration==='0s'"),'motion')
            require(p.evaluate('document.documentElement.scrollWidth<=innerWidth'),'overflow')
            if name=='chromium' and w in [390,768,1440]:
                prepare(p)
                p.screenshot(path=OUT/f'studio-{w}-{theme}.png')
            results.append(dict(engine=name,width=w,theme=theme,surface=actual))
        if p.locator('#menu').is_visible():
            p.locator('#menu').focus()
            p.keyboard.press('Enter')
            p.locator('#nav').wait_for()
            p.keyboard.press('Escape')
            require(p.evaluate("document.activeElement.id==='menu'"),'focus')
        p.locator('.wide .line').first.click()
        p.locator('textarea').first.fill('Donaudampfschifffahrtsgesellschaft '*20)
        p.evaluate("document.documentElement.style.fontSize='200%'")
        p.evaluate('document.fonts.ready')
        require(p.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'200% {name} {w}')
        for control in ['#save','#preview','textarea']:
            c=p.locator(control).first
            c.focus()
            require(c.evaluate("""e=>{e.scrollIntoView({block:'center'});let r=e.getBoundingClientRect();
                return document.activeElement===e && e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}"""),control)
        p.locator('#discard').click()
        p.keyboard.press('Escape')
        p.locator('#undo').click()
    require(not errors,str(errors))
    p.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        with server('--fixture') as url:run_editor(b,url,True)
        if Path('.local/catalog.json').exists():
            with server() as url:
                run_editor(b,url,False)
                for name in ['chromium','firefox','webkit']:
                    engine=getattr(pw,name).launch()
                    geometry(engine,url,name)
                    engine.close()
        with server('--fixture','--readonly') as url:
            p=b.new_page()
            p.goto(url)
            p.locator('.wide .line').first.click()
            require(p.locator('textarea').first.is_disabled(),'readonly')
            api=p.request
            d=api.get(url+'data',headers={'X-Studio-Read':'1'}).json()
            headers={'Origin':url.rstrip('/'),'X-Studio':d['token']}
            require(api.post(url+'save',data={},headers=headers).status==403,'readonly API')
            require(api.post(url+'preview',data={},headers={**headers,'Origin':'null'}).status==403,'origin')
            require(api.post(url+'preview',data={},headers={**headers,'X-Studio':'wrong'}).status==403,'csrf')
            require(api.post(url+'preview',data={'x':'x'*262145},headers=headers).status==413,'limit')
            require(api.post(url+'preview',data={'path':'x'},headers=headers).status==422,'payload')
            require(api.get(url+'content/publication.json').status==404,'file path')
            results.append(dict(scope='readonly',api='PASS'))
            p.close()
        b.close()
    (OUT.parent/'studio.json').write_text(json.dumps(results,indent=2))
    print('PASS studio',len(results),'records, readonly')
