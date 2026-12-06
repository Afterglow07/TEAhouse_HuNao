from pathlib import Path
import shutil
R=Path(__file__).resolve().parents[2]; B=R/'playcanvas-shell'; O=Path(__file__).resolve().parent
p=B/'decor-assets.js';s=p.read_text(encoding='utf-8');a=s.index(' // Small independent jars');b=s.index(' // Correct lettering',a);s=s[:a]+s[b:]
s=s.replace("var root=new pc.Entity('DecorIntegration_v9')","var root=new pc.Entity('DecorIntegration_v10')")
s=s.replace(" var group=app.batcher", """ // Furniture shares knowledge by category; every physical seat remains clickable.
 walk(scene,function(e){if(/^table_set_\\d+$/.test(e.name)||/^chair.*_set_\\d+$/.test(e.name))items.push({id:e.name.indexOf('chair')===0?'chair':'table',node:e,meshes:meshes(e)});});
 var group=app.batcher""")
s=s.replace("best={id:item.id,distance:d}","best={id:item.id,item:item,distance:d}")
s=s.replace("if(blocked||!e.enabled||!e.render)return;", "if(blocked||!e.enabled||!e.render||best.item.meshes.some(function(m){return e.render.meshInstances.indexOf(m)>=0;}))return;")
s=s.replace(" window.TeaDecorAssets=", """ var markers=document.createElement('div');markers.id='knowledge-markers';document.body.appendChild(markers);
 function register(item){var b=document.createElement('button');b.className='knowledge-marker';b.hidden=true;b.dataset.knowledge=item.id;b.setAttribute('aria-label','了解'+TEA_DECOR_CONTENT[item.id].name);b.innerHTML='<span></span><small>'+TEA_DECOR_CONTENT[item.id].name+'</small>';b.onclick=function(e){e.stopPropagation();TeaDecorKnowledge.open(item.id);};markers.appendChild(b);item.marker=b;}
 items.forEach(register);
 function registerDish(node){if(items.some(function(i){return i.node===node;}))return;var item={id:'dish-'+TEA_FOODS[node.foodIndex].id,node:node,meshes:meshes(node)};items.push(item);register(item);}
 var elapsed=0,point=new pc.Vec3();
 app.on('update',function(dt){elapsed+=dt;if(elapsed<.10)return;elapsed=0;
  var show=window.TeaVisit&&TeaVisit.state.free&&!TeaDecorKnowledge.active&&!(window.TeaExploration&&TeaExploration.active),rect=app.graphicsDevice.canvas.getBoundingClientRect(),origin=camera.getPosition();
  items.forEach(function(i){var b=i.marker;if(!show||!i.node.enabled||!i.meshes.length){b.hidden=true;return;}
   var box=i.meshes[0].aabb.clone();i.meshes.slice(1).forEach(function(m){box.add(m.aabb);});var a=box.center.clone();
   if(i.id==='chair')a.y=box.getMax().y-.13;if(i.id==='table')a.y=box.getMax().y+.025;
   if(i.id==='tile'){a.z=origin.z;a.x=i.node.getPosition().x;}
   var distance=origin.distance(a);if(distance>7||distance<.18){b.hidden=true;return;}
   camera.camera.worldToScreen(a,point);if(point.z<=0||point.x<24||point.x>rect.width-24||point.y<100||point.y>rect.height-24){b.hidden=true;return;}
   var ray=new pc.Ray(origin,a.clone().sub(origin).normalize()),hit=new pc.Vec3(),blocked=false;
   walk(scene,function(e){if(blocked||!e.enabled||!e.render||!/wall|column|table_set|chair/.test(e.name))return;e.render.meshInstances.forEach(function(m){if(i.meshes.indexOf(m)<0&&m.aabb.intersectsRay(ray,hit)&&origin.distance(hit)+.08<distance)blocked=true;});});
   b.hidden=blocked;if(!blocked){b.style.left=(rect.left+point.x)+'px';b.style.top=(rect.top+point.y)+'px';}
  });
 });
 window.TeaDecorAssets=""")
s=s.replace('ready:true,pick:pick,root:root,items:items','ready:true,pick:pick,registerDish:registerDish,root:root,items:items')
p.write_text(s,encoding='utf-8')
p=B/'viewer.js';s=p.read_text(encoding='utf-8');s=s.replace("tableDishes.push({node:node,source:source,station:activeStation,slot:node.tableSlot,level:node.tableLevel});", "tableDishes.push({node:node,source:source,station:activeStation,slot:node.tableSlot,level:node.tableLevel});\n    if(window.TeaDecorAssets)TeaDecorAssets.registerDish(node);")
s=s.replace('    makeFoodProps();', '''    // Radius .80m clears the table mesh while retaining the central walking aisle.
    (function spaceChairs(e){if(/^chair.*_set_\\d+$/.test(e.name)){var table=root.findByName('table_set_'+e.name.match(/_set_(\\d+)$/)[1]);if(table){var p=e.getPosition().clone(),t=table.getPosition(),dx=p.x-t.x,dz=p.z-t.z,len=Math.hypot(dx,dz),mx=dx*(.80/len-1),mz=dz*(.80/len-1);e.setPosition(p.x+mx,p.y,p.z+mz);var c=layout.colliders.find(function(c){return c.name===e.name;});if(c){c.minX+=mx;c.maxX+=mx;c.minZ+=mz;c.maxZ+=mz;}}}e.children.forEach(spaceChairs);})(root);
    makeFoodProps();''',1)
