import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='fs-bytes-'+str(int(time.time()))
URL='https://hudao-teahouse.app.workbuddy.host/?sharecode=NA5EQIAXYU'
def run(*a,timeout=180):
    p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=timeout)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
def ev(c):
    rc,out,err=run('eval','-b',base64.b64encode(c.encode()).decode())
    return out if not rc else None
def poll(cond,t0,limit=400):
    while time.time()-t0<limit:
        v=ev('!!('+cond+')')
        if v and 'true' in v: return time.time()-t0
        time.sleep(2)
    return None
run('set','viewport','1280','800')
t0=time.time(); run('open',URL)
t=poll('window.teahouse',t0)
print('场景就绪: %s'%('%.1fs'%t if t else 'timeout'))
code='''(function(){
 var rs=performance.getEntriesByType('resource');
 var tw=rs.filter(function(e){return /TwoCart/.test(e.name);});
 var sum=0; rs.forEach(function(e){sum+=(e.transferSize||e.encodedBodySize||0);});
 return JSON.stringify({resources:rs.length, twoCartRequests:tw.length, twoCartNames:tw.map(function(e){return e.name.split('/').pop();}), transferredMB:+(sum/1048576).toFixed(1), foodReady:!!(window.teahouse&&teahouse.foodState.ready)});
})()'''
print('首屏资源统计:', ev(code))
