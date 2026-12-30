from synthetic10 import *
from release_manifest import workspace
pin=json.loads(PIN.read_bytes())
files=inputs()
changes={k for k,v in files.items() if digest(v)!=pin["inputs"][k]}
print(changes,flush=True)
assert changes=={'variants/build.py','src/components/Tester.astro'}
for k in changes: pin["inputs"][k]=digest(files[k])
pin['authority']['inputs']=sha(pin['inputs'])
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
write(PIN,pin)
r=graph(render(authorize(files,claims(files),pin['authority']),workspace(ROOT,'repin-')/'a'))
def delta(x,y,allowed):
 changed={k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)}
 print(changed,flush=True)
 assert changed<=allowed
delta(pin['outputs'],r['outputs'],{'rift/index.html'})
assert pin['edges']==r['edges'] and pin['chunks']==r['chunks']
pin.update(r)
write(PIN,pin)
from test_public_release import fixture,select,render_pair
p=ROOT/'tests/public-fixture.json'
g=json.loads(p.read_bytes())
t=ROOT/'tests/test_public_release.py'
old=sha(g)
assert old in t.read_text()
f,m=select(fixture(),PROFILE)
assert m['uses']==g['approved']
_,r=render_pair(f,m,public_profile=PROFILE)
delta(g['outputs'],r['outputs'],{'404.html','rift/index.html'})
g.update(snapshot=sha(m),outputs=r['outputs'])
write(p,g)
t.write_text(t.read_text().replace(old,sha(g)))
