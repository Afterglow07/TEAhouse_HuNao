import json,subprocess,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe');SESSION='table-add-e43d142e5808'
def run(*a):
 r=subprocess.run([CLI,'--session',SESSION,*a],capture_output=True,text=True,encoding='utf-8')
 if r.returncode:raise RuntimeError(r.stderr or r.stdout)
 return r.stdout.strip()
def read(code):
 v=json.loads(run('eval',code));return json.loads(v)if isinstance(v,str)else v
def state():return read('JSON.stringify(teahouse.foodState)')
def stable(before,after):
 for old,new in zip(before['tableDishes'],after['tableDishes']):
  assert old==new,(old,new)
 assert after['tableCount']>=before['tableCount']
def open_cart():
 run('find','role','button','click','--name','看看点心车');run('wait','--fn','!document.getElementById("trolley-take").disabled');run('find','role','button','click','--name','打开笼盖')
 run('wait','--fn','teahouse.app.root.findByName("Trolley_stack_egg-tart").children.slice(-1)[0].children.find(e=>e.name==="Movable_bamboo_lid").getPosition().y<.4')
run('open','http://127.0.0.1:8124/output/steamer-runtime-v2/playcanvas-static/index.html?v=table-add-1');run('wait','--fn','window.teahouse && teahouse.foodState.ready');open_cart()
report={'trolley':[],'menu':[]}
names=['水晶虾饺','干蒸烧卖','蜜汁叉烧包','鲜虾肠粉','香煎萝卜糕','酥皮蛋挞'];short=['虾饺','烧卖','叉烧包','肠粉','萝卜糕','蛋挞']
for i in range(6):
 before=state();top=before['stacks'][i]['topId']
 run('find','role','button','click','--name',names[i]+' 余 6 笼');run('find','role','button','click','--name','取最上面一笼'+short[i]);run('wait','--fn','teahouse.foodState.servingTime===1')
 after=state();stable(before,after);assert after['tableCount']==i+1;new=after['tableDishes'][-1]
 assert new['id']==top and new['slot']==i%3 and new['level']==i//3
 if i>=3:assert abs(new['position'][1]-after['tableDishes'][i%3]['position'][1]-.094)<.0001
 report['trolley'].append({'count':i+1,'sameTopBasket':True,'priorDishesUnchanged':True,'slot':new['slot'],'level':new['level']})
 if i in [2,5]:run('screenshot',str(ROOT/('output/steamer-runtime-v2/qa-table-'+str(i+1)+'.png')))
 run('find','role','button','click','--name','继续取一笼')
before=state();run('find','role','button','click','--name','回到茶楼');stable(before,state());run('find','role','button','click','--name','切到菜单桌边');run('press','E')
for i in [0,1]:
 run('wait','--fn','Math.abs(TeaMenuBook.root.getLocalPosition().z+1)<.00001')
 x,y=[(485,333),(755,245)][i];before=state()
 run('mouse','move',str(x),str(y));run('mouse','down','left');run('mouse','up','left');run('find','role','button','click','--name','确认点单：'+short[i]+'一笼');run('wait','--fn','teahouse.foodState.orderArrived')
 after=state();stable(before,after);assert after['tableCount']==7+i;assert after['tableDishes'][-1]['source']=='menu'
 report['menu'].append({'count':7+i,'priorDishesUnchanged':True})
 run('find','role','button','click','--name','继续点餐')
# An unfinished menu delivery must not remove any completed dishes.
run('wait','--fn','Math.abs(TeaMenuBook.root.getLocalPosition().z+1)<.00001');before=state();run('mouse','move','485','333');run('mouse','down','left');run('mouse','up','left');run('find','role','button','click','--name','确认点单：虾饺一笼');run('press','Escape');after=state();assert after['tableDishes']==before['tableDishes']
report['cancelMenuKeepsEarlierDishes']=True
open_cart();before=state();count=before['counts'][0];run('find','role','button','click','--name','水晶虾饺 余 '+str(count)+' 笼');run('find','role','button','click','--name','取最上面一笼虾饺');run('press','Escape');after=state();assert after['tableDishes']==before['tableDishes'] and after['counts']==before['counts']
report['cancelTrolleyKeepsEarlierDishes']=True;report['finalTable']=after['tableDishes'];report['errors']=run('errors');assert not report['errors']
(ROOT/'output/steamer-runtime-v2/table-accumulation-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
