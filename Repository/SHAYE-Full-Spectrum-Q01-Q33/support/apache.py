import os,subprocess,tempfile,time,socket,shutil,json
from pathlib import Path
from http.client import HTTPConnection
r=Path(os.environ['R'])
site=Path((r/'full/private-2.log').read_text().splitlines()[-1])
with tempfile.TemporaryDirectory() as d:
 base=Path(d)
 root=base/'portfolio'
 root.mkdir()
 sibling=base/'control'
 sibling.mkdir()
 (sibling/'index.html').write_text('control')
 files={}
 for ext in ('css','js','webm','webp','woff2','xml','txt','html'):
  f=next(site.rglob('*.'+ext))
  shutil.copyfile(f,root/f.name)
  files[ext]=f.name
 shutil.copyfile(site/'index.html',root/'index.html')
 shutil.copyfile('docs/hosting/alfahosting.htaccess.template',root/'.htaccess')
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0))
  port=sock.getsockname()[1]
 conf=base/'local.conf'
 modules='mpm_event unixd authz_core mime dir headers rewrite filter deflate'.split()
 config='\n'.join(f'LoadModule {m}_module /usr/libexec/apache2/mod_{m}.so' for m in modules)
 conf.write_text(f'''ServerRoot "{base}"
{config}
Listen 127.0.0.1:{port}
ServerName localhost
PidFile "{base}/httpd.pid"
ErrorLog "{r}/apache-errors.log"
TypesConfig /etc/apache2/mime.types
DocumentRoot "{base}"
<Directory "{base}">
Require all granted
AllowOverride None
</Directory>
<Directory "{root}">
AllowOverride All
</Directory>
''')
 cmd=['/usr/sbin/httpd','-f',str(conf)]
 subprocess.run(cmd+['-t'],check=True)
 proc=subprocess.Popen(cmd+['-DFOREGROUND'])
 try:
  time.sleep(1)
  data={}
  for k,v in {**files,'control':'../control/index.html'}.items():
   conn=HTTPConnection('127.0.0.1',port,timeout=5)
   conn.request('GET','/control/index.html' if k=='control' else '/portfolio/'+v,headers={'Accept-Encoding':'gzip',**({'Range':'bytes=0-4'} if k=='webm' else {})})
   resp=conn.getresponse()
   data[k]=dict(status=resp.status,headers=dict(resp.getheaders()),length=len(resp.read()))
   conn.close()
  (r/'apache.json').write_text(json.dumps(data,indent=2))
  for k,v in data.items():
   h=v['headers']
   assert v['status']==(206 if k=='webm' else 200)
   assert ('X-Content-Type-Options' in h)==(k!='control')
   assert 'immutable' not in h.get('Cache-Control','')
   if k in ('css','js','html','xml'):assert h['Content-Encoding']=='gzip'
 finally:
  proc.terminate()
  proc.wait(timeout=10)
