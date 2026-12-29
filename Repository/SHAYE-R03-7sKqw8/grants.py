import sys,json
sys.path.insert(0,"scripts")
from synthetic10 import PIN,inputs,claims,authorize,ROUTES,need
from snapshot import plan
from pathlib import Path
from copy import deepcopy
f=inputs()
u=claims(f)
e=json.loads(PIN.read_bytes())['authority']
authorize(f,u,e)
def deny(label,fn):
    try:fn()
    except ValueError as err:print(label,'rejected',str(err)[:110])
    else:raise RuntimeError(label)
for role in ('webfont','hero.asset.'):
    key=next(k for k,v in u.items() if v['role'].startswith(role))
    deny(role,lambda:authorize(f,u,dict(e,approvedUses=[x for x in e['approvedUses'] if x!=key])))
    deny(role+' HOLD',lambda:authorize(f,dict(u,**{key:dict(u[key],rights='HOLD')}),e))
for field,value in [('revoked',True),('expires','2001-01-01'),('profile','real'),('holder',''),('inputs','wrong')]:
    deny(field,lambda:authorize(f,u,dict(e,**{field:value})))
deny('no grant',lambda:authorize(f,u,{}))
deny('bytes',lambda:authorize(dict(f,**{'variants/E.css':b'bad'}),u,e))
db=json.loads(f['catalog.json'])
content={Path(k).stem:json.loads(v) for k,v in f.items() if k.startswith('content/')}
assets={k[6:]:v for k,v in f.items() if k.startswith('public/')}
deny('missing destination',lambda:plan(db,content,ROUTES-{'/architektur/','/projects/glide-to-do/'},assets))
deny('protected',lambda:plan(db,content,ROUTES|{'/system/'},assets))
for slide in content['site']['heroSlides']:slide['scope']='private'
bundle,_=plan(db,content,ROUTES-{'/projects/glide-to-do/'},assets)
need(b'Fixture Hero' not in bundle['src/catalog.ts'] and b'Fixture Case' not in bundle['src/catalog.ts'],'private slides')
f['content/site.json']=json.dumps(content['site']).encode()
need(not any(u['role'].startswith('hero.') for u in claims(f).values()),'private uses')
print('PASS private slides excluded from inventory and snapshot')
from snapshot import assemble,sha
from bs4 import BeautifulSoup
bundle,manifest=plan(db,content,ROUTES-{'/projects/glide-to-do/'},assets)
grant=dict(scope='SYNTHETIC_ONLY',snapshot=sha(manifest),approved=manifest['uses'],revoked=False,expires='2099-01-01')
site,report=assemble(bundle,manifest,grant,sha(grant))
doc=BeautifulSoup((site/'index.html').read_text(),'html.parser')
need(doc.html['data-design']=='E' and doc.h1.get_text(strip=True) and not doc.select('.slide,.switch,[data-slide]'),'empty fallback')
print('PASS text fallback',len(manifest['routes']),doc.h1.get_text(strip=True))
