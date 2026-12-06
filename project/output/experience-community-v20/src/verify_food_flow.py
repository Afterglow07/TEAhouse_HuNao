"""Regression: real mouse selection on both book spreads, then six matching deliveries."""
import subprocess,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
SESSION='multi-food-e43d142e5808'
def run(*args):
    result=subprocess.run([CLI,'--session',SESSION,*args],capture_output=True,text=True,encoding='utf-8')
    if result.returncode:raise RuntimeError(result.stderr or result.stdout)
    return result.stdout.strip()
def read(expression):
    value=json.loads(run('eval',expression))
    return json.loads(value)if isinstance(value,str)else value
run('press','Escape')
run('find','role','button','click','--name','切到菜单桌边')
run('press','E')
results=[]
names=['虾饺一笼','烧卖一笼','叉烧包一笼','肠粉一碟','萝卜糕一碟','蛋挞一碟']
for index,name in enumerate(names):
    if index:run('find','role','button','click','--name','收拾桌面，再点别的')
    run('wait','--fn','Math.abs(TeaMenuBook.root.getLocalPosition().z+1)<0.00001')
    if index>=3:
        run('find','role','button','click','--name','往后翻')
        run('wait','--fn','TeaMenuBook.diagnostics.spread===1 && !TeaMenuBook.diagnostics.flipping')
    x,y=[(485,333),(755,245),(755,413)][index%3]
    run('mouse','move',str(x),str(y));run('mouse','down','left');run('mouse','up','left')
    selected=read('JSON.stringify(TeaMenuBook.diagnostics.selected)')
    assert selected==index,(index,selected)
    run('find','role','button','click','--name','确认点单：'+name)
    run('wait','--fn','teahouse.foodState.orderArrived')
    state=read('JSON.stringify(teahouse.foodState)')
    assert state['lastOrderIndex']==index and state['served']==[index],state
    results.append({'index':index,'selection':name,'served':state['served']})
report={'sixMenuChoices':results,'browserErrors':run('errors'),'scope':'Real desktop mouse/book/confirm/delivery; food geometry remains temporary image surfaces.'}
(ROOT/'output/hi3d-parts-v1/food-flow-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
