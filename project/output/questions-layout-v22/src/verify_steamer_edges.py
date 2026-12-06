import json,subprocess,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe');SESSION='steamer-build-e43d142e5808'
def run(*a):
 r=subprocess.run([CLI,'--session',SESSION,*a],capture_output=True,text=True,encoding='utf-8')
 if r.returncode:raise RuntimeError(r.stderr or r.stdout)
 return r.stdout.strip()
def read(code):
 value=json.loads(run('eval',code));return json.loads(value)if isinstance(value,str)else value
def state():return read('JSON.stringify(teahouse.foodState)')
def open_covers():
 run('wait','--fn','!document.getElementById("trolley-take").disabled');run('find','role','button','click','--name','打开笼盖')
 run('wait','--fn','teahouse.app.root.findByName("Trolley_stack_egg-tart").children[5].children.find(e=>e.name==="Movable_bamboo_lid").getPosition().y<.4')
run('open','http://127.0.0.1:8124/output/steamer-runtime-v2/playcanvas-static/index.html?cart=1&v=materials-2')
run('wait','--fn','window.teahouse && teahouse.foodState.ready');open_covers()
before=state();run('find','role','button','click','--name','水晶虾饺 余 6 笼');run('find','role','button','click','--name','取最上面一笼虾饺');run('press','Escape');after=state()
assert after['counts']==before['counts'];assert after['stacks'][0]['topId']==before['stacks'][0]['topId'];assert not after['trolleyActive']
run('find','role','button','click','--name','看看点心车');open_covers()
for count in range(6,0,-1):
 run('find','role','button','click','--name','水晶虾饺 余 '+str(count)+' 笼');run('find','role','button','click','--name','取最上面一笼虾饺');run('wait','--fn','teahouse.foodState.servingTime===1')
 assert state()['counts'][0]==count-1
 run('find','role','button','click','--name','收拾桌面，再取一笼')
assert read('document.querySelector("#trolley-choices button[data-food=\\"0\\"]").disabled')
final=state();assert final['counts']==[0,6,6,6,6,6];assert final['stacks'][0]['topId']is None
errors=run('errors');assert not errors
report={'cancelDuringLiftRestoresSameBasket':True,'emptyStackDisablesSelection':True,'otherStacksUnchanged':True,'counts':final['counts'],'errors':errors}
(ROOT/'output/steamer-runtime-v2/edge-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
