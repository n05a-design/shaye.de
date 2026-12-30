"""Verify every visible comparison path, preferences and offline export in an isolated context."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from capture import OUT,cases,sites
from check import require

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport=dict(width=1440,height=900),accept_downloads=True)
    page.set_default_timeout(6000)
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto("http://127.0.0.1:4331/")
    page.add_script_tag(path="node_modules/axe-core/axe.min.js")
    issues=page.evaluate("async()=>(await axe.run()).violations.map(v=>[v.id,v.nodes[0].target])")
    require(not issues,issues)
    require(set(page.locator("#route option").evaluate_all("els=>els.map(e=>e.value)"))==set(cases),"routes")
    for key in sites:
        page.locator(f'input[value="{key}"]').uncheck()
        require(page.locator("article").count()==2,key)
        page.locator(f'input[value="{key}"]').check()
    page.select_option("#route","/oase/")
    page.select_option("#aspect","Bildwirkung")
    page.select_option("#pick","Kombination")
    page.fill("#note","QA")
    page.click("#save")
    page.reload()
    page.select_option("#route","/oase/")
    page.select_option("#aspect","Bildwirkung")
    require(page.input_value("#note")=="QA","restore")
    with page.expect_download() as downloaded:
        page.click("#export")
    record=json.loads(downloaded.value.path().read_bytes())
    require(len(record)==1 and record[0]["note"]=="QA" and record[0]["path"]=="/oase/","export")
    page.select_option("#cut","full")
    seen=set()
    for width in ("1440","390"):
        page.set_viewport_size(dict(width=int(width),height=900))
        page.select_option("#size",width)
        for theme in ("light","dark"):
            page.select_option("#theme",theme)
            for path in cases:
                page.select_option("#route",path)
                names=page.evaluate("async()=>Promise.all([...document.images].map(async i=>{await i.decode();return i.getAttribute('src')}))")
                require(len(names)==3 and page.evaluate("document.documentElement.scrollWidth<=innerWidth"),path,width,names)
                require(page.locator("article .caption a").evaluate_all("els=>els.map(e=>e.href)")==[
                    f'http://127.0.0.1:{port}'+('/' if path=='menu' else path) for port in sites.values()],path)
                for name in names:
                    with Image.open(OUT/"compare"/name) as im:
                        require(im.width==int(width) or im.height==16000,name)
                    seen.add(name)
    require(len(seen)==len(sites)*4*len(cases) and not errors,len(seen),errors)
    print("PASS",len(seen),"screenshots, live targets, local storage, export, axe")
    browser.close()
