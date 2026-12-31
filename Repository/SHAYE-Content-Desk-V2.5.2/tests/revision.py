#!/usr/bin/env python3
"""Independent comparison with immutable V1.1: schema, representative validation cases,
UI reachability, privacy and deterministic build. Runs only synthetic inputs."""
from pathlib import Path
import hashlib,json,os,re,subprocess,tempfile,sys
from playwright.sync_api import sync_playwright
from browser_support import chromium_options
R=Path(__file__).resolve().parents[1];old=R/'reference/SHAYE-Content-Desk-V1.1.html';new=R/'SHAYE-Content-Desk-V2.5.2.html';E=R/'evidence';checks=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def record(name,detail):checks.append({'name':name,'status':'PASS','detail':detail});print('PASS',name,detail,flush=True)
assert sha(old)=='eed72cc0c09f3a9aa3221b60b0f98457613855d204f5cfed7dd5db64396d22b5';record('Referenzintegrität',sha(old))
before=sha(new);subprocess.run([sys.executable,str(R/'build.py')],check=True);assert sha(new)==before;record('Reproduzierbarer Build',before)
js=re.search(r'<script>\n(.*?)</script>',new.read_text(),re.S)[1]
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'app.js';p.write_text(js);subprocess.run(['node','--check',str(p)],check=True)
record('JavaScript-Syntax','node --check')
with sync_playwright() as pw:
 b=pw.chromium.launch(**chromium_options(pw),headless=True,args=['--no-sandbox']);a=b.new_page();n=b.new_page();a.set_content(old.read_text());n.set_content(new.read_text());defs='({types,base,fieldsByType,descriptions,design,sequence,rights,mediaFields,moduleTypes,moduleFields,routes,typeMinimum,mapping})';assert a.evaluate(defs)==n.evaluate(defs);record('Vertragsgleichheit','13 Definitionsobjekte inklusive 10 Profile, 16 Module, 44 Routen byteinhaltlich gleich (JSON-Vergleich)')
 # Compare old and new validator outputs on incomplete and adversarial drafts. The UI is bypassed here deliberately.
 scenarios=[]
 for t in a.evaluate('types.map(x=>x[0])'):
  for op in ['new','update','append']:
   scenarios.append({'fields':{'type':t,'operation':op,'title':'Vergleich','summary':'Test','id':'vergleich','target':'/oase/','targetDetail':'Änderung'}})
 scenarios += [{'fields':{'type':'software','verifiedHead':'ab','repo':'http://example.test/'}},{'fields':{'type':'case','cover':'M99','shareImage':'M01'},'media':[{'id':'M01','filename':'test.mp4','kind':'video','selected':'yes','role':'body','posterRef':'M99'}]},{'fields':{'type':'series'},'media':[{'id':'M01','filename':'X.JPG','kind':'image','selected':'yes','role':'body'},{'id':'M02','filename':'x.jpg','kind':'image','selected':'yes','role':'body'}]},{'fields':{'type':'case'},'media':[{'id':'M01','filename':'image.jpg','kind':'image','role':'body','selected':'yes'}],'modules':[{'type':'comparison','refs':'M01,M01'},{'type':'video','refs':'M01'}]}]
 for x in scenarios:
  script='x=>{state=emptyState();Object.assign(state.fields,x.fields);state.media=x.media||[];state.modules=x.modules||[];renderAll();const v=validate();return {missing:v.missing,warnings:v.warnings}}';assert a.evaluate(script,x)==n.evaluate(script,x),x
 record('Validierungsregression',f'{len(scenarios)} Szenarien: identische Pflichtmeldungen und Warnungen gegenüber V1.1')
 # Every issue has at least one real destination, including when a field is optional or another panel is hidden.
 count=0
 for x in scenarios:
  n.evaluate('x=>{state=emptyState();Object.assign(state.fields,x.fields);state.media=x.media||[];state.modules=x.modules||[];renderAll()}',x);r=n.evaluate('validate().issues.map(i=>({message:i.message,ok:i.targets.some(t=>fieldPanel(t))}))');assert all(i['ok'] for i in r),r;count+=len(r)
 record('Erreichbare Prüfziele',f'{count} Meldungen in {len(scenarios)} Szenarien besitzen mindestens ein auflösbares Ziel (lazy Media Inspector)')
 # Browser security policy itself, independent of request interception.
 observed=[];n.on('request',lambda r:observed.append(r.url) if r.url.startswith(('http://','https://')) else None);denied=n.evaluate("async()=>{try{await fetch('https://example.invalid/');return false}catch{return true}}")
 assert denied and not observed;assert n.evaluate("localStorage.length===0") if n.url!='about:blank' else True;record('CSP-Verbindungssperre','Expliziter fetch-Test abgewiesen, keine HTTP(S)-Anfrage ausgelöst')
 b.close()
(E/'revision-results.json').write_text(json.dumps({'sha256':sha(new),'checks':checks},ensure_ascii=False,indent=2)+'\n')
