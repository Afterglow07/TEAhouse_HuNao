from pathlib import Path
import re
ROOT=Path(r"<PROJECT_ROOT>");BASE=ROOT/"playcanvas-shell";OUT=ROOT/"output/two-cart-runtime-v1"
p=BASE/"viewer.js";s=p.read_text(encoding="utf-8")
def replace(old,new):
 global s
 assert old in s,old[:120]
 s=s.replace(old,new)
replace("var stackController=null, servedTrolleyBasket=null, tableDishes=[];","var stackController=null, servedTrolleyBasket=null, tableDishes=[];\n  var activeCart=0,nextCart=0,cartSwitch=null;")
replace("if (trolleyActive) {\n      if(trolleyTime", """if (trolleyActive) {
      if(cartSwitch){
        requestRender();cartSwitch.time=Math.min(1,cartSwitch.time+dt/1.15);var away=1-Math.pow(1-cartSwitch.time,3);
        cartParts.forEach(function(part){part.node.setPosition(part.position.x+.22*(1-away),part.position.y,part.position.z+2.25*(1-away));});
        if(cartSwitch.time>=1){var targetCart=cartSwitch.target;cartSwitch=null;beginCart(targetCart,true);}
        return;
      }
      if(trolleyTime""")
replace("document.getElementById('trolley-title').textContent='打开盖子，看看今天的点心';document.getElementById('trolley-text').textContent = '六款点心叠成六摞。打开笼盖，挑一笼喜欢的。';","document.getElementById('trolley-title').textContent=activeCart===0?'蒸点车到了，打开笼盖':'煎炸烘焙车到了';document.getElementById('trolley-text').textContent=activeCart===0?'六摞蒸笼，每摞一种点心。打开盖子挑选。':'两层托盘，六种煎炸烘焙点心。整碟取走，盘子和食品一起上桌。';document.getElementById('trolley-switch').disabled=false;")
s=s.replace("' 笼。可以继续点餐，也可以到推车再选一笼。'","' 份。可以继续点餐，也可以到推车再选一份。'")
s=s.replace("' 笼，之前的点心都保留。车上这一摞还剩 '+stackController.counts()[selectedTrolleyIndex]+' 笼。'","' 份，之前的点心都保留。这款还剩 '+stackController.counts()[selectedTrolleyIndex]+' '+foods[selectedTrolleyIndex].unit+'。'")
replace("var offsets=[[-.18,.16],[.26,-.17],[.38,.04]],n=tableDishes.length,slot=offsets[n%3];\n    return new pc.Vec3(layout.interactiveTable.x+slot[0],layout.tableTopY+.003+Math.floor(n/3)*.094,layout.interactiveTable.z+slot[1]);","""var offsets=[[-.18,.16],[.26,-.17],[.38,.04]],n=tableDishes.length,slot=offsets[n%3],height=0;
    tableDishes.forEach(function(d){if(d.slot===n%3)height+=d.node.height+.006;});
    return new pc.Vec3(layout.interactiveTable.x+slot[0],layout.tableTopY+.003+height,layout.interactiveTable.z+slot[1]);""")
