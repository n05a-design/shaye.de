from pathlib import Path
import hashlib, base64
root=Path(__file__).resolve().parent
src=root/'src'
parts=['definitions.js','model.js','render.js','validation.js','delivery.js','workspace.js','projects.js','media.js','composition.js','agent-delivery.js','lifecycle.js','editorial.js','creative.js','events.js']
css='\n'.join((src/p).read_text(encoding='utf-8') for p in ['base.css','workspace.css','projects.css','media.css','composition.css','agent-delivery.css','lifecycle.css','editorial.css','creative.css'])
js='\n'.join((src/p).read_text(encoding='utf-8') for p in parts)
assert '</script' not in js.lower() and '</style' not in css.lower()
script_hash=base64.b64encode(hashlib.sha256(('\n'+js).encode('utf-8')).digest()).decode('ascii')
html=(src/'shell.html').read_text(encoding='utf-8').replace('__SCRIPT_HASH__',script_hash).replace('<!-- STYLES -->','<style>\n'+css+'</style>').replace('<!-- SCRIPTS -->','<script>\n'+js+'</script>')
out=root/'SHAYE-Content-Desk-V2.5.2.html'
out.write_bytes(html.encode('utf-8'))
print(out.name,hashlib.sha256(out.read_bytes()).hexdigest())
