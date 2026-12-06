from pathlib import Path
R=Path(__file__).resolve().parent;S=R/'src'
def edit(name,fn):
 p=S/name;s=p.read_text(encoding='utf-8');p.write_text(fn(s),encoding='utf-8')
edit('food-model-props.js',lambda s:s.replace('take:function(i,picked){','take:function(i,picked,anyCart){').replace('if(!item||s.cart!==activeCart)return null;','if(!item||(!anyCart&&s.cart!==activeCart))return null;').replace('  returnItem:function(i,item){','  reserve:function(i){return this.take(i,null,true);},\n  returnItem:function(i,item){'))
def viewer(s):
 s=s.replace("var activeStation='menu';","var activeStation='menu',paperBatch=null,paperIds=new Set();")
 a=s.index('  function tableServingPosition(');b=s.index('  function recordTableDish',a);part=s[a:b].replace('tableServingPosition(index)','tableServingPosition(index,planned)').replace("var steam=", "var dishes=currentDishes().concat(planned||[]);\n    var steam=").replace('currentDishes().','dishes.');s=s[:a]+part+s[b:]
 # Source portions now share the existing finite stock, just like the cart.
 s=s.replace("orderParts.forEach(function(part){part.node.destroy();});", "orderParts.forEach(function(part){stackController.returnItem(lastOrderIndex,part.node);});")
 s=s.replace('stowTableMenu();lastOrderIndex=index;orderParts=[];var node=foodFactory.create(index,false);', "var reserved=stackController.reserve(index);if(!reserved){document.getElementById('game-book-hint').textContent='这道点心已售完，请换一道。';return;}\n    stowTableMenu();lastOrderIndex=index;orderParts=[];var node=reserved;")
 s=s.replace('if(orderActive||trolleyActive||exploring)return;', 'if(orderActive||trolleyActive||exploring||paperBatch)return;')
 s=s.replace('function stationBusy(){return ', 'function stationBusy(){return !!paperBatch||')
 s=s.replace("!['menu','trolley'].includes(mode)", "!['menu','trolley','paper'].includes(mode)")
 s=s.replace("activeStation=mode;keys={};drag=null;", "if(window.TeaPaper&&TeaPaper.active)TeaPaper.close();\n    activeStation=mode;keys={};drag=null;")
 s=s.replace("layout.interactiveTable.x=.23999999463558197;layout.interactiveTable.z=mode==='menu'?.45000001788139343:-2.2499961256980896;", "layout.interactiveTable.x=mode==='paper'?3.40:.23999999463558197;layout.interactiveTable.z=mode==='trolley'?-2.2499961256980896:.45000001788139343;")
 s=s.replace("spawn.set(1.25,1.62,mode==='menu'?1.60:-1.10);yaw=40;", "spawn.set(mode==='paper'?2.43:1.25,1.62,mode==='trolley'?-1.10:1.60);yaw=mode==='paper'?-40:40;")
 s=s.replace("if(mode==='menu'){approach.click();setOpen(true);}else document.dispatchEvent", "if(mode==='paper'){TeaPaper.open();return;}\n    if(mode==='menu'){approach.click();setOpen(true);}else document.dispatchEvent")
 s=s.replace("var stationMarkers=['menu','trolley']", "var stationMarkers=['menu','trolley','paper']")
 s=s.replace("b.textContent=mode==='menu'?'一桌 · 菜单点单':'二桌 · 推车选点';", "b.textContent=mode==='menu'?'一桌 · 菜单点单':mode==='trolley'?'二桌 · 推车选点':'三桌 · 拿点心纸';")
 s=s.replace("position:new pc.Vec3(.24,1.02,mode==='menu'?.45:-2.25)", "position:new pc.Vec3(mode==='paper'?3.4:.24,1.02,mode==='trolley'?-2.25:.45)")
 s=s.replace("if((orderActive&&!orderArrived)||(trolleyActive&&trolleyTaken&&servingTime<1))return;", "if(stationBusy())return;")
 s=s.replace('if (!open && !trolleyActive && !orderActive && !exploring)', 'if (!open && !trolleyActive && !orderActive && !exploring && !paperBatch)')
 s=s.replace('if(!clicked||!ready||open||orderActive||exploring)return;', 'if(!clicked||!ready||open||orderActive||exploring||paperBatch)return;')
 s=s.replace("var cartTableMenu=root.findByName('menu_set_3');if(cartTableMenu)cartTableMenu.enabled=false;", "var cartTableMenu=root.findByName('menu_set_3');if(cartTableMenu)cartTableMenu.enabled=false;var paperBook=root.findByName('menu_set_2');if(paperBook)paperBook.enabled=false;")
 idx=s.index('  function stationBusy()')
 s=s[:idx]+'''  function submitPaper(id,quantities){
    if(paperIds.has(id))return {ok:true,duplicate:true,id:id};
    if(!ready||!stackController||activeStation!=='paper'||stationBusy())return {ok:false,error:'请在三桌空闲时交单。'};
    if(!Array.isArray(quantities)||quantities.length!==foods.length||quantities.some(function(n){return !Number.isInteger(n)||n<0||n>6;}))return {ok:false,error:'份数应填写0到6的整数。'};
    var indices=[];quantities.forEach(function(n,i){for(var j=0;j<n;j++)indices.push(i);});
    if(!indices.length)return {ok:false,error:'请先填写至少一份点心。'};
    if(indices.length>8)return {ok:false,error:'一张纸单最多点8份，请分轮加单。'};
    var stock=stackController.counts();if(quantities.some(function(n,i){return n>stock[i];}))return {ok:false,error:'有点心余量不足，请按当前库存修改份数。'};
    var planned=[],targets=[];for(var k=0;k<indices.length;k++){var pos=tableServingPosition(indices[k],planned);if(!pos)return {ok:false,error:'这张桌暂时放不下整单，请减少份数。'};targets.push(pos);planned.push({slot:pos.tableSlot,level:pos.tableLevel,node:{foodIndex:indices[k]}});}
    var parts=[];try{indices.forEach(function(index,i){var node=stackController.reserve(index);if(!node)throw new Error('库存已变化，请修改后重试。');rememberTablePlace(node,targets[i]);var start=targets[i].clone().add(new pc.Vec3(-.85,.25,.20));node.setPosition(start);parts.push({node:node,index:index,start:start,target:targets[i],arrived:false});});}catch(e){parts.forEach(function(p){stackController.returnItem(p.index,p.node);});return {ok:false,error:e.message};}
    paperIds.add(id);paperBatch={id:id,station:'paper',parts:parts,time:0};keys={};drag=null;
    document.dispatchEvent(new CustomEvent('teahouse:serving-start',{detail:{mode:'paper',station:'paper',orderId:id}}));requestRender();return {ok:true,id:id};
  }
  app.on('update',function(dt){if(!paperBatch||document.hidden)return;paperBatch.time+=Math.min(dt,.1);var batch=paperBatch,finished=[];
    batch.parts.forEach(function(p,i){if(p.arrived)return;var t=pc.math.clamp((batch.time-i*.20)/1.4,0,1),k=1-Math.pow(1-t,3);p.node.setPosition(p.start.x+(p.target.x-p.start.x)*k,p.start.y+(p.target.y-p.start.y)*k+Math.sin(t*Math.PI)*.08,p.start.z+(p.target.z-p.start.z)*k);if(t>=1){p.arrived=true;recordTableDish(p.node,'paper');finished.push(p);}});
    var pending=batch.parts.some(function(p){return !p.arrived;});if(!pending)paperBatch=null;
    finished.forEach(function(p,i){document.dispatchEvent(new CustomEvent('teahouse:dish-served',{detail:{mode:'paper',index:p.index,station:batch.station,orderId:batch.id,pending:pending||i<finished.length-1}}));});
    document.dispatchEvent(new CustomEvent('teahouse:paper-progress',{detail:{id:batch.id,arrived:batch.parts.filter(function(p){return p.arrived;}).length,total:batch.parts.length,pending:pending}}));requestRender();
  });
  ['paper','community'].forEach(function(name){document.addEventListener('teahouse:'+name+'-open',function(){keys={};drag=null;exploring=true;requestRender();});document.addEventListener('teahouse:'+name+'-close',function(){keys={};drag=null;exploring=!!((window.TeaExploration&&TeaExploration.active)||(window.TeaDecorKnowledge&&TeaDecorKnowledge.active)||(window.TeaDishKnowledge&&TeaDishKnowledge.active)||(window.TeaPaper&&TeaPaper.active));requestRender();});});
''' + s[idx:]
 s=s.replace('reset: reset, switchStation:switchStation,', 'reset: reset, switchStation:switchStation,submitPaper:submitPaper,')
 s=s.replace('station:activeStation,totalTableCount:', 'station:activeStation,paperPending:!!paperBatch,totalTableCount:')
 return s
