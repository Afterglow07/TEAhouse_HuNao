import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='verify-sharp'
OUT=Path(r'D:/交大/传播 大一\知乎黑客松\output')
def run(*a,timeout=240):
    p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=timeout)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
def ev(c):
    rc,out,err=run('eval','-b',base64.b64encode(c.encode()).decode())
    return out if not rc else ('ERR:'+err[:200])
def read(c):
    v=ev('JSON.stringify('+c+')')
    try: return json.loads(json.loads(v))
    except Exception: return v
def poll(cond,limit=120):
    t0=time.time()
    while time.time()-t0<limit:
        v=ev('!!('+cond+')')
        if v and 'true' in v: return True
        time.sleep(2)
    return False
# 等点心加载完，再走近推车看菜品
print('点心就绪:',poll('teahouse.foodState.ready',240))
ev('document.dispatchEvent(new CustomEvent("teahouse:trolley"))')
print('推车到达:',poll('teahouse.foodState.trolleyTime>=1',120))
time.sleep(1.5)
print('分辨率:',read('teahouse.performance.resolution'),'sharp=',read('teahouse.performance.sharp'))
run('screenshot',str(OUT/'sharp-dish.png'))
print('已保存 sharp-dish.png')
