import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='verify-first-visit'
URL='http://127.0.0.1:8142/index.html'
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
def load():
    run('open',URL); poll('window.teahouse'); finish_opening()
def dump():
    return read('''(function(){var o={};for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);o[k]=localStorage.getItem(k);}return o;})()''')

run('set','viewport','1280','800')

# 场景1：全新访客首次打开
ev('localStorage.clear()')
load()
check('S1 首次打开不弹窗', read('!document.getElementById("record-choice").open'))
check('S1 已写入访问标记', read('localStorage.getItem("teahouse.visited.v1")')=='1')

# 场景2：只玩过一次（打开面板 + 点一次单），未保存任何内容 → 再次打开不应弹窗
ev('document.dispatchEvent(new CustomEvent("teahouse:explore-open",{detail:{tab:"difference"}}))')
time.sleep(1)
ev('document.dispatchEvent(new CustomEvent("teahouse:dish-served",{detail:{mode:"menu",index:0,station:"menu"}}))')
time.sleep(1)
st=dump()
print('  自动写入的记录:', st.get('teahouse.menu-exploration.v1'))
check('S2 自动记录已产生', 'experienced' in st.get('teahouse.menu-exploration.v1',''))
check('S2 hasRecords 为 false', read('TeaRecordChoice.hasRecords()') is False)
load()
check('S2 再次打开不弹窗', read('!document.getElementById("record-choice").open'))

# 场景3：真正保存过内容 → 再次打开应弹窗
seed={"version":1,"experienced":["menu"],"read":["overview"],"saved":[],
      "questions":["上次记下的问题"],"snapshots":[{"session":"s1","fact":"choice","title":"先看见什么","text":"上次保存的发现正文","scope":"验证","orders":""}]}
ev('localStorage.setItem("teahouse.menu-exploration.v1",'+json.dumps(json.dumps(seed,ensure_ascii=False))+')')
check('S3 hasRecords 为 true', read('TeaRecordChoice.hasRecords()') is True)
load()
check('S3 有保存内容时弹窗', read('document.getElementById("record-choice").open'))
check('S3 标题', read('document.getElementById("record-choice-title").textContent')=='欢迎回到胡闹茶楼')
run('find','role','button','click','--name','保留记录，回看上次发现')
poll('!document.getElementById("explore-panel").hidden')
check('S3 回看显示旧记录', read('document.getElementById("explore-copy").textContent.includes("上次保存的发现正文")'))

# 场景4：读过点心卡（数组型记录）也应算有记录
ev('localStorage.clear()')
load()
ev('localStorage.setItem("teahouse.dish-reading.v1",JSON.stringify(["har-gow"]))')
check('S4 点心阅读记录算有记录', read('TeaRecordChoice.hasRecords()') is True)
load()
check('S4 再次打开弹窗', read('document.getElementById("record-choice").open'))

# 场景5：清空记录后不再弹窗
ev('localStorage.clear()')
load()
check('S5 清空后不弹窗', read('!document.getElementById("record-choice").open'))
print('\nALL CHECKS PASSED')