edit('viewer.js',viewer)
def visits(s):
 s=s.replace("var tables={menu:","var tables={paper:{title:'拿点心纸，填写想吃的份数',task:'在空白格里填写份数，核对后交给伙计。未交单的选择会保留。',action:'拿点心纸'},menu:")
 s=s.replace('<button id="table-notes">我的发现</button>', '<div class="table-links"><button id="table-notes">我的发现</button><button id="house-stories">茶楼留言</button></div>')
 s=s.replace('</small></button></nav>', '</small></button><button data-station="paper"><span>三桌 · 点心纸</span><small></small></button></nav>') if '</small></button></nav>' in s else s.replace('<small></small></button></nav>', '<small></small></button><button data-station="paper"><span>三桌 · 点心纸</span><small></small></button></nav>')
 s=s.replace("return s?s[mode==='menu'?'menu':'cart']:[];", "return s?s[mode==='menu'?'menu':mode==='paper'?'paper':'cart']:[];")
 s=s.replace("'一桌翻菜单，二桌看推车。", "'一桌翻菜单，二桌看推车，三桌拿点心纸。")
 s=s.replace("'两种方式可任选先后。'", "'三种方式可任选先后。'")
 s=s.replace("(station==='menu'?'菜单点单':'从车上选点')", "(station==='menu'?'菜单点单':station==='paper'?'填写点心纸':'从车上选点')")
 s=s.replace("compare.textContent=both?'对比我刚才的两种点法':'两桌都试过，再来对比';", "compare.textContent=both?'对比菜单与推车':'菜单与推车都试过，再来对比';")
 s=s.replace("busy=false;render();});\n document.addEventListener('teahouse:explore-open'", "busy=!!e.detail.pending;render();});\n document.addEventListener('teahouse:explore-open'")
 # The existing listener needs its event argument for a multi-portion round.
 s=s.replace("document.addEventListener('teahouse:dish-served',function(){", "document.addEventListener('teahouse:dish-served',function(e){")
 s=s.replace("document.getElementById('table-notes').onclick=", "document.getElementById('house-stories').onclick=function(){TeaCommunity.open('house');};\n document.getElementById('table-notes').onclick=")
 s=s.replace("cartCount:orders('trolley').length", "cartCount:orders('trolley').length,paperCount:orders('paper').length")
 return s
