"""Browser integration checks for the menu exploration and the existing served baskets."""
import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/menu-exploration-v1/qa'
CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe')
SESSION='menu-verify-e43d142e5808'
URL=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8125/playcanvas-shell/index.html?v=explore-1'
LABEL=sys.argv[2] if len(sys.argv)>2 else 'shell'
report={'url':URL,'checks':[]}

def run(*args):
    p=subprocess.run([CLI,'--session',SESSION,*args],capture_output=True,text=True,encoding='utf-8',timeout=50)
    if p.returncode:raise RuntimeError(p.stderr or p.stdout)
    return p.stdout.strip()

def read(code):
    text=run('eval','-b',base64.b64encode(('JSON.stringify('+code+')').encode()).decode())
    value=json.loads(text)
    return json.loads(value) if isinstance(value,str) else value

def ev(code):return run('eval','-b',base64.b64encode(code.encode()).decode())
def wait(code):return run('wait','--fn',code)
def click(name):return run('find','role','button','click','--name',name)
def check(name,condition):
    assert condition,name
    report['checks'].append(name)
def table():return read('teahouse.foodState.tableDishes')
def shot(name):run('screenshot',str(OUT/(LABEL+'-'+name+'.png')))
def open_cart():
    click('看看点心车');wait('!document.getElementById("trolley-take").disabled');click('打开笼盖')
    wait('teahouse.app.root.findByName("Trolley_stack_egg-tart").children.slice(-1)[0].children.find(e=>e.name==="Movable_bamboo_lid").getPosition().y<.4')
def take(index=0):
    names=['水晶虾饺','干蒸烧卖','蜜汁叉烧包','鲜虾肠粉','香煎萝卜糕','酥皮蛋挞']
    short=['虾饺','烧卖','叉烧包','肠粉','萝卜糕','蛋挞']
    count=read('teahouse.foodState.counts')[index]
    click(names[index]+' 余 '+str(count)+' 笼');click('取最上面一笼'+short[index]);wait('teahouse.foodState.servingTime===1')

