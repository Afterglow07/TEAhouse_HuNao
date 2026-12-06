from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'playcanvas-shell'
def modify(name,old,new,count=1):
 p=BASE/name;s=p.read_text(encoding='utf-8');assert old in s,(name,old[:80]);p.write_text(s.replace(old,new,count),encoding='utf-8')

modify('index.html','experience-guide.css','table-visit.css')
modify('index.html','experience-guide.js','table-visit.js')
modify('index.html','dish-7','tables-8',100)
modify('index.html','胡闹茶楼 · 这一桌的点心故事','胡闹茶楼 · 换张桌子点菜')

# Two real tables in the existing art scene, along the same clear centre aisle.
modify('viewer.js','var stackController=null, servedTrolleyBasket=null, tableDishes=[];',"var stackController=null, servedTrolleyBasket=null, tableDishes=[];\n  var activeStation='menu';\n  function currentDishes(){return tableDishes.filter(function(d){return d.station===activeStation;});}")
modify('viewer.js','cartStartZ=-1.35,cartStopZ=.25','cartStartZ=-4.05,cartStopZ=-2.45')
modify('viewer.js','activeCart===1?1.35:1.95,1.85','activeCart===1?1.35:1.95,-.85')
modify('viewer.js','if (!ready || open || trolleyActive || orderActive || exploring) return;',"if (!ready || open || trolleyActive || orderActive || exploring) return;\n    if(activeStation!=='menu')switchStation('menu');")
modify('viewer.js','if (v) returnFocus = document.activeElement;',"if(v&&activeStation!=='menu')switchStation('menu');\n    if (v) returnFocus = document.activeElement;")
modify('viewer.js','if(!menuMeshes.length||menuStowed)return;',"if(!menuMeshes.length||menuStowed||activeStation!=='menu')return;")
modify('viewer.js','(!menuStowed && !open',"(activeStation==='menu' && !menuStowed && !open")
modify('viewer.js','if(orderActive||trolleyActive||exploring)return;',"if(orderActive||trolleyActive||exploring)return;\n    if(activeStation!=='menu'&&!switchStation('menu'))return;")
modify('viewer.js','if(trolleyActive||orderActive||exploring)return;',"if(trolleyActive||orderActive||exploring)return;\n    if(activeStation!=='trolley'&&!switchStation('trolley'))return;")
modify('viewer.js','if(!tableDishes.some(function(d){return d.slot===i;}))','if(!currentDishes().some(function(d){return d.slot===i;}))')
modify('viewer.js','var here=tableDishes.filter(function(d){return d.slot===i;});','var here=currentDishes().filter(function(d){return d.slot===i;});')
modify('viewer.js','tableDishes.push({node:node,source:source,slot:node.tableSlot,level:node.tableLevel});','tableDishes.push({node:node,source:source,station:activeStation,slot:node.tableSlot,level:node.tableLevel});')
modify('viewer.js','tableDishes.length','currentDishes().length',100)
modify('viewer.js',"detail:{mode:'menu',index:lastOrderIndex}","detail:{mode:'menu',index:lastOrderIndex,station:activeStation}")
modify('viewer.js',"detail:{mode:'trolley',index:selectedTrolleyIndex}","detail:{mode:'trolley',index:selectedTrolleyIndex,station:activeStation}")
modify('viewer.js','source:d.source,container:','source:d.source,station:d.station,container:')
modify('viewer.js','tableCapacity:tableSlots.length,','station:activeStation,totalTableCount:tableDishes.length,tableCapacity:tableSlots.length,')
modify('viewer.js','app: app, root: root, camera: camera, reset: reset,','app: app, root: root, camera: camera, reset: reset, switchStation:switchStation,')
modify('viewer.js','cartFill.setPosition(1.52,2.1,2)','cartFill.setPosition(1.52,2.1,-.7)')
modify('viewer.js',"else {approach.click();setOpen(true);}","else {if(!switchStation('menu'))return;approach.click();setOpen(true);}")

