import base64,json,subprocess,shutil,sys,time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='pub-e2e-'+str(int(time.time()))
URL='https://hudao-teahouse.app.workbuddy.host/?sharecode=NA5EQIAXYU'
OUT=Path(r'D:/交大/传播 大一\知乎黑客松\output')
def run(*a,timeout=240):
    p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=timeout)
    return p.returncode,p.stdout.strip(),p.stderr.strip()
def ev(c):
    rc,out,err=run('eval','-b',base64.b64encode(c.encode()).decode())
    return out if not rc else ('ERR:'+err[:300])
def poll(cond,t0,limit=240):
    while time.time()-t0<limit:
        v=ev('!!('+cond+')')
        if v and 'true' in v: return True
        time.sleep(3)
    return False
def check(n,c):
    print(('PASS' if c else 'FAIL'),n); assert c,n
run('set','viewport','1280','800')
t0=time.time(); run('open',URL)
check('scene-ready', poll('window.teahouse',t0))
print('用时 %.1fs'%(time.time()-t0))
check('splash-removed', ev('!document.getElementById("application-splash-wrapper")')=='true')
check('helper-function', ev('typeof window.TeaSourceLabels')=='"function"')
labels=json.loads(json.loads(ev('JSON.stringify(window.TeaSourceLabels(TEA_DECOR_CONTENT.fan.sources).map(function(s){return s.label;}))')))
print('fan labels:',labels)
check('fan-distinct', len(labels)==2 and labels[0]!=labels[1] and all('·' in l for l in labels))
hg=json.loads(json.loads(ev('JSON.stringify(window.TeaSourceLabels(TEA_DECOR_CONTENT["dish-har-gow"].sources).map(function(s){return s.label;}))')))
print('har-gow labels:',hg)
check('har-gow-distinct', len(hg)==2 and hg[0]!=hg[1])
# 实际打开吊扇面板读渲染文案
ev('document.getElementById("opening-enter").click()')
ok=poll('document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled',time.time(),120)
if ok:
    ev('document.getElementById("opening-skip").click()')
    poll('window.TeaOpening && !TeaOpening.active',time.time(),60)
ev('window.TeaDecorKnowledge.open("fan")')
poll('!document.getElementById("decor-reading").hidden',time.time(),30)
links=json.loads(json.loads(ev('JSON.stringify(Array.from(document.querySelectorAll("#decor-reading-body a")).map(function(a){return a.textContent;}))')))
print('渲染链接:',links)
check('render-distinct', len(links)==2 and links[0]!=links[1])
run('screenshot',str(OUT/'public-fix-source-links.png'))
print('\nPUBLIC ALL CHECKS PASSED')
