/* Shared runtime geometry, static placements and click-only picking. No bird asset. */
window.createTeaDecor=async function(ctx){
 'use strict';
 var app=ctx.app,scene=ctx.root,camera=ctx.camera,layout=window.TEAHOUSE_LAYOUT,items=[],resources={};
 var definitions=[['window',6],['gate',1],['fan',2],['cabinet',1],['tablets',1],['plaque',1],['screen',1],['scroll',1],['relief',1]];
 var root=new pc.Entity('DecorIntegration_v9');app.root.addChild(root);
 function walk(e,fn){fn(e);e.children.forEach(function(c){walk(c,fn);});}
 function hide(e){if(!e)return;walk(e,function(c){if(c.render)c.render.batchGroupId=-1;});e.enabled=false;}
 await Promise.all(definitions.map(function(d){return new Promise(function(resolve,reject){var key='../output/decor-exploration-v9/models/'+d[0]+'.glb',url=(window.TEA_ASSET_URLS||{})[key]||encodeURI(key);var asset=new pc.Asset('DecorRuntime_'+d[0],'container',{url:url+(url.includes('?')?'&':'?')+'decor_raw=1'});asset.once('error',reject);asset.ready(function(a){resources[d[0]]=a.resource;resolve();});app.assets.add(asset);app.assets.load(asset);});}));
 walk(scene,function(e){if(/^(heritage_left_window_|tea_cabinet_|cabinet_door_panel|cabinet_brass_handle|tea_canister_|right_wall_art_|art_horizontal_frame|art_vertical_frame|shop_sign_|fan_|plant_back_right)/.test(e.name)||/bird|鸟笼/i.test(e.name))hide(e);});
 if(app.batcher)app.batcher.generate([7]);
 function meshes(e){var a=[];walk(e,function(n){if(n.enabled&&n.render)a.push.apply(a,n.render.meshInstances);});return a;}
 function add(id,x,y,z,angle){var e=resources[id].instantiateRenderEntity();e.name='Explore_'+id+'_'+items.length;e.setPosition(x,y,z);e.setEulerAngles(0,angle||0,0);root.addChild(e);var m=meshes(e);m.forEach(function(mi){mi.castShadow=id==='cabinet'||id==='screen';mi.receiveShadow=false;});items.push({id:id,node:e,meshes:m});return e;}
 [1.20,-.15,-1.50,-2.85,-4.20,-5.55].forEach(function(z){add('window',-1.25,.94,z,90);});
 add('gate',1.80,0,2.15,180);
 add('fan',1.30,2.61,-1.15,0);add('fan',1.30,2.61,-4.35,0);
 add('cabinet',1.75,0,-6.27,0);
 add('tablets',4.87,1.32,.68,-90);
 add('plaque',1.75,2.62,-6.43,0);
 add('screen',4.22,0,-5.80,0);
 add('scroll',4.86,1.24,-.85,-90);
 add('relief',4.86,1.42,-3.65,-90);
 var wallMat=new pc.StandardMaterial();wallMat.diffuse.set(.75,.69,.57);wallMat.useMetalness=true;wallMat.metalness=0;wallMat.shininess=2;wallMat.update();
 var wall=new pc.Entity('New_window_wall_backing');wall.addComponent('render',{type:'box',material:wallMat,castShadows:false});wall.setLocalScale(.06,3.10,8.85);wall.setPosition(-1.35,1.55,-2.2);root.addChild(wall);
 // Small independent jars reuse one mesh rather than adding further generated assets.
 var jarMat=new pc.StandardMaterial();jarMat.diffuse.set(.22,.36,.24);jarMat.shininess=25;jarMat.update();
 for(var row=0;row<3;row++)for(var col=0;col<5;col++){var jar=new pc.Entity('Cabinet_celadon_jar');jar.addComponent('render',{type:'cylinder',material:jarMat,castShadows:false});jar.setLocalScale(.12,.16,.12);jar.setPosition(.95+col*.40,.99+row*.40,-6.13);root.addChild(jar);}
 // Correct lettering remains an editable texture, separate from generated GLB text.
 var c=document.createElement('canvas');c.width=1024;c.height=256;var g=c.getContext('2d');g.fillStyle='#cbb57b';g.font='bold 148px KaiTi,SimSun,serif';g.textAlign='center';g.textBaseline='middle';g.fillText('胡闹茶楼',512,133);
 var t=new pc.Texture(app.graphicsDevice,{mipmaps:true});t.setSource(c);var signMat=new pc.StandardMaterial();signMat.diffuseMap=t;signMat.emissiveMap=t;signMat.emissive.set(.45,.45,.45);signMat.opacityMap=t;signMat.opacityMapChannel='a';signMat.blendType=pc.BLEND_NORMAL;signMat.cull=pc.CULLFACE_NONE;signMat.update();
 var letters=new pc.Entity('Shop_sign_correct_letters');letters.addComponent('render',{type:'plane',material:signMat,castShadows:false});letters.setLocalScale(1.80,1,.34);letters.setEulerAngles(90,0,0);letters.setPosition(1.75,2.86,-6.385);root.addChild(letters);
 var tileMat=new pc.StandardMaterial();tileMat.diffuse.set(.85,.8,.7);tileMat.shininess=2;tileMat.update();
 [-1.02,4.72].forEach(function(x){var e=new pc.Entity('Flower_tile_border');e.addComponent('render',{type:'box',material:tileMat,castShadows:false});e.setLocalScale(.28,.005,8.4);e.setPosition(x,.018,-2.2);root.addChild(e);items.push({id:'tile',node:e,meshes:meshes(e)});});
 var tileKey='../output/teahouse-decor-references-v2-20261203/02-花砖材质-无需建模/08-花阶砖-平铺材质.png';app.assets.loadFromUrl((window.TEA_ASSET_URLS||{})[tileKey]||encodeURI(tileKey),'texture',function(err,a){if(err)return;a.resource.addressU=pc.ADDRESS_REPEAT;a.resource.addressV=pc.ADDRESS_REPEAT;tileMat.diffuseMap=a.resource;tileMat.diffuseMapTiling.set(1,22);tileMat.update();app.renderNextFrame=true;});
 var parkedIndex=layout.colliders.findIndex(function(c){return c.name==='dim_sum_cart';});if(parkedIndex>=0)layout.colliders.splice(parkedIndex,1);
  var cabinet=layout.colliders.find(function(c){return c.name==='tea_cabinet';});if(cabinet)Object.assign(cabinet,{minX:.675,maxX:2.825,minZ:-6.52,maxZ:-6.02});
 layout.colliders.push({name:'decor-screen',minX:3.82,maxX:4.62,minZ:-5.95,maxZ:-5.65});
 var group=app.batcher.addGroup('DecorStatic',false,8);walk(root,function(e){if(e.render)e.render.batchGroupId=group.id;});app.batcher.generate([group.id]);
  app.scene.ambientLight=new pc.Color(.38,.35,.30);app.scene.exposure=1.12;app.renderNextFrame=true;
 function pick(clientX,clientY){var canvas=app.graphicsDevice.canvas,r=canvas.getBoundingClientRect(),o=camera.getPosition().clone(),end=camera.camera.screenToWorld(clientX-r.left,clientY-r.top,100),ray=new pc.Ray(o,end.sub(o).normalize()),hit=new pc.Vec3(),best=null;
  items.forEach(function(item){item.meshes.forEach(function(mi){if(mi.aabb.intersectsRay(ray,hit)){var d=o.distance(hit);if(d<10&&(!best||d<best.distance))best={id:item.id,distance:d};}});});
  if(!best)return false;
  // Check the wall planes before accepting a hit on the far side of the room.
  var blocked=false;walk(scene,function(e){if(blocked||!e.enabled||!e.render)return;if(!/wall|column|ceiling|table_set|chair/.test(e.name))return;e.render.meshInstances.forEach(function(mi){if(mi.aabb.intersectsRay(ray,hit)&&o.distance(hit)+.08<best.distance)blocked=true;});});
  if(blocked)return false;return TeaDecorKnowledge.open(best.id);
 }
 window.TeaDecorAssets={ready:true,pick:pick,root:root,items:items,diagnostics:function(){return items.map(function(i){var p=i.node.getPosition();return{id:i.id,name:i.node.name,position:[p.x,p.y,p.z],triangles:i.meshes.reduce(function(n,mi){return n+mi.mesh.primitive[0].count/3;},0)};});}};
 document.dispatchEvent(new CustomEvent('teahouse:decor-ready'));return window.TeaDecorAssets;
};
