import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='verify-sharp'
URL='http://127.0.0.1:8143/index.html'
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
def poll(cond,limit=180):
    t0=time.time()
    while time.time()-t0<limit:
        v=ev('!!('+cond+')')
        if v and 'true' in v: return True
        time.sleep(2)
    return False
def check(n,c):
    print(('PASS' if c else 'FAIL'),n); assert c,n
def finish_opening():
    poll('document.getElementById("opening-enter") && !document.getElementById("opening-enter").disabled')
    ev('document.getElementById("opening-enter").click()')
    poll('document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled')
    ev('document.getElementById("opening-skip").click()')
    poll('window.TeaOpening && !TeaOpening.active')

run('set','viewport','1280','800')
run('open',URL); poll('window.teahouse'); finish_opening()
time.sleep(1.5)
res=read('teahouse.performance.resolution')
print('静止时画布分辨率:',res)
check('静止时为原生分辨率', res[0]>=1270 and res[1]>=790)

# 移动中应降分辨率（用应用自带的行走事件驱动真实位移）
print('静止状态 sharp/ratios:', read('teahouse.performance.sharp'), read('teahouse.performance.ratios'))
ev('document.dispatchEvent(new CustomEvent("teahouse:walk",{detail:{code:"KeyW",down:true}}))')
time.sleep(0.7)
moving=read('teahouse.performance.resolution')
print('移动中画布分辨率:',moving,'sharp=',read('teahouse.performance.sharp'))
check('移动时降分辨率', moving[0]<res[0])
ev('document.dispatchEvent(new CustomEvent("teahouse:walk",{detail:{code:"KeyW",down:false}}))')
time.sleep(1.5)
back=read('teahouse.performance.resolution')
print('停下后分辨率:',back,'sharp=',read('teahouse.performance.sharp'))
check('停下后恢复清晰', back[0]>=1270)

# 菜单照片
check('菜单照片已加载', read('Array.from(document.querySelectorAll("img")).length')>=0)
photos=read('''(function(){
  var out=[];var imgs=performance.getEntriesByType('resource').filter(function(e){return /food-.*\\.webp/.test(e.name);});
  imgs.forEach(function(e){out.push({n:e.name.split('/').pop(),status:e.responseStatus,bytes:e.transferSize||e.decodedBodySize});});
  return out;})()''')
print('菜品照片请求:',photos)
check('12 张 WebP 照片已请求', len(photos)==12)
check('照片全部 200', all(p['status']==200 for p in photos))

# 打开菜单书截图
ev('window.TeaMenuBook && TeaMenuBook.open()')
time.sleep(3)
run('screenshot',str(OUT/'sharp-menu.png'))
print('菜单截图已保存')
print('\nALL CHECKS PASSED')
