import base64,json,subprocess,shutil,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='verify-public-20261206'
URL='http://127.0.0.1:8138/index.html'  # placeholder, replaced below
URL='https://hudao-teahouse.app.workbuddy.host/?sharecode=NA5EQIAXYU'
OUT=Path(r'D:/交大/传播 大一\知乎黑客松\output')
def run(*a):
 args=list(a)
 if args and args[0]=='wait': args[1:1]=['--timeout','180000']
 p=subprocess.run([CLI,'--session',S,*args],capture_output=True,text=True,encoding='utf-8',timeout=600)
 if p.returncode: raise RuntimeError((p.stderr or p.stdout)[:1500])
 return p.stdout.strip()
def ev(c): return run('eval','-b',base64.b64encode(c.encode()).decode())
def read(c):
 v=json.loads(ev('JSON.stringify('+c+')')); return json.loads(v) if isinstance(v,str) else v
def wait(c): return run('wait','--fn',c)
def click(n): return run('find','role','button','click','--name',n)
def check(n,c): print(('PASS' if c else 'FAIL'),n); assert c,n
run('set','viewport','1280','800'); run('open',URL)
wait('window.teahouse && teahouse.foodState.ready')
ev('localStorage.clear()')
wait('document.getElementById("opening-enter") && !document.getElementById("opening-enter").disabled')
ev('document.getElementById("opening-enter").click()')
wait('document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled')
ev('document.getElementById("opening-skip").click()')
wait('window.TeaOpening && !TeaOpening.active')
check('public-first-visit-no-dialog', read('!document.getElementById("record-choice").open'))
z=read('["back_wall_column.001","back_wall_column.002"].map(n=>{const e=teahouse.root.findByName(n);const p=e.getPosition();return +p.z.toFixed(2)})')
print('public column z =',z)
check('public-cabinet-columns-fixed', all(abs(v+6.65)<.02 for v in z))
seed={"version":1,"experienced":["menu"],"read":[],"saved":[],"questions":["公网验证问题"],"snapshots":[{"session":"pub-1","fact":"choice","title":"公网旧发现","text":"公网回看验证正文","scope":"验证","orders":""}]}
ev('localStorage.setItem("teahouse.menu-exploration.v1",'+json.dumps(json.dumps(seed,ensure_ascii=False))+')')
# re-open page fresh so record-choice re-evaluates on load
run('open',URL)
wait('window.teahouse && teahouse.foodState.ready')
wait('document.getElementById("opening-enter") && !document.getElementById("opening-enter").disabled')
ev('document.getElementById("opening-enter").click()')
wait('document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled')
ev('document.getElementById("opening-skip").click()')
wait('window.TeaOpening && !TeaOpening.active')
check('public-returning-dialog', read('document.getElementById("record-choice").open'))
click('保留记录，回看上次发现')
wait('!document.getElementById("explore-panel").hidden')
check('public-old-record-shown', read('document.getElementById("explore-copy").textContent.includes("公网旧发现") && document.getElementById("explore-copy").textContent.includes("公网回看验证正文")'))
ev('localStorage.removeItem("teahouse.menu-exploration.v1")')
run('screenshot',str(OUT/'public-fix-record.png'))
print('\nPUBLIC ALL CHECKS PASSED')
