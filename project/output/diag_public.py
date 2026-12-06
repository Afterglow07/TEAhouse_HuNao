import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='pub-diag-'+str(int(time.time()))
URL='https://hudao-teahouse.app.workbuddy.host/?sharecode=NA5EQIAXYU'
def run(*a,timeout=240):
    p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=timeout)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
def ev(c):
    rc,out,err=run('eval','-b',base64.b64encode(c.encode()).decode())
    return out if not rc else ('ERR:'+err[:300])
run('set','viewport','1280','800')
run('open',URL)
time.sleep(90)
code='''(function(){
 var rs=performance.getEntriesByType('resource');
 var b=rs.filter(function(e){return /tea-stack-experience/.test(e.name);});
 return JSON.stringify({
  pc:typeof window.pc,
  app:typeof window.app,
  teahouse:typeof window.teahouse,
  opening:!!document.getElementById('tea-opening'),
  bodyText:(document.body.innerText||'').slice(0,600),
  resCount:rs.length,
  bundle:b.map(function(e){return {name:e.name.split('/').pop(),status:e.responseStatus,transfer:e.transferSize,decoded:e.decodedBodySize};}),
  failed:rs.filter(function(e){return e.responseStatus&&e.responseStatus>=400;}).map(function(e){return e.responseStatus+' '+e.name.split('/').slice(-2).join('/');}).slice(0,15)
 });})()'''
print(ev(code))
