import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='verify-lazy-food'
URL='http://127.0.0.1:8139/index.html'
OUT=Path(r'D:/交大/传播 大一\知乎黑客松\output')
def run(*a):
    args=list(a)
    if args and args[0]=='wait': args[1:1]=['--timeout','180000']
    p=subprocess.run([CLI,'--session',S,*args],capture_output=True,text=True,encoding='utf-8',timeout=400)
    if p.returncode: raise RuntimeError((p.stderr or p.stdout)[:1500])
    return p.stdout.strip()
def ev(c): return run('eval','-b',base64.b64encode(c.encode()).decode())
def read(c):
    v=json.loads(ev('JSON.stringify('+c+')')); return json.loads(v) if isinstance(v,str) else v
def wait(c): return run('wait','--fn',c)
def click(n): return run('find','role','button','click','--name',n)
def check(n,c): print(('PASS' if c else 'FAIL'),n); assert c,n

run('set','viewport','1280','800')
t0=time.time()
run('open',URL)
wait('!!window.teahouse')          # scene ready (food not yet loaded)
t_scene=time.time()-t0
print('场景就绪 %.1fs'%t_scene)
check('scene-ready-before-food', read('!!window.teahouse && !teahouse.foodState.ready'))
check('food-not-loaded-yet', read('!teahouse.foodState.ready'))
check('cart-call-disabled', read('document.getElementById("cart-call").disabled') is True)
# ordering before food ready must be blocked gracefully, not crash
ev('document.dispatchEvent(new CustomEvent("teahouse:trolley"))')
check('trolley-blocked-gracefully', read('!teahouse.foodState.trolleyActive'))

# now wait for food to finish loading
t1=time.time()
wait('teahouse.foodState.ready')
print('点心加载完成 +%.1fs'%(time.time()-t1))
check('food-loaded', read('teahouse.foodState.ready'))
check('cart-call-enabled', read('document.getElementById("cart-call").disabled') is False)
check('stacks-12', len(read('teahouse.foodState.stacks'))==12)
check('cart-call-btn', read('document.getElementById("cart-call").disabled') is False)

# opening then real trolley run
wait('document.getElementById("opening-enter") && !document.getElementById("opening-enter").disabled')
ev('document.getElementById("opening-enter").click()')
wait('document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled')
ev('document.getElementById("opening-skip").click()')
wait('window.TeaOpening && !TeaOpening.active')
ev('document.dispatchEvent(new CustomEvent("teahouse:trolley"))')
wait('teahouse.foodState.trolleyActive')
check('trolley-works', read('teahouse.foodState.trolleyActive'))
wait('teahouse.foodState.trolleyTime>=1')
check('trolley-arrived', read('teahouse.foodState.trolleyTime')>=1)
run('screenshot',str(OUT/'lazy-food-trolley.png'))
print('\nALL CHECKS PASSED')
