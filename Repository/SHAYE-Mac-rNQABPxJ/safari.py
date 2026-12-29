import urllib.request as u,urllib.error,json,subprocess,socket,time
with socket.socket() as s:
 s.bind(('127.0.0.1',0));port=s.getsockname()[1]
proc=subprocess.Popen(['safaridriver','-p',str(port)])
def request(method,path,body=None):
 r=u.Request('http://127.0.0.1:'+str(port)+path,method=method,headers={'Content-Type':'application/json'},data=json.dumps(body).encode() if body else None)
 with u.urlopen(r,timeout=18) as res:return json.load(res)['value']
session=None
try:
 time.sleep(1)
 session='/session/'+request('POST','/session',{'capabilities':{'alwaysMatch':{'browserName':'safari'}}})['sessionId']
 request('POST',session+'/url',{'url':'http://127.0.0.1:4328/digitale-skulptur/'})
 print(request('POST',session+'/execute/async',{'script':"""const done=arguments[0],v=document.querySelector('video');if(!v)return done('no video');v.muted=true;v.onseeked=()=>done([v.duration,v.currentTime]);v.play().then(()=>v.currentTime=1.5).catch(e=>done(e.name));""",'args':[]}))
except urllib.error.HTTPError as ex:print(ex.read().decode()[:420])
finally:
 if session: request('DELETE',session)
 proc.terminate();proc.wait()
