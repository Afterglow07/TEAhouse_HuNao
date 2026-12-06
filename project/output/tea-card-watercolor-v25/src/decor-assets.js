/* Shared runtime geometry, static placements and click-only picking. No bird asset. */
window.createTeaDecor=async function(ctx){
 'use strict';
 var app=ctx.app,scene=ctx.root,camera=ctx.camera,layout=window.TEAHOUSE_LAYOUT,items=[],resources={};
 var definitions=[['window',6],['gate',1],['fan',2],['cabinet',1],['tablets',1],['plaque',1],['screen',1],['scroll',1],['relief',1],['teapot',6],['teacup',12],['canister',5],['bonsai',2]];
 var root=new pc.Entity('DecorIntegration_v10');app.root.addChild(root);
 function walk(e,fn){fn(e);e.children.forEach(function(c){walk(c,fn);});}
 function hide(e){if(!e)return;walk(e,function(c){if(c.render)c.render.batchGroupId=-1;});e.enabled=false;}
 await Promise.all(definitions.map(function(d){return new Promise(function(resolve,reject){var key=(['teapot','teacup','canister','bonsai'].indexOf(d[0])>=0?'../output/tea-card-watercolor-v25/models/':'../output/decor-exploration-v9/models/')+d[0]+'.glb',url=(window.TEA_ASSET_URLS||{})[key]||encodeURI(key);var asset=new pc.Asset('DecorRuntime_'+d[0],'container',{url:url+(url.includes('?')?'&':'?')+'decor_raw=1'});asset.once('error',reject);asset.ready(function(a){resources[d[0]]=a.resource;resolve();});app.assets.add(asset);app.assets.load(asset);});}));
 walk(scene,function(e){if(/^(heritage_left_window_|tea_cabinet_|cabinet_door_panel|cabinet_brass_handle|tea_canister_|right_wall_art_|art_horizontal_frame|art_vertical_frame|shop_sign_|fan_|heritage_front_entry|architecture_front_extension|plant_|teapot_|tea_cup_|tea_liquor_|tea_tray_)/.test(e.name)||/bird|鸟笼/i.test(e.name))hide(e);});
 if(app.batcher)app.batcher.generate([7]);
 function meshes(e){var a=[];walk(e,function(n){if(n.enabled&&n.render)a.push.apply(a,n.render.meshInstances);});return a;}
 function add(id,x,y,z,angle){var e=resources[id].instantiateRenderEntity();e.name='Explore_'+id+'_'+items.length;e.setPosition(x,y,z);e.setEulerAngles(0,angle||0,0);root.addChild(e);var m=meshes(e);m.forEach(function(mi){mi.castShadow=id==='cabinet'||id==='screen';mi.receiveShadow=false;});items.push({id:id,node:e,meshes:m});return e;}
 [1.20,-.15,-1.50,-2.85,-4.20,-5.55].forEach(function(z){add('window',-1.25,.94,z,90);});
 add('gate',1.82,0,2.12,180);
 // The lattice door is installed in a complete entrance, rather than overlaid on the old arch.
 var originalWall=scene.findByName('architecture_back_plaster'),originalTile=scene.findByName('architecture_back_tile');
 var entryWallMat=originalWall&&originalWall.render?originalWall.render.meshInstances[0].material.clone():new pc.StandardMaterial();entryWallMat.diffuse.set(.75,.69,.57);entryWallMat.shininess=2;entryWallMat.update();
 var entryWood=new pc.StandardMaterial();entryWood.diffuse.set(.19,.085,.035);entryWood.shininess=12;entryWood.update();
 var entryTile=originalTile&&originalTile.render?originalTile.render.meshInstances[0].material.clone():new pc.StandardMaterial();entryTile.diffuse.set(.55,.65,.55);entryTile.diffuseMapTiling.set(3.5,1.4);entryTile.shininess=15;entryTile.update();
 function entryBox(name,pos,size,mat){var e=new pc.Entity(name);e.addComponent('render',{type:'box',material:mat,castShadows:false});root.addChild(e);e.setPosition.apply(e,pos);e.setLocalScale.apply(e,size);return e;}
 entryBox('Entrance_left_plaster',[-.09,1.55,2.23],[2.52,3.10,.10],entryWallMat);
 entryBox('Entrance_right_plaster',[3.735,1.55,2.23],[2.53,3.10,.10],entryWallMat);
 entryBox('Entrance_lintel_plaster',[1.82,2.79,2.23],[1.30,.62,.10],entryWallMat);
 entryBox('Entrance_left_tiles',[-.09,.47,2.16],[2.52,.94,.045],entryTile);
 entryBox('Entrance_right_tiles',[3.735,.47,2.16],[2.53,.94,.045],entryTile);
 [1.17,2.47].forEach(function(x){entryBox('Entrance_wood_jamb',[x,1.21,2.13],[.11,2.42,.16],entryWood);});
 entryBox('Entrance_wood_header',[1.82,2.43,2.13],[1.52,.13,.18],entryWood);
 entryBox('Entrance_recessed_inner_door',[1.82,1.19,2.35],[1.28,2.38,.055],entryWood);
 entryBox('Entrance_threshold',[1.82,.025,2.12],[1.35,.05,.24],entryWood);
 add('fan',1.30,2.61,-1.15,0);add('fan',1.30,2.61,-4.35,0);
 add('cabinet',1.75,0,-6.27,0);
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
 [[1.03, 1.00786, 1], [1.73, 1.00789, 0.9], [2.42, 1.00787, 1.05], [1.03, 1.40254, 0.88], [2.42, 1.7513, 1]].forEach(function(p){prop('canister',p[0],p[1],-6.18,0,p[2]);});
 var standMat=new pc.StandardMaterial();standMat.diffuse.set(.22,.12,.065);standMat.shininess=10;standMat.update();
 [[4.48,1.47],[-.90,-5.90]].forEach(function(p){
   var e=new pc.Entity('Bonsai_low_wood_stand');e.addComponent('render',{type:'box',material:standMat,castShadows:false});root.addChild(e);e.setLocalScale(.47,.32,.39);e.setPosition(p[0],.16,p[1]);
   prop('bonsai',p[0],.32,p[1],0,1);
 });

 var tablets=add('tablets',4.87,1.32,.68,-90);
 add('plaque',1.75,2.62,-6.43,0);
 add('screen',3.26,0,1.92,0);
 add('scroll',4.86,1.24,-.85,-90);
 add('relief',4.86,1.42,-3.65,-90);
 var wallMat=new pc.StandardMaterial();wallMat.diffuse.set(.75,.69,.57);wallMat.useMetalness=true;wallMat.metalness=0;wallMat.shininess=2;wallMat.update();
 var wall=new pc.Entity('New_window_wall_backing');wall.addComponent('render',{type:'box',material:wallMat,castShadows:false});wall.setLocalScale(.06,3.10,8.85);wall.setPosition(-1.35,1.55,-2.2);root.addChild(wall);
 // Correct lettering remains an editable texture, separate from generated GLB text.
 var c=document.createElement('canvas');c.width=1024;c.height=256;var g=c.getContext('2d');g.fillStyle='#cbb57b';g.font='bold 148px KaiTi,SimSun,serif';g.textAlign='center';g.textBaseline='middle';g.fillText('胡闹茶楼',512,133);
 var t=new pc.Texture(app.graphicsDevice,{mipmaps:true});t.setSource(c);var signMat=new pc.StandardMaterial();signMat.diffuseMap=t;signMat.emissiveMap=t;signMat.emissive.set(.45,.45,.45);signMat.opacityMap=t;signMat.opacityMapChannel='a';signMat.blendType=pc.BLEND_NORMAL;signMat.cull=pc.CULLFACE_NONE;signMat.update();
 var letters=new pc.Entity('Shop_sign_correct_letters');letters.addComponent('render',{type:'plane',material:signMat,castShadows:false});letters.setLocalScale(1.80,1,.34);letters.setEulerAngles(90,0,0);letters.setPosition(1.75,2.86,-6.385);root.addChild(letters);
 // Six editable dish labels on the existing water-sign boards; catalogue is the source.
 var tabletFoods=[0,1,2,4,6,7],tc=document.createElement('canvas');tc.width=1536;tc.height=1536;var tg=tc.getContext('2d');
 tg.fillStyle='#f1dda3';tg.textAlign='center';tg.textBaseline='middle';tg.font='bold 112px KaiTi,SimSun,serif';
 tabletFoods.forEach(function(index,col){var chars=Array.from(TEA_FOODS[index].name);chars.forEach(function(ch,row){tg.fillText(ch,128+col*256,400+row*155);});});
 var tt=new pc.Texture(app.graphicsDevice,{mipmaps:true});tt.setSource(tc);var tm=new pc.StandardMaterial();tm.name='Water_sign_menu_lettering';tm.diffuseMap=tt;tm.emissiveMap=tt;tm.emissive.set(.32,.32,.32);tm.opacityMap=tt;tm.opacityMapChannel='a';tm.blendType=pc.BLEND_NORMAL;tm.depthWrite=false;tm.cull=pc.CULLFACE_NONE;tm.update();
 var words=new pc.Entity('Water_sign_dish_names');words.addComponent('render',{type:'plane',material:tm,castShadows:false});tablets.addChild(words);words.setLocalScale(.70,1,.70);words.setLocalEulerAngles(90,0,0);words.setLocalPosition(0,.40,.033);words.dishNames=tabletFoods.map(function(i){return TEA_FOODS[i].name;});
 // Reuse the actual floor mesh and its physical UVs: one repeat per 40 cm.
 var tileMat=new pc.StandardMaterial();tileMat.name='Full_floor_flower_tiles';tileMat.diffuse.set(1,1,1);tileMat.shininess=2;tileMat.diffuseMapTiling.set(5,5);tileMat.update();
 var floor=scene.findByName('architecture_floor');if(!floor||!floor.render)throw new Error('Missing architecture floor');
 floor.render.meshInstances.forEach(function(mi){mi.material=tileMat;mi.castShadow=false;});
 items.push({id:'tile',node:floor,meshes:meshes(floor)});
 if(app.batcher)app.batcher.generate([7]);
 var tileKey='../output/teahouse-decor-references-v2-20261203/02-花砖材质-无需建模/08-花阶砖-平铺材质.png';app.assets.loadFromUrl((window.TEA_ASSET_URLS||{})[tileKey]||encodeURI(tileKey),'texture',function(err,a){if(err){console.error('Floor tile texture failed',err);return;}a.resource.addressU=pc.ADDRESS_REPEAT;a.resource.addressV=pc.ADDRESS_REPEAT;a.resource.anisotropy=Math.min(8,app.graphicsDevice.maxAnisotropy||1);tileMat.diffuseMap=a.resource;tileMat.update();app.renderNextFrame=true;});
 var parkedIndex=layout.colliders.findIndex(function(c){return c.name==='dim_sum_cart';});if(parkedIndex>=0)layout.colliders.splice(parkedIndex,1);
  var cabinet=layout.colliders.find(function(c){return c.name==='tea_cabinet';});if(cabinet)Object.assign(cabinet,{minX:.675,maxX:2.825,minZ:-6.52,maxZ:-6.02});
 layout.colliders.push({name:'decor-screen',minX:2.86,maxX:3.66,minZ:1.77,maxZ:2.07});
 // Furniture shares knowledge by category; every physical seat remains clickable.
 walk(scene,function(e){if(/^table_set_\d+$/.test(e.name)||/^chair.*_set_\d+$/.test(e.name))items.push({id:e.name.indexOf('chair')===0?'chair':'table',node:e,meshes:meshes(e)});});
 var group=app.batcher.addGroup('DecorStatic',false,8);walk(root,function(e){if(e.render)e.render.batchGroupId=group.id;});app.batcher.generate([group.id]);
  app.scene.ambientLight=new pc.Color(.38,.35,.30);app.scene.exposure=1.12;app.renderNextFrame=true;

 // A cabinet's enclosing box covers empty shelves too. Resolve its actual triangles
 // only when clicked, so jars inside an opening are not intercepted by empty space.
 var pickGeometry=new Map();
 function cabinetDistance(mi,ray){
  var mesh=mi.mesh,data=pickGeometry.get(mesh.id);
  if(!data){data={p:[],ix:[]};mesh.getPositions(data.p);mesh.getIndices(data.ix);pickGeometry.set(mesh.id,data);}
  var inv=mi.node.getWorldTransform().clone().invert(),o=inv.transformPoint(ray.origin),d=inv.transformVector(ray.direction),p=data.p,ix=data.ix,best=Infinity;
  for(var k=0;k<ix.length;k+=3){
   var a=ix[k]*3,b=ix[k+1]*3,c=ix[k+2]*3,e1x=p[b]-p[a],e1y=p[b+1]-p[a+1],e1z=p[b+2]-p[a+2],e2x=p[c]-p[a],e2y=p[c+1]-p[a+1],e2z=p[c+2]-p[a+2];
   var hx=d.y*e2z-d.z*e2y,hy=d.z*e2x-d.x*e2z,hz=d.x*e2y-d.y*e2x,det=e1x*hx+e1y*hy+e1z*hz;if(Math.abs(det)<1e-9)continue;
   var sx=o.x-p[a],sy=o.y-p[a+1],sz=o.z-p[a+2],u=(sx*hx+sy*hy+sz*hz)/det;if(u<0||u>1)continue;
   var qx=sy*e1z-sz*e1y,qy=sz*e1x-sx*e1z,qz=sx*e1y-sy*e1x,v=(d.x*qx+d.y*qy+d.z*qz)/det;if(v<0||u+v>1)continue;
   var t=(e2x*qx+e2y*qy+e2z*qz)/det;if(t>0&&t<best)best=t;
  }return best;
 }
 function pick(clientX,clientY){var canvas=app.graphicsDevice.canvas,r=canvas.getBoundingClientRect(),o=camera.getPosition().clone(),end=camera.camera.screenToWorld(clientX-r.left,clientY-r.top,100),ray=new pc.Ray(o,end.sub(o).normalize()),hit=new pc.Vec3(),best=null;
  items.forEach(function(item){item.meshes.forEach(function(mi){if(mi.aabb.intersectsRay(ray,hit)){var d=item.id==='cabinet'?cabinetDistance(mi,ray):o.distance(hit);if(d<10&&(!best||d<best.distance))best={id:item.id,item:item,distance:d};}});});
  if(!best)return false;
  // Check the wall planes before accepting a hit on the far side of the room.
  var blocked=false;for(var bi=0;bi<blockers.length&&!blocked;bi++){var bm=blockers[bi];if(best.item.meshes.indexOf(bm)<0&&bm.aabb.intersectsRay(ray,hit)&&o.distance(hit)+.08<best.distance)blocked=true;}
  if(blocked)return false;return TeaDecorKnowledge.open(best.id);
 }
 var markers=document.createElement('div');markers.id='knowledge-markers';document.body.appendChild(markers);
 function register(item){if(['teapot','teacup','canister','bonsai'].indexOf(item.id)>=0&&newProps.find(function(p){return p.id===item.id;})!==item)return;if(!item.meshes.length)return;if((item.id==='chair'&&item.node.name!=='chair_set_3')||(item.id==='table'&&item.node.name!=='table_set_3')||(item.id==='window'&&item.node.name!=='Explore_window_2'))return;var box=item.meshes[0].aabb.clone();item.meshes.slice(1).forEach(function(m){box.add(m.aabb);});item.anchor=box.center.clone();if(item.id==='cabinet'){item.anchor.set(1.73,.56,-6.00);}if(item.id==='chair')item.anchor.y=box.getMax().y-.13;if(item.id==='table'){item.anchor.y=box.getMax().y+.025;item.anchor.x+=.25;}var b=document.createElement('button');b.className='knowledge-marker';b.hidden=true;b.dataset.knowledge=item.id;b.setAttribute('aria-label','了解'+TEA_DECOR_CONTENT[item.id].name);b.innerHTML='<span></span><small>'+TEA_DECOR_CONTENT[item.id].name+'</small>';b.onclick=function(e){e.stopPropagation();TeaDecorKnowledge.open(item.id);};markers.appendChild(b);item.marker=b;}
 items.forEach(register);
 function registerDish(node){if(items.some(function(i){return i.node===node;}))return;var item={id:'dish-'+TEA_FOODS[node.foodIndex].id,node:node,meshes:meshes(node)};items.push(item);register(item);}
 function syncMarkerLayer(){markers.hidden=!document.body.classList.contains('free-roam')||TeaDecorKnowledge.active||!!(window.TeaExploration&&TeaExploration.active);app.renderNextFrame=true;}
 ['teahouse:decor-open','teahouse:decor-close','teahouse:explore-open','teahouse:explore-close'].forEach(function(name){document.addEventListener(name,syncMarkerLayer);});
 new MutationObserver(syncMarkerLayer).observe(document.body,{attributes:true,attributeFilter:['class']});
 syncMarkerLayer();
 var blockers=[];walk(scene,function(e){if(e.enabled&&e.render&&/wall|column|table_set|chair/.test(e.name))blockers.push.apply(blockers,e.render.meshInstances);});
 var point=new pc.Vec3(),lastMarkerView='',markerDirty=true;
 ['teahouse:decor-open','teahouse:decor-close','teahouse:explore-open','teahouse:explore-close','teahouse:dish-served'].forEach(function(n){document.addEventListener(n,function(){markerDirty=true;});});
 // Project after the camera update, on the same frame that draws the scene.
 app.on('prerender',function(){
  var show=window.TeaVisit&&TeaVisit.state.free&&!TeaDecorKnowledge.active&&!(window.TeaExploration&&TeaExploration.active),rect=app.graphicsDevice.canvas.getBoundingClientRect(),origin=camera.getPosition();
  var viewKey=[show,rect.width,rect.height,origin.x,origin.y,origin.z,camera.forward.x,camera.forward.y,camera.forward.z,items.length].join(',');if(!markerDirty&&viewKey===lastMarkerView)return;markerDirty=false;lastMarkerView=viewKey;
  var occupied=[];items.forEach(function(i){var b=i.marker;if(!b)return;if(!show||!i.node.enabled||!i.meshes.length){b.hidden=true;return;}
   var a=i.anchor;
   var distance=origin.distance(a);if(distance>7||distance<.18){b.hidden=true;return;}
   camera.camera.worldToScreen(a,point);if(point.z<=0||point.x<24||point.x>rect.width-24||point.y<100||point.y>rect.height-24){b.hidden=true;return;}
   var ray=new pc.Ray(origin,a.clone().sub(origin).normalize()),hit=new pc.Vec3(),blocked=false;
   for(var n=0;n<blockers.length&&!blocked;n++){var m=blockers[n];if(i.meshes.indexOf(m)<0&&m.aabb.intersectsRay(ray,hit)&&origin.distance(hit)+.08<distance)blocked=true;}
   if(!blocked&&occupied.some(function(p){return Math.hypot(p.x-point.x,p.y-point.y)<46;}))blocked=true;
   b.hidden=blocked;if(!blocked){occupied.push({x:point.x,y:point.y});b.style.left=(rect.left+point.x)+'px';b.style.top=(rect.top+point.y)+'px';}
  });
 });
 window.TeaDecorAssets={ready:true,pick:pick,registerDish:registerDish,root:root,items:items,newProps:newProps,diagnostics:function(){return items.map(function(i){var p=i.node.getPosition();return{id:i.id,name:i.node.name,position:[p.x,p.y,p.z],triangles:i.meshes.reduce(function(n,mi){return n+mi.mesh.primitive[0].count/3;},0)};});}};
 document.dispatchEvent(new CustomEvent('teahouse:decor-ready'));return window.TeaDecorAssets;
};
