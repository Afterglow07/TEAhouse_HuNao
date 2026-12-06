"""UI regression for the user's complete GLBs and physical stack inventory."""
import subprocess,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CLI=str(Path(shutil.which('agent-browser')).parent/'node_modules/agent-browser/bin/agent-browser-win32-x64.exe');SESSION=sys.argv[1] if len(sys.argv)>1 else 'steamer-local-e43d142e5808'
URL=sys.argv[2] if len(sys.argv)>2 else 'http://127.0.0.1:8124/playcanvas-shell/index.html?v=20261130-stacks-3'
def run(*args):
 r=subprocess.run([CLI,'--session',SESSION,*args],capture_output=True,text=True,encoding='utf-8')
 if r.returncode:raise RuntimeError(r.stderr or r.stdout)
 return r.stdout.strip()
def read(code):
 value=json.loads(run('eval',code));return json.loads(value)if isinstance(value,str)else value
def state():return read('JSON.stringify(teahouse.foodState)')
run('open',URL)
run('wait','--fn','teahouse.foodState.ready');run('find','role','button','click','--name','看看点心车')
run('wait','--fn','!document.getElementById("trolley-take").disabled');run('find','role','button','click','--name','打开笼盖')
report={'initial':state(),'takes':[],'menu':[],'engineVersion':read('JSON.stringify(pc.version)'),'url':URL}
report['allFoodTexturesBound']=read('TEA_FOODS.every(f=>!!teahouse.app.root.findByName("Trolley_stack_"+f.id).children[5].findByName("Full_detail").render.meshInstances[0].material.diffuseMap)');assert report['allFoodTexturesBound']
assert report['initial']['counts']==[6]*6
short=['虾饺','烧卖','叉烧包','肠粉','萝卜糕','蛋挞'];names=['水晶虾饺','干蒸烧卖','蜜汁叉烧包','鲜虾肠粉','香煎萝卜糕','酥皮蛋挞']
for index in [0,0,1,2,3,4,5]:
 before=state();count=before['counts'][index];oldtop=before['stacks'][index]['topId']
 run('find','role','button','click','--name',names[index]+' 余 '+str(count)+' 笼')
 run('find','role','button','click','--name','取最上面一笼'+short[index]);run('wait','--fn','teahouse.foodState.servingTime===1')
 after=state();assert after['counts'][index]==count-1
 assert after['servedTrolley']['id']==oldtop,'The same top entity must travel to the table'
 assert after['stacks'][index]['topId']!=oldtop and after['stacks'][index]['physical']
 assert all(after['counts'][i]==before['counts'][i]for i in range(6)if i!=index)
 assert abs(before['stacks'][index]['topPosition'][1]-after['stacks'][index]['topPosition'][1]-.094)<.0001
 report['takes'].append({'index':index,'before':count,'after':count-1,'sameEntity':True,'nextSteamerVisible':True})
 run('find','role','button','click','--name','收拾桌面，再取一笼')
run('find','role','button','click','--name','回到茶楼');report['afterReturn']=state()
assert report['afterReturn']['counts']==[4,5,5,5,5,5]
run('find','role','button','click','--name','切到菜单桌边');run('press','E')
for index in range(6):
 if index:run('find','role','button','click','--name','收拾桌面，再点别的')
 run('wait','--fn','Math.abs(TeaMenuBook.root.getLocalPosition().z+1)<.00001')
 if index>=3:
  run('find','role','button','click','--name','往后翻');run('wait','--fn','!TeaMenuBook.diagnostics.flipping && TeaMenuBook.diagnostics.spread===1')
 x,y=[(485,333),(755,245),(755,413)][index%3]
 run('mouse','move',str(x),str(y));run('mouse','down','left');run('mouse','up','left')
 assert read('TeaMenuBook.diagnostics.selected')==index
 run('find','role','button','click','--name','确认点单：'+short[index]+'一笼');run('wait','--fn','teahouse.foodState.orderArrived')
 assert state()['served']==[index];report['menu'].append({'index':index,'servedModelMatches':True})
report['errors']=run('errors');assert not report['errors']
(ROOT/('output/steamer-runtime-v2/native-build-verification.json'if len(sys.argv)>1 else 'output/steamer-runtime-v2/interaction-verification.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