edit('table-visit.js',visits)
def experience(s):
 s=s.replace("var shared=menu.filter", "var paper=session.orders.filter(function(o){return o.mode==='paper';});\n  var shared=menu.filter")
 s=s.replace("cart.length?'trolley':'start'", "cart.length?'trolley':paper.length?'paper':'start'")
 s=s.replace("var title=({same:", "var title=({paper:'这一桌，你用点心纸填写份数',same:")
 s=s.replace("if(!lines.length)lines.push", "if(paper.length)lines.push('点心纸点单 '+paper.length+' 份：'+names(paper)+'。');\n  if(!lines.length)lines.push")
 s=s.replace("var missing=both?", "var missing=paper.length?'点心纸已交付，可以继续加单，也可以换桌试其他点法。':both?")
 s=s.replace('menu:menu,cart:cart,carts:', 'menu:menu,cart:cart,paper:paper,all:session.orders.slice(),carts:')
 s=s.replace("!['menu','trolley'].includes(d.mode)", "!['menu','trolley','paper'].includes(d.mode)")
 return s
edit('experience-record.js',experience)
def knowledge(s):
 s=s.replace('s.menu.concat(s.cart)', 's.menu.concat(s.cart,s.paper||[])').replace('menu:0,trolley:0','menu:0,trolley:0,paper:0')
 s=s.replace('(o.trolley||0))', '(o.trolley||0)+(o.paper||0))')
 s=s.replace("+(order.trolley?'推车选了 '+order.trolley+' '+food.unit:'')", "+(order.trolley?'推车选了 '+order.trolley+' '+food.unit:'')+(order.paper?'点心纸填了 '+order.paper+' '+food.unit:'')")
 s=s.replace("  if(!read.includes(food.id))", "  if(window.TeaCommunity)TeaCommunity.mount(body,food.id);\n  if(!read.includes(food.id))")
 s=s.replace("button:not(:disabled),a[href],summary", "button:not(:disabled),a[href],summary,input,textarea,select")
 return s
edit('food-knowledge.js',knowledge)
def decor(s):
 s=s.replace("  var old=found.findIndex", "  if(id.indexOf('dish-')===0&&window.TeaCommunity)TeaCommunity.mount(document.getElementById('decor-reading-body'),id.slice(5));\n  var old=found.findIndex")
 s=s.replace("button,a[href]", "button,a[href],input,textarea,select")
 return s
edit('decor-exploration.js',decor)
edit('menu-exploration.js',lambda s:s.replace("!s.menu.length&&!s.cart.length", "!s.menu.length&&!s.cart.length&&!(s.paper&&s.paper.length)").replace("['menu','trolley']", "['menu','trolley','paper']").replace("s.cart.length?'已完成推车取点':'还没有点心上桌'", "s.cart.length?'已完成推车取点':s.paper&&s.paper.length?'已完成点心纸点单':'还没有点心上桌'"))
print('Patched isolated core files')
