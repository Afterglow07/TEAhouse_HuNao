// User-built GLBs, two distinct carts, reversible full-serving transfers.
window.loadFoodPropFactory=async function(app,sceneRoot,onProgress){
 var pc=window.pc,foods=window.TEA_FOODS,data=window.TEA_FOOD_MODEL_DATA,cartData=window.TEA_CART_MODEL_DATA,loaded=0;
 async function load(meta){return new Promise(function(resolve,reject){
  var known=app.assets.get((window.TEA_ASSET_IDS||{})[meta.url]);
  if(known&&known.resource){loaded++;if(onProgress)onProgress(loaded,data.length+2);resolve(known.resource);return;}
  app.assets.loadFromUrl((window.TEA_ASSET_URLS||{})[meta.url]||encodeURI(meta.url),'container',function(err,a){if(err){reject(new Error(meta.id+': '+err));return;}loaded++;if(onProgress)onProgress(loaded,data.length+2);resolve(a.resource);});
 });}
 var resources=await Promise.all(data.map(load)),cartResources=await Promise.all(cartData.map(load)),serial=0;
 function bind(model,key){var mapping=(window.TEA_MATERIAL_BINDINGS||{}).dynamic||{},map=mapping[key]||{};
  (function visit(e){if(e.name.indexOf('Stack_detail')===0)e.enabled=false;
   if(e.render){e.render.castShadows=false;e.render.receiveShadows=true;var ids=map[e.name];
    if(ids)e.render.meshInstances.forEach(function(mi,i){var a=app.assets.get(ids[i]);if(a&&a.resource)mi.material=a.resource;});
   }e.children.forEach(visit);
  })(model);
 }
 var bamboo=new pc.StandardMaterial();bamboo.diffuse.set(.56,.36,.17);bamboo.emissive.set(.02,.012,.005);bamboo.shininess=15;bamboo.cull=pc.CULLFACE_NONE;bamboo.update();
 function ring(profile){var p=[],n=[],idx=[],len=profile.length;
  for(var i=0;i<=64;i++)for(var j=0;j<len;j++){var a=i*Math.PI*2/64,prev=profile[(j+len-1)%len],next=profile[(j+1)%len],dr=next[0]-prev[0],dy=next[1]-prev[1],d=Math.hypot(dr,dy)||1;
   p.push(Math.cos(a)*profile[j][0],profile[j][1],Math.sin(a)*profile[j][0]);n.push(Math.cos(a)*dy/d,-dr/d,Math.sin(a)*dy/d);
   if(i<64){var k=i*len+j,m=i*len+(j+1)%len;idx.push(k,m,k+len,m,m+len,k+len);}}
  var mesh=new pc.Mesh(app.graphicsDevice);mesh.setPositions(p);mesh.setNormals(n);mesh.setIndices(idx);mesh.update(pc.PRIMITIVE_TRIANGLES);return mesh;
 }
 var rim=ring([[.105,.083],[.113,.083],[.118,.086],[.118,.092],[.114,.095],[.105,.095],[.102,.091],[.102,.086]]);
 var foot=ring([[.100,0],[.104,0],[.107,.003],[.107,.013],[.103,.016],[.100,.013]]);
 function band(root,name,mesh){var e=new pc.Entity(name);e.addComponent('render',{meshInstances:[new pc.MeshInstance(mesh,bamboo)],castShadows:false});root.addChild(e);}
 var lidSource=sceneRoot.findByName('cart_steamer_lid_0');
 function create(index,withLid){
  var meta=data[index],food=foods[index],steam=food.container==='steamer',root=new pc.Entity('Food_'+food.id+'_'+(++serial));
  root.foodIndex=index;root.height=steam?.095:meta.height;root.diameter=steam?.236:meta.width;root.hasPhysicalFood=true;root.hasPlate=!steam;
  var model=resources[index].instantiateRenderEntity();model.name='User_'+food.id;root.addChild(model);bind(model,meta.id);
  if(steam){model.setLocalScale(.215/meta.width,.085/meta.height,.215/meta.width);model.setLocalPosition(0,.008,0);band(root,'Steamer_rim',rim);band(root,'Steamer_foot',foot);}
  var lid=null;
  root.setHighDetail=function(high){root.detail=high?'high':'covered';};
  root.ensureLid=function(){if(!steam||lid||!lidSource)return;lid=lidSource.clone();lid.name='Movable_bamboo_lid';lid.enabled=true;root.addChild(lid);lid.setLocalScale(.215/.26,1,.215/.26);lid.setLocalPosition(0,.103,0);};
  root.setLidOpen=function(v){if(!lid)return;lid.enabled=true;lid.setLocalPosition(v<.45?0:(v-.45)/.55*.15,.103+Math.sin(v*Math.PI)*.15+v*.08,v*.22);if(v>=1)lid.enabled=false;};
  root.parkLid=function(parent){if(!lid)return null;var parked=lid;parent.addChild(lid);lid.enabled=false;lid=null;return parked;};
  if(withLid)root.ensureLid();
  root.meshes=function(){var list=[];(function visit(e){if(!e.enabled)return;if(e.render)list.push.apply(list,e.render.meshInstances);e.children.forEach(visit);})(model);return list;};
  return root;
 }
 return{create:create,resources:resources,height:.095,diameter:.236,geometryStats:function(){return data.map(function(d){return{id:d.id,triangles:d.runtimeTriangles};});},
  createCart:function(i){var root=new pc.Entity('User_cart_'+i),model=cartResources[i].instantiateRenderEntity();root.addChild(model);bind(model,cartData[i].id);return root;}};
};
window.createSteamerStacks=function(app,factory,count){
 var foods=window.TEA_FOODS,carts=[],stacks=[],step=.094,activeCart=0;
 for(var c=0;c<2;c++){var cart=factory.createCart(c);app.root.addChild(cart);cart.setPosition(1.30,0,-1);cart.enabled=c===0;carts.push(cart);}
 foods.forEach(function(food,index){
  var c=food.cart,slot=index%6,steam=c===0,root=new pc.Entity('Trolley_stack_'+food.id);carts[c].addChild(root);
  root.setLocalPosition((slot%3-1)*.25,steam?.80:(slot<3?.50:.82),steam?(Math.floor(slot/3)-.5)*.25:0);
  var s={root:root,index:index,cart:c,items:[],parkedLids:[]};stacks.push(s);
  var n=steam?count:3;
  for(var level=0;level<n;level++){var item=factory.create(index,steam&&level===n-1);root.addChild(item);item.setLocalPosition(0,steam?level*step:0,0);item.enabled=steam||level===n-1;item.setHighDetail(level===n-1);s.items.push(item);}
 });
 function top(i){var a=stacks[i].items;return a[a.length-1]||null;}
 function expose(i){var item=top(i);if(item){item.enabled=true;item.setHighDetail(true);}}
 return{stacks:stacks,carts:carts,top:top,
  setActive:function(c){activeCart=c;carts.forEach(function(cart,i){cart.enabled=i===c;});},
  active:function(){return activeCart;},indices:function(){return window.TEA_CARTS[activeCart].indices;},
  counts:function(){return stacks.map(function(s){return s.items.length;});},
  open:function(v){window.TEA_CARTS[activeCart].indices.forEach(function(i){var item=top(i);if(item)item.setLidOpen(v);});},
  take:function(i){var s=stacks[i],item=top(i);if(!item||s.cart!==activeCart)return null;
   var lid=item.parkLid(s.root);if(lid)s.parkedLids.push(lid);var p=item.getPosition().clone(),r=item.getRotation().clone();
   s.items.pop();app.root.addChild(item);item.setPosition(p);item.setRotation(r);item.enabled=true;item.setHighDetail(true);expose(i);return item;},
  returnItem:function(i,item){var s=stacks[i],old=top(i);if(old&&s.cart===1)old.enabled=false;
   s.root.addChild(item);item.setLocalPosition(0,s.cart===0?s.items.length*step:0,0);item.setLocalEulerAngles(0,0,0);item.enabled=true;s.items.push(item);expose(i);},
  close:function(){stacks.forEach(function(s){s.parkedLids.forEach(function(e){e.destroy();});s.parkedLids=[];var item=top(s.index);if(item&&s.cart===0){item.ensureLid();item.setLidOpen(0);}});},
  diagnostics:function(){return stacks.map(function(s){var item=top(s.index),p=item&&item.getPosition();return{index:s.index,cart:s.cart,count:s.items.length,topId:item&&item.getGuid(),topPosition:p&&[p.x,p.y,p.z],physical:!!item&&item.hasPhysicalFood,plate:!!item&&item.hasPlate};});}
 };
};