try:
    run('set','viewport','1280','800');run('open',URL)
    wait('window.teahouse && teahouse.foodState.ready && window.TeaExploration')
    ev('localStorage.removeItem("teahouse.menu-exploration.v1");location.reload()')
    wait('window.teahouse && teahouse.foodState.ready && window.TeaExploration')
    click('对照两种点法')
    check('comparison-images-loaded',read('Array.from(document.querySelectorAll(".explore-stage img")).every(i=>i.complete&&i.naturalWidth>0)'))
    check('dialog-focus-and-background-inert',read('document.activeElement.id==="explore-close"&&document.getElementById("hud").inert'))
    run('focus','#explore-slider');run('press','End')
    check('slider-keyboard-end',read('document.getElementById("explore-slider").value')=='100')
    run('press','Home');check('slider-keyboard-home',read('document.getElementById("explore-slider").value')=='0')
    bounds=read('(function(){var r=document.getElementById("explore-slider").getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height};})()')
    x0=int(bounds['x']+bounds['w']*.1);x1=int(bounds['x']+bounds['w']*.8);y=int(bounds['y']+bounds['h']*.5)
    run('mouse','move',str(x0),str(y));run('mouse','down','left');run('mouse','move',str(x1),str(y));run('mouse','up','left')
    check('slider-real-pointer-drag',int(read('document.getElementById("explore-slider").value'))>65)
    click('记下这条发现');check('save-observation',read('TeaExploration.state.saved')==['choice'])
    run('find','label','你还想知道什么？','fill','推车点心什么时候开始流行？');click('记下问题')
    check('pending-question-saved',len(read('TeaExploration.state.questions'))==1)
    run('find','role','tab','click','--name','历史与文化')
    check('background-and-zhihu-gaps-visible',read('document.getElementById("explore-copy").textContent.includes("知乎经历 · 材料待补")'))
    run('press','ArrowRight');check('tabs-keyboard-navigation',read('document.activeElement.id')=='explore-tab-sources')
    check('source-is-primary-and-scoped',read('document.querySelector("#explore-copy a").href.includes("discoverhongkong.com")&&document.getElementById("explore-copy").textContent.includes("不支持起源")'))
    run('find','role','tab','click','--name','眼前差异');shot('comparison')
    click('回场景试菜单点单');wait('window.TeaMenuBook && Math.abs(TeaMenuBook.root.getLocalPosition().z+1)<.00001')
    run('mouse','move','480','450');run('mouse','down','left');run('mouse','up','left')
    wait('document.getElementById("book-order").textContent.includes("确认点单")')
    click('确认点单：虾饺一笼');wait('teahouse.foodState.orderArrived')
    before=table();check('menu-delivered-once',len(before)==1)
    click('对照刚才的点法');check('comparison-keeps-menu-dish',table()==before)
    check('menu-experience-recorded','menu' in read('TeaExploration.state.experienced'))
    click('回场景试推车取点');wait('!document.getElementById("trolley-take").disabled');click('打开笼盖')
    wait('teahouse.app.root.findByName("Trolley_stack_egg-tart").children.slice(-1)[0].children.find(e=>e.name==="Movable_bamboo_lid").getPosition().y<.4')
    top=read('teahouse.foodState.stacks[0].topId');take()
    after=table();check('same-basket-taken-and-previous-dish-kept',len(after)==2 and after[0]==before[0] and after[1]['id']==top)
    click('对照刚才的点法');check('comparison-keeps-trolley-dish',table()==after)
    check('both-experiences-recorded',sorted(read('TeaExploration.state.experienced'))==['menu','trolley'])
    click('怎样上桌');click('记下这条发现');click('能否并存');click('记下这条发现')
    run('find','role','tab','click','--name','我的发现')
    check('notebook-reopens-saved-findings',read('document.querySelectorAll("#explore-saved-list li").length')==3)
    click('查看可复制记录')
    exported_text=read('document.getElementById("explore-record").value')
    check('copyable-record-with-sources-and-pending-question','discoverhongkong.com' in exported_text and '推车点心什么时候开始流行？' in exported_text and '你先看见了什么？' in exported_text)
    (OUT/(LABEL+'-export.md')).write_text(exported_text,encoding='utf-8')
    check('record-selected-for-copy',read('(function(){var t=document.getElementById("explore-record");return document.activeElement===t&&t.selectionStart===0&&t.selectionEnd===t.value.length;})()'))
    shot('notebook')
    run('press','Escape');check('escape-restores-scene',read('!TeaExploration.active&&!document.getElementById("hud").inert'))
    # Continue serving to exercise the table's existing stacking after exploration.
    for index in [1,2,3,4]:
        open_cart();prior=table();take(index);current=table()
        check('stacking-preserves-existing-'+str(len(current)),current[:-1]==prior)
        click('回到茶楼')
    dishes=table();check('six-dishes-three-stacked',len(dishes)==6 and [d['level'] for d in dishes]==[0,0,0,1,1,1])
    open_cart();before=table();counts=read('teahouse.foodState.counts');take_count=counts[0]
    click('水晶虾饺 余 '+str(take_count)+' 笼');click('取最上面一笼虾饺');run('press','Escape')
    check('cancel-returns-basket-keeps-all-dishes',table()==before and read('teahouse.foodState.counts')==counts)
    run('reload');wait('window.teahouse && teahouse.foodState.ready');click('我的发现 · 3')
    check('reload-restores-notebook',len(read('TeaExploration.state.saved'))==3 and len(read('TeaExploration.state.questions'))==1)
    run('find','role','tab','click','--name','眼前差异')
    run('set','viewport','390','844')
    check('mobile-no-horizontal-overflow',read('document.getElementById("explore-panel").scrollWidth<=document.getElementById("explore-panel").clientWidth && document.querySelector(".explore-body").scrollWidth<=document.querySelector(".explore-body").clientWidth'))
    shot('mobile-comparison')
    run('find','role','tab','click','--name','历史与文化')
    ev('document.getElementById("explore-copy").scrollIntoView({block:"start"})')
    shot('mobile-background')
    ev('void Object.defineProperty(Storage.prototype,"setItem",{configurable:true,value:function(){throw new Error("QA storage unavailable");}})')
    run('find','label','你还想知道什么？','fill','资料不足时这个问题先留待核实');click('记下问题')
    check('storage-failure-is-visible-and-nonblocking',read('document.getElementById("explore-summary").textContent.includes("未能保存")&&TeaExploration.active'))
    run('press','Escape');check('mobile-return-works',read('!TeaExploration.active'))
    report['errors']=run('errors');check('no-browser-script-errors',not report['errors'])
    report['status']='passed'
except Exception as exc:
    report['status']='failed';report['failure']=str(exc)
    try:report['snapshot']=run('snapshot','-i');shot('failure')
    except Exception:pass
    raise
finally:
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/(LABEL+'-verification.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