anchor="  async function makeFoodProps(){"
insert="""  function stationBusy(){return (orderActive&&!orderArrived)||(trolleyActive&&trolleyTaken&&servingTime<1);}
  function switchStation(mode){
    if(!ready||!stackController||!['menu','trolley'].includes(mode)||stationBusy())return false;
    if(window.TeaDishKnowledge&&TeaDishKnowledge.active)TeaDishKnowledge.close();
    if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();
    if(open)setOpen(false);
    if(orderActive)finishMenuOrder();
    if(trolleyActive)finishTrolley();
    activeStation=mode;keys={};drag=null;
    layout.interactiveTable.x=.23999999463558197;layout.interactiveTable.z=mode==='menu'?.45000001788139343:-2.2499961256980896;
    spawn.set(1.25,1.62,mode==='menu'?1.60:-1.10);yaw=40;pitch=-32;applyLook();
    document.dispatchEvent(new CustomEvent('teahouse:station-changed',{detail:{station:mode}}));
    return true;
  }
  document.addEventListener('teahouse:station-request',function(e){switchStation(e.detail.station);});
  document.addEventListener('teahouse:station-play',function(e){
    var mode=e.detail.station;if(stationBusy())return;
    if(mode==='menu'&&orderActive&&orderArrived){finishMenuOrder();setOpen(true);return;}
    if(mode==='trolley'&&trolleyActive){
      if(trolleyTaken&&servingTime>=1)document.getElementById('trolley-another').click();
      return;
    }
    if(!switchStation(mode))return;
    if(mode==='menu'){approach.click();setOpen(true);}else document.dispatchEvent(new CustomEvent('teahouse:trolley',{detail:{cart:0}}));
  });
  // Real table labels use the same camera as the scene; no new art assets required.
  var stationMarkers=['menu','trolley'].map(function(mode){var b=document.createElement('button');b.className='table-marker';b.textContent=mode==='menu'?'一桌 · 菜单点单':'二桌 · 推车选点';b.hidden=true;b.onclick=function(){switchStation(mode);};document.body.appendChild(b);return {button:b,mode:mode,position:new pc.Vec3(.24,1.02,mode==='menu'?.45:-2.25)};});
  app.on('update',function(){
    stationMarkers.forEach(function(m){
      var screen=camera.camera.worldToScreen(m.position),box=canvas.getBoundingClientRect();
      var ahead=m.position.clone().sub(camera.getPosition()).dot(camera.forward)>0;
      m.button.hidden=!ready||open||trolleyActive||orderActive||exploring||!!(window.TeaDishKnowledge&&TeaDishKnowledge.active)||!ahead||screen.x<45||screen.x>box.width-45||screen.y<60||screen.y>box.height-40;
      if(!m.button.hidden){m.button.style.left=(screen.x+box.left)+'px';m.button.style.top=(screen.y+box.top)+'px';}
    });
  });

"""
modify('viewer.js',anchor,insert+anchor)

# A menu image preview never counts as a served dish; per-table reading uses real orders.
modify('experience-record.js','session.orders.push({mode:d.mode,index:d.index});',"session.orders.push({mode:d.mode,index:d.index,station:d.station||d.mode});")
modify('food-knowledge.js','s.menu.concat(s.cart).forEach(function(o){',"s.menu.concat(s.cart).filter(function(o){return !window.TeaVisit||!TeaVisit.state.station||o.station===TeaVisit.state.station;}).forEach(function(o){")
modify('food-knowledge.js',"document.addEventListener('teahouse:dish-served',", "document.addEventListener('teahouse:station-changed',function(){update();});\n document.addEventListener('teahouse:dish-served',")

OUT=Path(__file__).resolve().parent
build=(ROOT/'output/dish-knowledge-v7/build_native.py').read_text(encoding='utf-8').replace('OUT=ROOT/"output/dish-knowledge-v7"','OUT=ROOT/"output/table-experiences-v8"').replace('"experience-guide.css"','"table-visit.css"').replace('"experience-guide.js"','"table-visit.js"').replace('胡闹茶楼 · 这一桌的点心故事','胡闹茶楼 · 换张桌子点菜')
(OUT/'build_native.py').write_text(build,encoding='utf-8')
print('Prepared two-table interactions and isolated build.')
