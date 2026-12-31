#!/usr/bin/env python3
"""V2.4: synthetic UI and local CLI qualification. No native Foundation render claimed."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from browser_support import chromium_options
import hashlib,json,os,traceback,subprocess,tempfile,sys,io,zipfile,struct
from PIL import Image
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
R=Path(__file__).resolve().parents[1]; H=R/'SHAYE-Content-Desk-V2.5.2.html'; E=R/'evidence'; sys.path.insert(0,str(R))
from verify_intake import verify
from creative_reference import capture,extract
sha=lambda b:hashlib.sha256(b).hexdigest();results=[];errors=[];foreign=[]

def check(name,fn):
 try:
  detail=fn();results.append(dict(name=name,status='PASS',detail=detail or ''));print('PASS',name,detail or '',flush=True)
 except Exception as e:
  results.append(dict(name=name,status='FAIL',detail=str(e)));print('FAIL',name,str(e),flush=True);traceback.print_exc()

def png(color):
 b=io.BytesIO();Image.new('RGB',(64,40),color).save(b,format='PNG');return b.getvalue()

def test_font(path):
 # Generated glyphs only; no external or redistributed font files.
 fb=FontBuilder(1000,isTTF=True);order=['.notdef','space','A'];fb.setupGlyphOrder(order);fb.setupCharacterMap({32:'space',65:'A'})
 glyphs={}
 for name in order:
  pen=TTGlyphPen(None)
  if name=='A':pen.moveTo((80,0));pen.lineTo((300,700));pen.lineTo((520,0));pen.closePath()
  glyphs[name]=pen.glyph()
 fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({g:(600,0) for g in order});fb.setupHorizontalHeader(ascent=800,descent=-200);fb.setupNameTable({'familyName':'Synthetic CW','styleName':'Regular','uniqueFontIdentifier':'CW-synthetic-test','fullName':'Synthetic CW Regular','psName':'SyntheticCW-Regular'});fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200);fb.setupPost();fb.setupMaxp();fb.setupFvar([('wght',100,400,900,'Weight')],[]);fb.setupGvar({g:[] for g in order});fb.save(path)

css=''' :root { --paper:#121212; --surface:#323237; --ink:#e0e0e0; --accent:#fedb43; }\n:root[data-theme="light"] { --paper:#e0e0e0; --surface:#f9f9f9; --ink:#2c2c2e; --accent:#2c2c2e; }\n'''
ref={}
with tempfile.TemporaryDirectory() as td:
 T=Path(td);repo=T/'repo';repo.mkdir();out=T/'ref.json'
 def git(*args):return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.STDOUT)
 def cli():
  git('init','-q');git('config','user.name','Synthetic');git('config','user.email','synthetic@example.invalid');(repo/'src/styles').mkdir(parents=True);(repo/'src/components').mkdir();(repo/'src/styles/system.css').write_text(css);(repo/'src/components/Case.astro').write_text('<!-- synthetic -->');git('add','.');git('commit','-qm','test');head=git('rev-parse','HEAD').decode().strip();cmd=[sys.executable,str(R/'creative_reference.py'),str(repo),str(out)];subprocess.run(cmd,check=True,capture_output=True);raw=out.read_bytes();x=json.loads(raw);assert sha(x['payload'].encode())==x['sha256'];payload=json.loads(x['payload']);assert payload['head']==head and payload['components']==['Case.astro'] and payload['themes']==extract(css) and payload['sourceSha256']==sha((repo/'src/styles/system.css').read_bytes());assert subprocess.run(cmd,capture_output=True).returncode==2 and out.read_bytes()==raw;(repo/'dirty.txt').write_text('dirty');assert subprocess.run([*cmd[:-1],str(T/'dirty.json')],capture_output=True).returncode==2 and not (T/'dirty.json').exists();(repo/'dirty.txt').unlink();assert subprocess.run([*cmd[:-1],str(repo/'ref.json')],capture_output=True).returncode==2 and not (repo/'ref.json').exists();assert not git('status','--porcelain');ref['raw']=raw;return 'Clean Git HEAD, source digest, literal tokens, no overwrite, dirty-worktree and source-tree refusal.'
 check('Read-only local Foundation token capture',cli)
 def badcss():
  for x in [css.replace('#fedb43','var(--other)'),css.replace('--accent:#fedb43;','--accent:#fedb43;--accent:#000000;'),css.replace(':root[data-theme="light"]',':root')]:
   try:extract(x)
   except ValueError:continue
   raise AssertionError('Ambiguous/nonliteral tokens accepted')
  return 'Strict supported token syntax, no executable CSS imported.'
 check('Token extraction negative cases',badcss)
 test_font(T/'synthetic.ttf');subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i','color=c=red:s=64x48:r=12:d=1','-c:v','libvpx','-pix_fmt','yuv420p',str(T/'clip.webm')],check=True)
 with sync_playwright() as pw:
  b=pw.chromium.launch(**chromium_options(pw),args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000},color_scheme='dark',accept_downloads=True)
  def fresh():
   p=c.new_page();p.set_default_timeout(10000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:foreign.append(r.url) if r.url.startswith(('http://','https://')) else None);p.on('dialog',lambda d:d.accept());p.set_content(H.read_text());p.evaluate("showPanel('module',false);$('cwWorkspace').open=true;refreshCreative()");return p
  def mode(p,name):p.locator('#cwMode').select_option(name)
  def select(p,id,v):p.locator('#'+id).select_option(v)
  def click(p,id):p.locator('#'+id).click()
  def file(p,id,name,kind,data):p.locator('#'+id).set_input_files({'name':name,'mimeType':kind,'buffer':data})
  def add_images(p):
   p.evaluate("showPanel('medien',false)");p.locator('#mediaFiles').set_input_files([{'name':'red.png','mimeType':'image/png','buffer':png('red')},{'name':'blue.png','mimeType':'image/png','buffer':png('blue')},{'name':'green.png','mimeType':'image/png','buffer':png('green')}]);p.evaluate("state.media[2].role='evidence';showPanel('module',false);addModule('grid');state.modules[0].refs='M01, M02';state.modules[0].notes='Existing notes';renderModules();refresh();$('cwWorkspace').open=true;refreshCreative()")
  p=fresh();add_images(p)
  def layout():
   select(p,'cwModule','0');select(p,'cwLayout','asym');select(p,'cwRatio','portrait');select(p,'cwGap','airy');select(p,'cwView','compare');assert p.locator('#cwCanvas .cw-board').count()==2;assert p.locator('#cwCanvas .cw-figure').count()==4;assert p.evaluate("getComputedStyle(document.querySelector('.cw-board')).backgroundColor")=='rgb(18, 18, 18)';assert p.evaluate("getComputedStyle(document.querySelectorAll('.cw-board')[1]).backgroundColor")=='rgb(224, 224, 224)';assert p.evaluate("state.modules[0].notes")=='Existing notes';click(p,'cwApplyLayout');assert p.evaluate("state.modules[0].notes.startsWith('Existing notes')&&state.modules[0].notes.includes('asym')&&state.modules[0].refs==='M01, M02'");assert p.evaluate('projectById().history.length')==1;before=p.evaluate('JSON.stringify(snapshot())');click(p,'cwApplyLayout');assert p.evaluate('JSON.stringify(snapshot())')==before;p.locator('#cwWorkspace').screenshot(path=str(E/'creative-composition.png'));return 'Actual media previews, historical dark/light colors, protected append, no duplicate note.'
  check('Concept review and checkpointed layout handoff',layout)
  def photos():
   mode(p,'photo');select(p,'cwPhotoModule','0');click(p,'cwPhotoFromModule');assert p.evaluate('cwPhotoIds')==['M01','M02'];assert p.locator('#cwContact button').count()==2;p.get_by_role('button',name='Bild M02 nach oben').click();assert p.evaluate('cwPhotoIds')==['M02','M01'];click(p,'cwPhotoApply');assert p.evaluate("state.modules[0].refs")=='M02, M01';assert p.evaluate('state.media[2].role')=='evidence';p.locator('#cwWorkspace').screenshot(path=str(E/'creative-photography.png'));return 'Existing M-IDs reordered through actual controls; evidence excluded; checkpoint before replacement.'
  check('Contact sheet, curation and module application',photos)
  def module_identity():
   p.evaluate("addModule('comparison');state.modules[1].title='Second';renderModules();refresh()");select(p,'cwPhotoModule','0');p.evaluate('moveModule(state.modules[0],1)');assert p.locator('#cwPhotoModule').input_value()=='1';p.evaluate('state.modules.splice(1,1);renderModules();refresh()');assert p.locator('#cwPhotoModule').input_value()=='';expect(p.locator('#cwPhotoApply')).to_be_disabled();return 'Object-bound target follows move and invalidates on deletion.'
  check('Stable target and no accidental application after deletion',module_identity)
  def ambiguity():
   p.evaluate("state.media[1].filename=state.media[0].filename;state.modules[0].refs='red.png';renderAll();showPanel('module',false)");select(p,'cwPhotoModule','0');before=p.evaluate('cwPhotoIds.slice()');click(p,'cwPhotoFromModule');expect(p.locator('#cwStatus')).to_contain_text('nicht eindeutige');assert p.evaluate('cwPhotoIds')==before;return 'Ambiguous filename does not silently select an image.'
  check('Ambiguous media references fail closed',ambiguity)
  def reference():
   mode(p,'reference');assert p.locator('#cwSwatches .cw-swatch').count()==8;file(p,'cwReferenceFile','ref.json','application/json',ref['raw']);expect(p.locator('#cwStatus')).to_contain_text('formal und per Digest');assert p.evaluate('cwRef.head.length') in (40,64);bad=json.loads(ref['raw']);bad['sha256']='0'*64;file(p,'cwReferenceFile','bad.json','application/json',json.dumps(bad).encode());expect(p.locator('#cwStatus')).to_contain_text('nicht übernommen');assert p.evaluate('cwRef.head.length') in (40,64);click(p,'cwResetReference');assert p.evaluate('cwRef.head')=='5711d7e';file(p,'cwRenderA','private-a.png','image/png',png('red'));file(p,'cwRenderB','private-b.png','image/png',png('blue'));expect(p.locator('#cwRenders img')).to_have_count(2);assert p.evaluate("Array.from(document.querySelectorAll('#cwRenders img')).every(i=>i.complete&&i.naturalWidth===64)");file(p,'cwRenderA','bad.png','image/png',b'<svg onload="alert(1)"></svg>');expect(p.locator('#cwStatus')).to_contain_text('nicht übernommen');assert p.locator('#cwRenders img').count()==2;click(p,'cwClearRenders');assert p.locator('#cwRenders img').count()==0;return 'Digest, schema, two real decoded local images, corrupt input refused and local clear.'
  check('Token import and private rendered-image comparison',reference)
  def fonts():
   p.evaluate("state.fields.type='family';renderAll();showPanel('medien',false)");file(p,'mediaFiles','synthetic.ttf','font/ttf',(T/'synthetic.ttf').read_bytes());p.evaluate("showPanel('module',false);$('cwWorkspace').open=true;refreshCreative()");mode(p,'type');select(p,'cwFont','M04');click(p,'cwLoadFont');expect(p.locator('#cwFontStatus')).to_contain_text('1 fvar-Achse',timeout=15000);assert p.evaluate('cwFontFace.status')=='loaded';assert p.evaluate('cwFontAxes.map(a=>[a.tag,a.min,a.def,a.max])')==[['wght',100,400,900]];p.locator('#cwAxes input').fill('720');p.locator('#cwSpecimen').fill('AAA');assert p.evaluate("$('cwSpecimenA').style.fontVariationSettings")=='"wght" 720';click(p,'cwApplyType');assert 'wght: 720' in p.evaluate('state.fields.fontSpecimens');assert p.evaluate('state.media[3].rights')=='unknown';p.locator('#cwWorkspace').screenshot(path=str(E/'creative-typography.png'));return 'Actual generated local variable font loaded in Chromium; fvar bounds and selected values; no rights elevation.'
  check('Local variable font, specimen and persistent planning note',fonts)
  def video():
   p.evaluate("showPanel('medien',false)");file(p,'mediaFiles','clip.webm','video/webm',(T/'clip.webm').read_bytes());p.evaluate("showPanel('module',false);$('cwWorkspace').open=true;refreshCreative()");mode(p,'video');select(p,'cwVideo','M05');click(p,'cwLoadVideo');expect(p.locator('#cwVideoStatus')).to_contain_text('Lokale Dauer:',timeout=15000);p.wait_for_function("()=>$('cwPlayer').readyState>=2");p.locator('#cwPosterTime').fill('0.5');click(p,'cwSeekPoster');p.wait_for_function("()=>!$('cwPlayer').seeking&&$('cwPlayer').currentTime>0.4");expect(p.locator('#cwCapture')).to_be_enabled();with_png=None
   with p.expect_download(timeout=15000) as d:click(p,'cwCapture')
   with_png=Path(d.value.path()).read_bytes();im=Image.open(io.BytesIO(with_png));assert im.size==(64,48) and im.format=='PNG';assert p.evaluate('state.media.length')==5;select(p,'cwPoster','M01');p.locator('#cwStart').fill('2');click(p,'cwApplyVideo');expect(p.locator('#cwStatus')).to_contain_text('außerhalb');assert p.evaluate("state.media[4].posterRef")=='';p.locator('#cwStart').fill('0');click(p,'cwApplyVideo');assert p.evaluate("state.media[4].posterRef")=='M01' and 'Posterzeit 0.5s' in p.evaluate('state.fields.sequenceNotes');p.locator('#cwWorkspace').screenshot(path=str(E/'creative-video.png'));return 'Actual WebM decoding and seek, PNG download independently decoded; invalid range rejected, explicit poster assignment.'
  check('Moving image: local decode, time bounds and frame download',video)
  def isolation():
   p.evaluate("newProject();showPanel('module',false);$('cwWorkspace').open=true;refreshCreative()");assert p.evaluate('!cwVideoUrl&&!cwFontFace&&cwPhotoIds.length===0&&cwRenders.size===0');assert p.evaluate("$('cwSpecimen').value.includes('SHAYE')");assert p.evaluate("!$('cwPlayer').hasAttribute('src')");assert p.evaluate('state.media.length')==0;return 'Font face, video blob and render images removed on project switch.'
  check('Private preview state and resource lifecycle',isolation)
  def responsive():
   for width in (320,768,1440):
    p.set_viewport_size({'width':width,'height':900})
    for theme in ('dark','light'):
     p.evaluate('t=>document.documentElement.dataset.theme=t',theme)
     for m in ['layout','photo','type','video','reference']:
      mode(p,m);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,theme,m,p.evaluate('document.documentElement.scrollWidth'))
   ids=p.evaluate("Array.from(document.querySelectorAll('[id]')).map(x=>x.id)");assert len(ids)==len(set(ids));assert not errors and not foreign,(errors,foreign);return '30 width/theme/mode combinations, no duplicate IDs, runtime errors or external HTTP(S) requests.'
  check('Responsive and offline safety matrix',responsive)
  p.close();b.close()
(E/'creative-results.json').write_text(json.dumps({'sha256':sha(H.read_bytes()),'referenceToolSha256':sha((R/'creative_reference.py').read_bytes()),'results':results,'runtime_errors':errors,'http_requests':foreign},indent=2,ensure_ascii=False)+'\n');print(f'{sum(r["status"]=="PASS" for r in results)}/{len(results)} PASS');assert all(r['status']=='PASS' for r in results)
