import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='splash-'+str(int(time.time()))
URL='https://hudao-teahouse.app.workbuddy.host/?sharecode=NA5EQIAXYU'
def run(*a,timeout=180):
    p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=timeout)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
def ev(c):
    rc,out,err=run('eval','-b',base64.b64encode(c.encode()).decode())
    return out if not rc else None
run('set','viewport','1280','800')
t0=time.time(); run('open',URL)
print('open 返回 %.1fs'%(time.time()-t0))
last=None; t_scene=None; t_splash_gone=None
while time.time()-t0<300:
    v=ev('''JSON.stringify({
      splash:!!document.getElementById("application-splash-wrapper"),
      splashBar:(document.getElementById("progress-bar")||{}).style?document.getElementById("progress-bar").style.width:null,
      teahouse:!!window.teahouse,
      food:!!(window.teahouse&&teahouse.foodState.ready),
      opening:!!document.getElementById("opening-enter")
    })''')
    if v:
        try: d=json.loads(json.loads(v))
        except Exception: d=None
        if d:
            if d!=last:
                print('%6.1fs  splash=%-5s bar=%-8s teahouse=%-5s food=%-5s opening=%s'%(
                    time.time()-t0,d['splash'],d['splashBar'],d['teahouse'],d['food'],d['opening']))
                last=d
            if t_scene is None and d['teahouse']: t_scene=time.time()-t0
            if t_splash_gone is None and not d['splash']: t_splash_gone=time.time()-t0
            if d['food'] and not d['splash']: break
    time.sleep(2)
print('\n场景就绪 %s / splash 消失 %s'%(
  '%.1fs'%t_scene if t_scene else 'N/A','%.1fs'%t_splash_gone if t_splash_gone else '未消失'))
