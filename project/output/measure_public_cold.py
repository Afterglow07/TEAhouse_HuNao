import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='cold-measure-'+str(int(time.time()))
URL='https://hudao-teahouse.app.workbuddy.host/?sharecode=NA5EQIAXYU'
def run(*a,timeout=120):
    p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=timeout)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
def ev(c):
    rc,out,err=run('eval','-b',base64.b64encode(c.encode()).decode())
    return out if not rc else None
def poll(cond,label,t0,limit=400):
    while time.time()-t0<limit:
        v=ev('!!('+cond+')')
        if v and 'true' in v: return time.time()-t0
        time.sleep(2)
    print('TIMEOUT waiting for',label); return None
run('set','viewport','1280','800')
t0=time.time(); run('open',URL,timeout=180)
t_scene=poll('window.teahouse','scene',t0)
print('公网冷缓存 · 场景就绪: %s'%('%.1fs'%t_scene if t_scene else 'timeout'))
print('场景就绪时点心尚未加载:', ev('window.teahouse? !teahouse.foodState.ready : null'))
t1=time.time()
t_food=poll('window.teahouse && teahouse.foodState.ready','food',t1)
print('点心加载完成: +%s'%('%.1fs'%t_food if t_food else 'timeout'))
print('12 款点心就绪:', ev('window.teahouse? teahouse.foodState.stacks.length : null'))
print('叫推车按钮可用:', ev('window.teahouse? !document.getElementById("cart-call").disabled : null'))