p.write_text(s,encoding='utf-8')
p=B/'decor-content.js';s=p.read_text(encoding='utf-8');s+='''
TEA_FOODS.forEach(function(f){var k=TEA_DISH_KNOWLEDGE[f.id];if(!k)return;var id='dish-'+f.id;TEA_DECOR_CONTENT[id]={id:id,name:f.name,question:k.hook,intro:k.lead,detail:k.knowledge,summary:[k.culture,k.knowledge],scope:'依据项目既有知乎回答摘要整理；保留答主个人经验与口味差异。',summaryBasis:'沿用既有点心知识资料，未声称完整核验原文。',sources:k.sources};});
''';p.write_text(s,encoding='utf-8')
p=B/'decor-exploration.js';s=p.read_text(encoding='utf-8');s=s.replace("<p>'+esc(d.intro)+'</p><p>'+esc(d.detail)+'</p><h3>去知乎继续读</h3>","'+(d.summary||[d.intro,d.detail]).filter(Boolean).map(function(p){return '<p>'+esc(p)+'</p>';}).join('')+'<h3>阅读完整版</h3>")
s=s.replace("<p class=\"decor-scope\">'+esc(d.scope)+' 链接来自搭档提供的资料表；完整上下文请查看原文。</p>","<details class=\"decor-scope\"><summary>资料说明</summary><p>'+esc(d.summaryBasis||'依据项目资料摘要整理')+'</p><p>'+esc(d.scope)+'</p></details>")
s=s.replace("if(!found.some(function(x){return x.id===id;})){found.push({id:id,name:d.name,question:d.question,intro:d.intro,detail:d.detail,scope:d.scope,sources:d.sources,openedAt:new Date().toISOString()});save();}","var old=found.findIndex(function(x){return x.id===id;}),record={id:id,name:d.name,question:d.question,intro:(d.summary||[d.intro]).join('\\n'),detail:'',scope:d.scope,sources:d.sources,openedAt:old<0?new Date().toISOString():found[old].openedAt};if(old<0)found.push(record);else found[old]=record;save();")
p.write_text(s,encoding='utf-8')
p=B/'table-visit.js';shutil.copy2(p,O/'before'/p.name);s=p.read_text(encoding='utf-8').replace('点击陈设看知识。','点击发光圆圈，了解陈设、桌椅和已上桌的点心。');p.write_text(s,encoding='utf-8')
p=B/'decor-exploration.css';s=p.read_text(encoding='utf-8');s+='''
#knowledge-markers{position:fixed;inset:0;pointer-events:none;z-index:42}.knowledge-marker{position:absolute;transform:translate(-50%,-50%);width:44px;height:44px;padding:0;border:0;background:transparent;cursor:pointer;pointer-events:auto}.knowledge-marker[hidden]{display:none}.knowledge-marker span{display:block;width:13px;height:13px;margin:auto;border:2px solid #fff6cc;border-radius:50%;background:#d4a54d;box-shadow:0 0 0 5px #c9984738,0 0 14px #ffe8a8;animation:knowledge-pulse 2.4s ease-in-out infinite}.knowledge-marker small{display:none;position:absolute;left:35px;top:8px;white-space:nowrap;background:#f3ead5;color:#26362d;padding:3px 8px;font:14px/1.6 'Microsoft YaHei',sans-serif}.knowledge-marker:hover small,.knowledge-marker:focus-visible small{display:block}.knowledge-marker:focus-visible{outline:2px solid #fff1c5;border-radius:50%}@keyframes knowledge-pulse{50%{box-shadow:0 0 0 8px #c9984722,0 0 19px #ffe8a8}}@media(prefers-reduced-motion:reduce){.knowledge-marker span{animation:none}}
''';p.write_text(s,encoding='utf-8')
for n in ['models-all.json','model-inventory.json']:shutil.copy2(R/'output/decor-exploration-v9'/n,O/n)
s=(R/'output/decor-exploration-v9/build_native.py').read_text(encoding='utf-8').replace('OUT=ROOT/"output/decor-exploration-v9"','OUT=ROOT/"output/exploration-polish-v10"').replace('shutil.copy2(OUT/"models"/item["file"],dest)','shutil.copy2(ROOT/"output/decor-exploration-v9/models"/item["file"],dest)');(O/'build_native.py').write_text(s,encoding='utf-8')
print('Implemented v10')
