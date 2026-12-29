"""Run against unpacked V0.6.0 review. Real UI code, mocked API; no actual writes/build."""
import sys,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve(); data=json.loads((root/'fixture/catalog.json').read_text()); site=json.loads((root/'fixture/content/site.json').read_text()); layouts=json.loads((root/'fixture/content/layouts.json').read_text()); editorial=json.loads((root/'fixture/content/editorial.json').read_text()); captions=json.loads((root/'fixture/content/captions.json').read_text())
pages=[]; cases={}; series={}; labels={}
for p in data['pages']:
 q={k:p[k] for k in ('id','kind','title','slug','summary','rights')}; q['open']=False; q['media']=[{'id':i,'label':captions.get(p['id'],{}).get(i,p['title']),'rights':data['media'][i]['rights']} for i in p['images']] if p['kind'] in ('case','series') else []; pages.append(q)
 if p['kind']=='case':
  mods=[]
  for i,m in enumerate(layouts[p['id']]['modules']):
   key=p['id']+'-'+m['type']+'-'+str(i);labels[key]=m.get('title',m['type']);mods.append({'key':key,**{k:m[k] for k in ('asset','assets') if k in m}})
  cases[p['id']]={'modules':mods,'sections':{k:v for k,v in editorial[p['id']]['sections'].items() if k not in ('role','outcome')}}
 if p['kind']=='series':series[p['id']]={a['id']:a['label'] for a in q['media']}
initial={'version':1,'cases':cases,'series':series,'home':{'study':'a','cases':site['curatedCases']}}
reply={'pages':pages,'headings':{'context':'Ausgangslage'},'labels':labels,'draft':initial,'revision':'a'*64,'number':0,'history':[{'number':0,'revision':'a'*64,'date':None}],'readonly':False,'fixture':True,'token':'synthetic'}
results=[]
def result(name,ok,detail):results.append({'test':name,'expected_met':bool(ok),'detail':detail})
with sync_playwright() as pw:
 b=pw.chromium.launch(); p=b.new_page(viewport={'width':1440,'height':900},color_scheme='dark'); mode={'preview':409}
 def setup():
  p.goto('about:blank');p.emulate_media(color_scheme='dark')
  html=(root/'studio/index.html').read_text();html=html.replace('<script type="module" src="/app.mjs"></script>','').replace('<link rel="stylesheet" href="/tokens.css" />','').replace('<link rel="stylesheet" href="/studio.css" />','')
  p.set_content(html)
  for f in ['design/studio.tokens.css','studio/studio.css']:p.add_style_tag(content=(root/f).read_text())
  p.evaluate('(r)=>{window.mockReply=r;window.fetch=async(path,opts)=>{if(path==="/data")return {ok:true,json:async()=>structuredClone(window.mockReply)};if(path==="/preview")return {ok:false,status:409,json:async()=>({error:"Vorschau wird bereits erstellt.",code:"PREVIEW_BUSY"})};return {ok:false,status:422,json:async()=>({error:"Entwurf ungültig. Text, Reihenfolge und Bildzuordnung prüfen."})}}}',reply)
  controls=(root/'studio/controls.mjs').read_text().replace('export ',''); app=(root/'studio/app.mjs').read_text().split('\n',1)[1]
  p.add_script_tag(content='(()=>{'+controls+'\n'+app+'\n})();');p.locator('.feature').wait_for()
 setup()
 p.emulate_media(color_scheme='light');p.wait_for_timeout(100); label=p.locator('#theme').inner_text();bg=p.evaluate('getComputedStyle(document.documentElement).backgroundColor');result('S01 system theme label updates',label=='Dunkel' and bg=='rgb(224, 224, 224)',f'background={bg}, label={label}')
 p.locator('#theme').click();bg=p.evaluate('getComputedStyle(document.documentElement).backgroundColor');result('S02 first click after system theme changes appearance',bg=='rgb(18, 18, 18)',bg)
 p.locator('.wide .line').first.click(); text=p.locator('textarea').first;text.fill('Neuer Entwurf');p.locator('#preview').click();p.get_by_text('Vorschau wird bereits erstellt.',exact=True).wait_for();result('S03 transient preview busy does not lock save',p.locator('#save').is_enabled(),p.locator('#state').inner_text());result('S04 transient preview busy remains retryable',p.locator('#preview').is_enabled(),p.locator('#state').inner_text())
 p.locator('#discard').click();p.locator('#accept').click();p.wait_for_timeout(100);text.fill('Neuer Entwurf nach Verwerfen');result('S05 discard permits editing and saving after busy',p.locator('#save').is_enabled(),p.locator('#state').inner_text())
 setup();p.locator('.wide .line').first.click();text.fill('');p.locator('#save').click();p.get_by_text('Prüfung fehlgeschlagen',exact=True).wait_for();result('S06 validation identifies invalid input semantically',text.get_attribute('aria-invalid')=='true' and bool(text.get_attribute('aria-describedby')),f'aria-invalid={text.get_attribute("aria-invalid")}, aria-describedby={text.get_attribute("aria-describedby")}')
 setup();p.locator('.wide .line').first.click();original=text.input_value();text.fill('Undo-Test');p.locator('#undo').click();result('S07 undo restores field',text.input_value()==original,text.input_value());p.locator('#redo').click();result('S08 redo restores field',text.input_value()=='Undo-Test',text.input_value());b.close()
print(json.dumps(results,ensure_ascii=False,indent=2))
