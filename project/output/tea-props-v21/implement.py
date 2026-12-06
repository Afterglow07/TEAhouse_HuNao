from pathlib import Path
import json
O=Path(__file__).resolve().parent;S=O/'src'
p=S/'decor-content.js';txt=p.read_text(encoding='utf-8');head=txt.index('{');d,end=json.JSONDecoder().raw_decode(txt[head:])
def item(id,name,question,summary,sources,scope):return dict(id=id,name=name,question=question,intro=summary[0],detail='',summary=summary,sources=[dict(title=t,url=u,author=a,evidence='2026-12-05知乎官方CLI搜索内容摘录') for t,u,a in sources],scope=scope,summaryBasis='按本轮已读知乎检索摘录概括；不是完整原文或模型实物考证。')
d['teapot']=item('teapot','青花瓷茶壶','茶壶空了，为什么不用大声喊伙计？',['在广东饮茶的习惯中，把壶盖揭起、斜架在壶口旁，可以向伙计表示需要续水。这个动作让一桌人的聊天不必被叫喊打断。','知乎答主雅利安也介绍了“揭盖续水”。相关起源故事属于民间传说，这里不把它当作确定的历史。'],[('在佛山，为什么茶壶没水了会把盖子拿起来放旁边？','https://www.zhihu.com/question/449964912/answer/1789074580','雅利安'),('饮茶礼俗','https://zhuanlan.zhihu.com/p/439109854','无尽意')],'介绍饮茶习惯，具体服务方式因店而异；当前模型用于观察阅读，尚无揭盖续水操作。')
d['teacup']=item('teacup','青花茶盅·盖碗','盖、碗、托，为什么要分成三件？',['眼前这套器具有盖、碗和托碟，按造型也可以称为盖碗。碗盖可以拨开茶叶，托碟方便端持，减少手直接接触热碗。','知乎文章介绍，盖碗既可直接饮茶，也可用于冲泡。不同饮茶语境里的称呼并不完全一致：“茶盅”有时也指分茶用的公道杯，不能只凭名称判断器形。'],[('关于功夫茶具，这可能是最全的讲解','https://zhuanlan.zhihu.com/p/542695861','巳和堂'),('茶器知识｜走进茶文化的器皿世界','https://zhuanlan.zhihu.com/p/19101379927','酸奶')],'来源讲茶器用途，不据此认定所有广式茶楼都采用这套器具。')
d['canister']=item('canister','青花茶叶罐','好看的茶罐，就一定能把茶存好吗？',['茶叶罐把茶叶分装收纳，让茶柜的取用更有秩序。但瓷罐有盖，并不等于长期存茶一定密封。','小陈茶事讨论白茶存放时提醒注意盖口缝隙，以及避光、防潮、防异味。漂亮的外观与实际保存效果，是两件需要分别考虑的事。'],[('景德镇定制的茶缸，用来存茶，会比三层包装法更好吗？','https://zhuanlan.zhihu.com/p/1929857583079985899','小陈茶事')],'摘录为作者对白茶存放的观点，不推广为所有茶类的统一储存规范，也不声称模型有真实密封结构。')
d['bonsai']=item('bonsai','榕树造型盆景','小小一盆树，怎样长出老树的姿态？',['盆景把树干、枝条、树冠与盆器组织成一处小景。眼前模型以弯曲树干和疏密叶丛形成层次，给茶楼的木色与瓷器之间添一点绿意。','知乎文章介绍岭南盆景的“截干蓄枝”：按树形选择保留与截短的枝干，让新枝逐步生长形成造型。这需要顺着材料的特点处理，而不是把所有树修成同一种形状。'],[('鬼斧神工赏盆景｜“截干蓄枝法”的制作方法','https://zhuanlan.zhihu.com/p/2005584752292419109','花木君')],'解释盆景造型方法，不凭模型断定具体植物品种、树龄或每家老茶楼的陈设。')
p.write_text(txt[:head]+json.dumps(d,ensure_ascii=False,indent=2)+txt[head+end:],encoding='utf-8')
p=S/'decor-assets.js';js=p.read_text(encoding='utf-8')
js=js.replace("['relief',1]]","['relief',1],['teapot',6],['teacup',12],['canister',5],['bonsai',2]]")
js=js.replace("var key='../output/decor-exploration-v9/models/'+d[0]+'.glb'","var key=(['teapot','teacup','canister','bonsai'].indexOf(d[0])>=0?'../output/tea-props-v21/models/':'../output/decor-exploration-v9/models/')+d[0]+'.glb'")
js=js.replace('fan_|plant_back_right)', 'fan_|plant_|teapot_|tea_cup_|tea_liquor_|tea_tray_)')
insertion='''
 // All copies share their source meshes and textures; never clone GPU geometry.
 var newProps=[];
 function prop(id,x,y,z,angle,scale){var e=add(id,x,y,z,angle);if(scale)e.setLocalScale(scale,scale,scale);newProps.push(items[items.length-1]);return e;}
 [[.24,.45],[3.40,.45],[.24,-2.25],[3.40,-2.25],[.24,-5],[3.40,-5]].forEach(function(t,n){
   var y=layout.tableTopY+.003;
   prop('teapot',t[0]-.11,y,t[1]-.30,0,1);
   prop('teacup',t[0]+.14,y,t[1]-.29,-12,.82);
   prop('teacup',t[0]+.27,y,t[1]-.29,8,.82);
 });
 // Shelf heights are checked against the actual cabinet mesh by the QA script.
 [[1.03,1.10,1],[1.48,1.10,.90],[2.38,1.10,1.05],[1.13,1.46,.88],[2.24,1.82,1]].forEach(function(p){prop('canister',p[0],p[1],-6.18,0,p[2]);});
 var standMat=new pc.StandardMaterial();standMat.diffuse.set(.22,.12,.065);standMat.shininess=10;standMat.update();
 [[4.48,1.47],[-.90,-5.90]].forEach(function(p){
   var e=new pc.Entity('Bonsai_low_wood_stand');e.addComponent('render',{type:'box',material:standMat,castShadows:false});root.addChild(e);e.setLocalScale(.47,.32,.39);e.setPosition(p[0],.16,p[1]);
   prop('bonsai',p[0],.32,p[1],0,1);
 });
'''
js=js.replace(" add('cabinet',1.75,0,-6.27,0);"," add('cabinet',1.75,0,-6.27,0);"+insertion)
# One hint per new category; all physical copies remain clickable.
js=js.replace("function register(item){if(","function register(item){if(['teapot','teacup','canister','bonsai'].indexOf(item.id)>=0&&newProps.find(function(p){return p.id===item.id;})!==item)return;if(!item.meshes.length)return;if(")
# Cache blockers once for both click picking and markers; do not traverse the scene per click.
old="var blocked=false;walk(scene,function(e){if(blocked||!e.enabled||!e.render||best.item.meshes.some(function(m){return e.render.meshInstances.indexOf(m)>=0;}))return;if(!/wall|column|ceiling|table_set|chair/.test(e.name))return;e.render.meshInstances.forEach(function(mi){if(mi.aabb.intersectsRay(ray,hit)&&o.distance(hit)+.08<best.distance)blocked=true;});});"
new="var blocked=false;for(var bi=0;bi<blockers.length&&!blocked;bi++){var bm=blockers[bi];if(best.item.meshes.indexOf(bm)<0&&bm.aabb.intersectsRay(ray,hit)&&o.distance(hit)+.08<best.distance)blocked=true;}"
assert old in js;js=js.replace(old,new)
# Hint projection keeps the camera's render cadence, while unchanged views skip work.
js=js.replace("var point=new pc.Vec3();","var point=new pc.Vec3(),lastMarkerView='',markerDirty=true;\n ['teahouse:decor-open','teahouse:decor-close','teahouse:explore-open','teahouse:explore-close','teahouse:dish-served'].forEach(function(n){document.addEventListener(n,function(){markerDirty=true;});});")
js=js.replace("var occupied=[];items.forEach", "var viewKey=[show,rect.width,rect.height,origin.x,origin.y,origin.z,camera.forward.x,camera.forward.y,camera.forward.z,items.length].join(',');if(!markerDirty&&viewKey===lastMarkerView)return;markerDirty=false;lastMarkerView=viewKey;\n  var occupied=[];items.forEach")
js=js.replace("diagnostics:function(){return items.map", "newProps:newProps,diagnostics:function(){return items.map")
p.write_text(js,encoding='utf-8')
# Keep old static batching and add only one final rebuilt batch after removing old props.
p=S/'viewer.js';js=p.read_text(encoding='utf-8');js=js.replace('keys.KeyW||keys.KeyS||keys.KeyA||keys.KeyD){movementFrames','keys.KeyW||keys.KeyS||keys.KeyA||keys.KeyD||keys.ArrowUp||keys.ArrowDown||keys.ArrowLeft||keys.ArrowRight){movementFrames')
p.write_text(js,encoding='utf-8')
p=O/'build_native.py';js=p.read_text(encoding='utf-8').replace('(OUT/"model-inventory.json")','(OUT/"decor-model-inventory.json")')
at='# Independently decoded new containers'
addition='''# Four optimized user props, embedded PBR textures are decoded by standalone runtime containers.
for i,item in enumerate(json.loads((OUT/"model-inventory.json").read_text(encoding="utf-8"))):
 aid=9400000+i;dest=BUILD/"tea-props"/item["file"];dest.parent.mkdir(exist_ok=True);shutil.copy2(OUT/"models"/item["file"],dest)
 config["assets"][str(aid)]={"id":aid,"name":"TeaProp-"+item["id"],"type":"container","preload":False,"data":{},"file":{"url":"tea-props/"+item["file"],"filename":item["file"],"size":dest.stat().st_size,"hash":hashlib.md5(dest.read_bytes()).hexdigest()}}
 mapping["../output/tea-props-v21/models/"+item["file"]]=aid
'''
assert at in js;js=js.replace(at,addition+'\n'+at);p.write_text(js,encoding='utf-8')
print('v21 props and knowledge integrated into isolated source')
