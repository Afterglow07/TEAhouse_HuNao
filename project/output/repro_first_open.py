import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='repro-'+str(int(time.time()))
URL='https://hudao-teahouse.app.workbuddy.host/?sharecode=NA5EQIAXYU'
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
def poll(cond,t0,limit=240):
    while time.time()-t0<limit:
        v=ev('!!('+cond+')')
        if v and 'true' in v: return True
        time.sleep(3)
    return False
def finish_opening():
    poll('document.getElementById("opening-enter") && !document.getElementById("opening-enter").disabled',time.time(),120)
    ev('document.getElementById("opening-enter").click()')
    poll('document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled',time.time(),120)
    ev('document.getElementById("opening-skip").click()')
    poll('window.TeaOpening && !TeaOpening.active',time.time(),60)
def dump():
    return read('''(function(){var o={};for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);o[k]=localStorage.getItem(k);}return o;})()''')

run('set','viewport','1280','800')
run('open',URL)
print('场景就绪:',poll('window.teahouse',time.time()))
ev('localStorage.clear()')
run('open',URL)                       # 全新访客：第二次打开但存储为空 = 等价首次
print('场景就绪:',poll('window.teahouse',time.time()))
finish_opening()
print('\n[1] 首次打开后弹窗:', read('document.getElementById("record-choice")?.open'))
print('[1] localStorage:', json.dumps(dump(),ensure_ascii=False)[:400])

# 新用户最常见的两个动作：打开"我的发现"面板 + 点一次单（触发 dish-served）
ev('document.dispatchEvent(new CustomEvent("teahouse:explore-open",{detail:{tab:"difference"}}))')
time.sleep(1)
ev('document.dispatchEvent(new CustomEvent("teahouse:dish-served",{detail:{mode:"menu",index:0,station:"menu"}}))')
time.sleep(1)
print('\n[2] 只打开面板+点一次单后 localStorage:', json.dumps(dump(),ensure_ascii=False)[:600])

run('open',URL)                       # 用户再次打开链接
print('\n场景就绪:',poll('window.teahouse',time.time()))
finish_opening()
print('[3] 再次打开后弹窗:', read('document.getElementById("record-choice")?.open'))
print('[3] 弹窗标题:', read('document.getElementById("record-choice-title")?.textContent'))
print('[3] hasRecords:', read('window.TeaRecordChoice && TeaRecordChoice.hasRecords()'))