replace("function syncTrolleyTops(){trolleyFoods=stackController.stacks.map(function(s){return stackController.top(s.index);}).filter(Boolean);}","function syncTrolleyTops(){trolleyFoods=window.TEA_CARTS[activeCart].indices.map(function(i){return stackController.top(i);}).filter(Boolean);}")
replace("trolleyChoices.innerHTML=foods.map(function(food,index){return", "trolleyChoices.innerHTML=window.TEA_CARTS[activeCart].indices.map(function(index){var food=foods[index];return")
replace("+' 笼</small></button>'", "+' '+food.unit+'</small></button>'")
replace("if(!trolleyOpened||trolleyTaken||!foods[index]||!stackController.top(index))return;","if(!trolleyOpened||trolleyTaken||cartSwitch||!foods[index]||foods[index].cart!==activeCart||!stackController.top(index))return;")
replace("trolleyTake.textContent='取最上面一笼'+foods[index].short;","trolleyTake.textContent=activeCart===0?'取最上面一笼'+foods[index].short:'端走一碟'+foods[index].short;")
replace("document.getElementById('trolley-text').textContent='取走上面这一笼，下面的蒸笼保留。也可以改选其他款。';","document.getElementById('trolley-text').textContent=activeCart===0?'取走最上面这一笼，下面继续保留。':'连同米白绿边瓷碟一起端走，其他点心保留。';")
replace("trolleyActive=false;trolleyOpened=false;servingParts=[];stackController.close();syncTrolleyTops();","trolleyActive=false;trolleyOpened=false;cartSwitch=null;nextCart=1-activeCart;servingParts=[];stackController.close();syncTrolleyTops();")
start=s.index("  document.addEventListener('teahouse:trolley',function(){")
end=s.index("  trolleyTake.addEventListener",start)
s=s[:start]+"""  function beginCart(cart,preserveView){
    if(!foodFactory||!stackController){guide.textContent='点心模型尚在加载，请稍后再试。';return;}
    if(!preserveView)savedView={position:camera.getPosition().clone(),yaw:yaw,pitch:pitch};
    activeCart=cart;stackController.setActive(cart);cartParts=[{node:stackController.carts[cart],position:new pc.Vec3(1.30,0,-1)}];
    cartParts[0].node.setPosition(cartParts[0].position);
    setOpen(false);trolleyActive=true;trolleyTime=0;trolleyTaken=false;trolleyOpened=false;lidProgress=0;selectedTrolleyIndex=-1;
    servingParts=[];servingTime=0;trolleyCompleteShown=false;keys={};drag=null;syncTrolleyTops();
    document.body.classList.add('trolley-active');document.getElementById('hud').inert=true;
    trolleyLook=trolleyFocus();
    trolleyPanel.hidden=false;trolleyPanel.classList.remove('picking');trolleyChoices.hidden=true;
    trolleyTake.hidden=false;trolleyTake.disabled=true;trolleyTake.textContent=cart===0?'打开笼盖':'看看六碟点心';
    document.getElementById('trolley-title').textContent=window.TEA_CARTS[cart].name+'正在推来';
    document.getElementById('trolley-text').textContent=cart===0?'这辆有六种蒸点。等车停稳再开盖。':'这一辆换成六种煎炸烘焙点心，全部带盘。';
    var sw=document.getElementById('trolley-switch');sw.hidden=false;sw.disabled=true;sw.textContent='请下一辆：'+window.TEA_CARTS[1-cart].name;
    document.getElementById('trolley-another').textContent='继续选一份';
    document.getElementById('trolley-evidence').hidden=true;document.getElementById('trolley-another').hidden=true;document.getElementById('trolley-explore').hidden=true;document.getElementById('trolley-return').focus();
  }
  document.addEventListener('teahouse:trolley',function(e){
    if(trolleyActive||orderActive||exploring)return;
    var cart=e.detail&&Number.isInteger(e.detail.cart)?e.detail.cart:nextCart;
    beginCart(cart===1?1:0,false);
  });
  document.getElementById('trolley-switch').addEventListener('click',function(){
    if(cartSwitch||trolleyTime<1||(trolleyTaken&&servingTime<1))return;
    stackController.close();cartSwitch={target:1-activeCart,time:0};trolleyOpened=false;servingParts=[];
    trolleyChoices.hidden=true;trolleyTake.hidden=true;this.disabled=true;
    document.getElementById('trolley-title').textContent=window.TEA_CARTS[activeCart].name+'先推走';
    document.getElementById('trolley-text').textContent='下一辆带着另外六种点心过来；桌上的点心和两车库存继续保留。';
    document.getElementById('trolley-another').hidden=true;document.getElementById('trolley-explore').hidden=true;document.getElementById('trolley-evidence').hidden=true;
  });
""" + s[end:]
replace("document.getElementById('trolley-title').textContent='开盖看看，挑一笼喜欢的';","document.getElementById('trolley-title').textContent=activeCart===0?'开盖看看，挑一笼喜欢的':'六种煎炸烘焙点心，选一碟';")
replace("document.getElementById('trolley-text').textContent='点车上最上层的蒸笼，或点下方菜名，再确认取走。';","document.getElementById('trolley-text').textContent=activeCart===0?'点最上层蒸笼或下方菜名，再确认取走。':'点展示车里的整碟点心或下方菜名，再确认端走。';")
replace("trolleyTaken=true;trolleyTake.hidden=true;","trolleyTaken=true;document.getElementById('trolley-switch').disabled=true;trolleyTake.hidden=true;")
replace("document.getElementById('trolley-text').textContent='上面这一笼移到桌上，下面仍有下一笼。';","document.getElementById('trolley-text').textContent=activeCart===0?'整笼移到桌上，下一笼继续保留。':'食品和瓷碟一起移到桌上，之前点过的不会撤掉。';")
replace("trolleyCompleteShown=true;servedTrolleyBasket", "trolleyCompleteShown=true;document.getElementById('trolley-switch').disabled=false;servedTrolleyBasket")
s=s.replace("'再挑一笼'","'再挑一份'").replace("' 笼点心。继续选","' 份点心。继续选").replace("' 笼点心。可以继续","' 份点心。可以继续").replace("' 笼点心，点心车下层也保留。'","' 份点心，两辆车的余量也保留。'")
replace("stackController.stacks.forEach(function(stack){cartParts.push({node:stack.root,position:stack.root.getPosition().clone()});});","cartParts=[{node:stackController.carts[0],position:stackController.carts[0].getPosition().clone()}];")
replace("stats.textContent='六款立体点心 · 每摞六笼';","stats.textContent='两辆车 · 十二款立体点心 · 整笼或整碟取餐';")
replace("if (/^cart_(steamer|food)/.test(e.name)) e.enabled=false;\n      else if (/^cart_/.test(e.name)) {","if (/^cart_/.test(e.name)) e.enabled=false;\n      else if (false) {")
replace("ready:!!stackController,tableCount", "ready:!!stackController,activeCart:activeCart,switching:!!cartSwitch,trolleyTime:trolleyTime,tableCount")
replace("source:d.source,slot:d.slot", "source:d.source,container:foods[d.node.foodIndex].container,height:d.node.height,slot:d.slot")
p.write_text(s,encoding="utf-8")
p=BASE/"index.html";s=p.read_text(encoding="utf-8").replace('<button class="book-action secondary" id="trolley-return">','<button class="book-action secondary" id="trolley-switch" hidden>请下一辆点心车</button>\n    <button class="book-action secondary" id="trolley-return">')
s=s.replace('到推车再选一笼','到推车再选一份').replace('继续取一笼','继续选一份')
s=re.sub(r'v=20261130-[^"]+', 'v=two-carts-1',s)
p.write_text(s,encoding="utf-8")
p=BASE/"menu-book-3d.js";s=p.read_text(encoding="utf-8")
s=s.replace("photoImage=null, loaded=false","photoImage=null, foodPhotos=[],loaded=false")
s=s.replace("if(!photoImage)return;","if(foodPhotos[index]){ctx.drawImage(foodPhotos[index],x,y,size,size);return;}if(!photoImage)return;")
s=s.replace("index<3?'蒸笼点心 · 一份':'茶楼小点 · 一份'","foods[index].container==='steamer'?'蒸点车 · 一笼':'煎炸烘焙车 · 一碟'")
s=s.replace("spread?'煎点与甜点':'茗香茶点'","spread<2?'茗香蒸点':'煎炸与烘焙'")
s=s.replace("spread===1","spread===Math.ceil(foods.length/3)-1").replace("spread+delta>1","spread+delta>=Math.ceil(foods.length/3)")
needle="  var atlasImage=new Image();"
s=s.replace(needle,"  foods.forEach(function(food,i){var im=new Image();im.onload=function(){foodPhotos[i]=im;render();};var key='assets/food-'+food.id+'.png';im.src=(window.TEA_ASSET_URLS||{})[key]||key;});\n"+needle)
p.write_text(s,encoding="utf-8")
print("Two-cart experience patched.")

