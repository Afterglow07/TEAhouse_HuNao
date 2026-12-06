import base64,json,subprocess,shutil,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='verify-fixes-20261206'
URL='http://127.0.0.1:8138/index.html'
OUT=Path(r'D:/交大/传播 大一\知乎黑客松\output')
def run(*a):
 p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=120)
 if p.returncode: raise RuntimeError((p.stderr or p.stdout)[:1500])
 return p.stdout.strip()
def ev(code): return run('eval','-b',base64.b64encode(code.encode()).decode())
def read(code):
 v=json.loads(ev('JSON.stringify('+code+')'))
 return json.loads(v) if isinstance(v,str) else v
def wait(code): return run('wait','--fn',code)
def click(name): return run('find','role','button','click','--name',name)
def check(n,c): print(('PASS' if c else 'FAIL'),n); assert c,n
def finish_opening():
 wait('document.getElementById("opening-enter") && !document.getElementById("opening-enter").disabled')
 ev('document.getElementById("opening-enter").click()')
 wait('document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled')
 ev('document.getElementById("opening-skip").click()')
 wait('window.TeaOpening && !TeaOpening.active')
def reload_clean():
 ev('localStorage.clear();location.reload()')
 wait('window.teahouse && teahouse.foodState.ready')
 finish_opening()

run('set','viewport','1280','800')
run('open',URL)
wait('window.teahouse && teahouse.foodState.ready')
reload_clean()
check('first-visit-no-dialog', read('!document.getElementById("record-choice").open'))
zpos=read('["back_wall_column.001","back_wall_column.002"].map(n=>{const e=teahouse.root.findByName(n);const p=e.getPosition();return +p.z.toFixed(2)})')
print('column z =',zpos)
check('cabinet-columns-moved-back', all(abs(z+6.65)<.02 for z in zpos))
run('screenshot',str(OUT/'fix-cabinet-column.png'))

seed={"version":1,"experienced":["menu"],"read":["choice"],"saved":["choice"],"questions":["上次记下的问题：推车点心从什么时候开始？"],"snapshots":[{"session":"prev-session-1","fact":"choice","title":"先看见什么（上次）","text":"上次保存的发现正文，用来验证回看是否一致。","scope":"验证用记录","orders":"上次点过水晶虾饺"}]}
ev('localStorage.setItem("teahouse.menu-exploration.v1",'+json.dumps(json.dumps(seed,ensure_ascii=False))+');location.reload()')
wait('window.teahouse && teahouse.foodState.ready')
finish_opening()
check('returning-dialog-open', read('document.getElementById("record-choice").open'))
check('dialog-title', read('document.getElementById("record-choice-title").textContent')=='欢迎回到胡闹茶楼')
check('keep-button-label', read('document.getElementById("records-continue").textContent')=='保留记录，回看上次发现')
click('保留记录，回看上次发现')
wait('!document.getElementById("explore-panel").hidden')
check('notebook-panel-open', read('!document.getElementById("explore-panel").hidden'))
check('notebook-tab-selected', read('document.getElementById("explore-tab-notebook").getAttribute("aria-selected")')=='true')
check('old-record-restored', read('document.getElementById("explore-copy").textContent.includes("先看见什么（上次）") && document.getElementById("explore-copy").textContent.includes("上次保存的发现正文")'))
check('old-question-restored', read('document.getElementById("explore-copy").textContent.includes("上次记下的问题")'))
check('record-choice-closed', read('!document.getElementById("record-choice").open'))
check('localstorage-kept', read('JSON.parse(localStorage.getItem("teahouse.menu-exploration.v1")).snapshots.length')==1)
run('screenshot',str(OUT/'fix-record-review.png'))

reload_clean()
check('cleared-then-no-dialog', read('!document.getElementById("record-choice").open'))
print('\nALL CHECKS PASSED')
