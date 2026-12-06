import base64,subprocess,shutil,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
S='verify-fixes-20261206'
OUT=Path(r'D:/交大/传播 大一\知乎黑客松\output')
def run(*a):
 p=subprocess.run([CLI,'--session',S,*a],capture_output=True,text=True,encoding='utf-8',timeout=120)
 if p.returncode: raise RuntimeError((p.stderr or p.stdout)[:1200])
 return p.stdout.strip()
def ev(c): return run('eval','-b',base64.b64encode(c.encode()).decode())
run('set','viewport','1280','800')
run('open','http://127.0.0.1:8138/index.html')
run('wait','--fn','window.teahouse && teahouse.foodState.ready')
run('wait','--fn','document.getElementById("opening-enter") && !document.getElementById("opening-enter").disabled')
ev('document.getElementById("opening-enter").click()')
run('wait','--fn','document.getElementById("opening-skip") && !document.getElementById("opening-skip").disabled')
ev('document.getElementById("opening-skip").click()')
run('wait','--fn','window.TeaOpening && !TeaOpening.active')
ev('teahouse.teleport(1.50,-4.20,0,14)')
ev('teahouse.app.renderNextFrame=true')
run('screenshot',str(OUT/'fix-cabinet-near.png'))
print('done')
