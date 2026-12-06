// User-built GLBs, two distinct carts, reversible full-serving transfers.
window.loadFoodPropFactory=async function(app,sceneRoot,onProgress){
 var pc=window.pc,foods=window.TEA_FOODS,data=window.TEA_FOOD_MODEL_DATA,cartData=window.TEA_CART_MODEL_DATA,loaded=0;
 async function load(meta){return new Promise(function(resolve,reject){
  var known=app.assets.get((window.TEA_ASSET_IDS||{})[meta.url])||app.assets.find('TwoCart-'+meta.id+'.glb','container')||app.assets.find('TwoCart-Raw-'+meta.id+'.glb','binary');
  var url=known?known.getFileUrl():((window.TEA_ASSET_URLS||{})[meta.url]||encodeURI(meta.url));
  // Decode the embedded GLB materials as a standalone container, avoiding native-import material placeholders.
  if(known)url+=(url.indexOf('?')>=0?'&':'?')+'teahouse_raw=1';
  var raw=new pc.Asset('Runtime_'+meta.id,'container',{url:url},{});app.assets.add(raw);
  raw.once('error',function(err){reject(new Error(meta.id+': '+err));});
  raw.ready(function(a){loaded++;if(onProgress)onProgress(loaded,data.length+2);resolve(a.resource);});app.assets.load(raw);
 });}
 var resources=await Promise.all(data.map(load)),cartResources=await Promise.all(cartData.map(load)),serial=0;
 function bind(model,key){var mapping=(window.TEA_MATERIAL_BINDINGS||{}).dynamic||{},map=mapping[key]||{};
  (function visit(e){if(e.name.indexOf('Stack_detail')===0)e.enabled=false;
   if(e.render){e.render.castShadows=false;e.render.receiveShadows=true;var ids=map[e.name];
    if(ids)e.render.meshInstances.forEach(function(mi,i){var a=app.assets.get(ids[i]);if(a&&a.resource)mi.material=a.resource;});
   }e.children.forEach(visit);
  })(model);
 }
 var bamboo=new pc.StandardMaterial();bamboo.diffuse.set(1,1,1);bamboo.emissive.set(.014,.009,.004);bamboo.shininess=12;
 var bc=document.createElement('canvas');bc.width=256;bc.height=256;var bx=bc.getContext('2d');bx.fillStyle='#d3ad78';bx.fillRect(0,0,256,256);
 for(var line=0;line<256;line++){var tone=Math.sin(line*.71)*9+Math.sin(line*.117)*6;bx.fillStyle='rgba('+(85+tone)+','+(47+tone)+',18,.09)';bx.fillRect(0,line,256,1);}
 for(var seam=0;seam<5;seam++){bx.fillStyle='rgba(70,38,12,.20)';bx.fillRect(seam*58,0,1,256);}
 var bt=new pc.Texture(app.graphicsDevice,{width:256,height:256,mipmaps:true});bt.setSource(bc);bt.addressU=pc.ADDRESS_REPEAT;bt.addressV=pc.ADDRESS_REPEAT;bamboo.diffuseMap=bt;bamboo.cull=pc.CULLFACE_NONE;bamboo.update();
 function ring(profile){var p=[],n=[],uv=[],idx=[],len=profile.length;
  for(var i=0;i<=64;i++)for(var j=0;j<len;j++){var a=i*Math.PI*2/64,prev=profile[(j+len-1)%len],next=profile[(j+1)%len],dr=next[0]-prev[0],dy=next[1]-prev[1],d=Math.hypot(dr,dy)||1;
   p.push(Math.cos(a)*profile[j][0],profile[j][1],Math.sin(a)*profile[j][0]);uv.push(i/64,profile[j][1]/.095);n.push(Math.cos(a)*dy/d,-dr/d,Math.sin(a)*dy/d);
   if(i<64){var k=i*len+j,m=i*len+(j+1)%len;idx.push(k,m,k+len,m,m+len,k+len);}}
  var mesh=new pc.Mesh(app.graphicsDevice);mesh.setPositions(p);mesh.setNormals(n);mesh.setUvs(0,uv);mesh.setIndices(idx);mesh.update(pc.PRIMITIVE_TRIANGLES);return mesh;
 }
 var body=ring([[0,.010],[.098,.010],[.101,.002],[.106,.002],[.108,.008],[.108,.014],[.114,.019],[.114,.079],[.118,.081],[.118,.090],[.115,.095],[.108,.095],[.105,.090],[.105,.027],[.097,.024],[0,.024]]);
 var stripe=ring([[.1135,-.001],[.115,-.001],[.115,.001],[.1135,.001]]);
 var foodMeshes=new Map();
 function foodOnly(source,meta){
  var key=source.id+':'+meta.id;if(foodMeshes.has(key))return foodMeshes.get(key);
  var p=[],n=[],uv=[],ta=[],ix=[],kept=[];source.getPositions(p);source.getNormals(n);source.getUvs(0,uv);source.getIndices(ix);if(source.getTangents)source.getTangents(ta);
  var sx=.215/meta.width,sy=.085/meta.height;
  // Keep the food and central liner, discard each source's differently shaped basket.
  for(var t=0;t<ix.length;t+=3){var cx=0,cy=0,cz=0;
   for(var k=0;k<3;k++){var v=ix[t+k]*3;cx+=p[v]*sx/3;cy+=p[v+1]*sy/3+.008;cz+=p[v+2]*sx/3;}
   if(cx*cx+cz*cz<.100*.100&&cy>.034)kept.push(ix[t],ix[t+1],ix[t+2]);
  }
  var mesh=new pc.Mesh(app.graphicsDevice);mesh.setPositions(p);if(n.length)mesh.setNormals(n);if(uv.length)mesh.setUvs(0,uv);if(ta.length)mesh.setTangents(ta);mesh.setIndices(kept);mesh.update(pc.PRIMITIVE_TRIANGLES);foodMeshes.set(key,mesh);return mesh;
 }
 function band(root,name,mesh){var e=new pc.Entity(name);e.addComponent('render',{meshInstances:[new pc.MeshInstance(mesh,bamboo)],castShadows:false});root.addChild(e);return e;}
 var lidSource=sceneRoot.findByName('cart_steamer_lid_0');
 function create(index,withLid){
  var meta=data[index],food=foods[index],steam=food.container==='steamer',root=new pc.Entity('Food_'+food.id+'_'+(++serial));
  root.foodIndex=index;root.height=steam?.095:meta.height;root.diameter=steam?.236:meta.width;root.hasPhysicalFood=true;root.hasPlate=!steam;
  var model=resources[index].instantiateRenderEntity();model.name='User_'+food.id;root.addChild(model);bind(model,meta.id);
  if(steam){
   model.setLocalScale(.215/meta.width,.085/meta.height,.215/meta.width);model.setLocalPosition(0,.008,0);
   (function crop(e){if(e.render)e.render.meshInstances.forEach(function(mi){mi.mesh=foodOnly(mi.mesh,meta);});e.children.forEach(crop);})(model);
   band(root,'Standard_bamboo_basket',body);
   for(var h=0;h<4;h++){var line=band(root,'Bamboo_band_'+h,stripe);line.setLocalPosition(0,.029+h*.015,0);}
  }
  var lid=null;
  root.setHighDetail=function(high){root.detail=high?'high':'covered';if(steam)model.enabled=high;};
  root.ensureLid=function(){if(!steam||lid||!lidSource)return;lid=lidSource.clone();lid.name='Movable_bamboo_lid';lid.enabled=true;root.addChild(lid);lid.setLocalScale(.215/.26,1,.215/.26);lid.setLocalPosition(0,.103,0);};
  root.setLidOpen=function(v){if(!lid)return;lid.enabled=true;lid.setLocalPosition(v<.45?0:(v-.45)/.55*.15,.103+Math.sin(v*Math.PI)*.15+v*.08,v*.22);if(v>=1)lid.enabled=false;};
  root.parkLid=function(parent){if(!lid)return null;var parked=lid;parent.addChild(lid);lid.enabled=false;lid=null;return parked;};
  if(withLid)root.ensureLid();
  root.meshes=function(){var list=[];(function visit(e){if(!e.enabled)return;if(e.render)list.push.apply(list,e.render.meshInstances);e.children.forEach(visit);})(model);return list;};
  return root;
 }
 return{create:create,resources:resources,height:.095,diameter:.236,geometryStats:function(){return data.map(function(d){return{id:d.id,triangles:d.runtimeTriangles};});},
  createCart:function(i){var root=new pc.Entity('User_cart_'+i),model=cartResources[i].instantiateRenderEntity();root.addChild(model);bind(model,cartData[i].id);if(i===0){var deck=new pc.Entity('Level_serving_deck');var wood=new pc.StandardMaterial();wood.diffuse.set(.24,.13,.065);wood.shininess=12;wood.update();deck.addComponent('render',{type:'box',material:wood,castShadows:false});root.addChild(deck);deck.setLocalScale(.82,.025,.49);deck.setLocalPosition(0,.615,0);}return root;}};
};
window.createSteamerStacks=function(app,factory,count){
 var foods=window.TEA_FOODS,carts=[],stacks=[],step=.094,activeCart=0;
 for(var c=0;c<2;c++){var cart=factory.createCart(c);app.root.addChild(cart);cart.setPosition(1.82,0,-1.35);cart.enabled=c===0;carts.push(cart);}
 foods.forEach(function(food,index){
  var c=food.cart,slot=index%6,steam=c===0,root=new pc.Entity('Trolley_stack_'+food.id);carts[c].addChild(root);
  root.setLocalPosition(steam?(slot%3-1)*.25:0,steam?.626:.49+Math.floor(slot/2)*.23,steam?(Math.floor(slot/3)-.5)*.25:(slot%2===0?.145:-.145));
  var s={root:root,index:index,cart:c,items:[],parkedLids:[]};stacks.push(s);
  var n=steam?count:3;
  for(var level=0;level<n;level++){var item=factory.create(index,steam&&level===n-1);root.addChild(item);item.servingSlot=level;item.setLocalPosition(steam?0:(level-1)*.26,steam?level*step:0,0);item.enabled=true;item.setHighDetail(level===n-1);s.items.push(item);}
 });
 function top(i){var a=stacks[i].items;return a[a.length-1]||null;}
 function expose(i){var item=top(i);if(item){item.enabled=true;item.setHighDetail(true);}}
 return{stacks:stacks,carts:carts,top:top,items:function(i){return stacks[i].items.slice();},
  setActive:function(c){activeCart=c;carts.forEach(function(cart,i){cart.enabled=i===c;});},
  active:function(){return activeCart;},indices:function(){return window.TEA_CARTS[activeCart].indices;},
  counts:function(){return stacks.map(function(s){return s.items.length;});},
  open:function(v){window.TEA_CARTS[activeCart].indices.forEach(function(i){var item=top(i);if(item)item.setLidOpen(v);});},
  take:function(i,picked,anyCart){var s=stacks[i],item=s.cart===1&&s.items.indexOf(picked)>=0?picked:top(i);if(!item||(!anyCart&&s.cart!==activeCart))return null;
   var lid=item.parkLid(s.root);if(lid)s.parkedLids.push(lid);var p=item.getPosition().clone(),r=item.getRotation().clone();
   s.items.splice(s.items.indexOf(item),1);app.root.addChild(item);item.setPosition(p);item.setRotation(r);item.enabled=true;item.setHighDetail(true);expose(i);return item;},
  reserve:function(i){return this.take(i,null,true);},
  returnItem:function(i,item){var s=stacks[i],old=top(i);if(old)old.enabled=true;
   s.root.addChild(item);item.setLocalPosition(s.cart===0?0:(item.servingSlot-1)*.26,s.cart===0?s.items.length*step:0,0);item.setLocalEulerAngles(0,0,0);item.enabled=true;s.items.push(item);expose(i);},
  close:function(){stacks.forEach(function(s){s.parkedLids.forEach(function(e){e.destroy();});s.parkedLids=[];var item=top(s.index);if(item&&s.cart===0){item.ensureLid();item.setLidOpen(0);}});},
  diagnostics:function(){return stacks.map(function(s){var item=top(s.index),p=item&&item.getPosition();return{index:s.index,cart:s.cart,count:s.items.length,topId:item&&item.getGuid(),topPosition:p&&[p.x,p.y,p.z],physical:!!item&&item.hasPhysicalFood,plate:!!item&&item.hasPlate};});}
 };
};

