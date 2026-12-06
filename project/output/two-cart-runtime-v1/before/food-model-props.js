// Full steamer-and-food GLBs made by the user; source files remain untouched.
window.loadFoodPropFactory=async function(app,sceneRoot,onProgress){
  var pc=window.pc,foods=window.TEA_FOODS,data=window.TEA_FOOD_MODEL_DATA,loaded=0;
  var resources=await Promise.all(data.map(function(meta){return new Promise(function(resolve,reject){
    var known=app.assets.get((window.TEA_ASSET_IDS||{})[meta.url]);
    if(known&&known.resource){loaded++;if(onProgress)onProgress(loaded,data.length);resolve(known.resource);return;}
    var url=(window.TEA_ASSET_URLS||{})[meta.url]||encodeURI(meta.url);
    app.assets.loadFromUrl(url,'container',function(err,asset){
      if(err){reject(new Error(foods[data.indexOf(meta)].name+'模型加载失败：'+err));return;}
      loaded++;if(onProgress)onProgress(loaded,data.length);resolve(asset.resource);
    });
  });}));
  var lidSource=sceneRoot.findByName('cart_steamer_lid_0'),serial=0,shellCache=new Map(),shellStats=[];
  function outsideMesh(source,index){
    if(shellCache.has(source.id))return shellCache.get(source.id);
    var positions=[],normals=[],uvs=[],tangents=[],indices=[],kept=[];
    source.getPositions(positions);source.getNormals(normals);source.getUvs(0,uvs);source.getIndices(indices);
    if(source.getTangents)source.getTangents(tangents);
    // Covered tiers expose only their original outer wall. Keep those exact vertices/UVs;
    // do not use the old 3k decimation or replace the user's textured basket.
    var radius=data[index].width*.39,r2=radius*radius;
    for(var i=0;i<indices.length;i+=3){
      var keep=false;
      for(var j=0;j<3;j++){var k=indices[i+j]*3;if(positions[k]*positions[k]+positions[k+2]*positions[k+2]>=r2){keep=true;break;}}
      if(keep)kept.push(indices[i],indices[i+1],indices[i+2]);
    }
    var shell=new pc.Mesh(app.graphicsDevice);shell.setPositions(positions);
    if(normals.length)shell.setNormals(normals);if(uvs.length)shell.setUvs(0,uvs);if(tangents.length)shell.setTangents(tangents);
    shell.setIndices(kept);shell.update(pc.PRIMITIVE_TRIANGLES);
    shellCache.set(source.id,shell);shellStats.push({food:foods[index].id,fullTriangles:indices.length/3,coveredTriangles:kept.length/3});return shell;
  }
  var diameter=.215,bodyHeight=.085,height=.095;
  var bamboo=new pc.StandardMaterial();bamboo.diffuse.set(.56,.36,.17);bamboo.emissive.set(.035,.022,.008);bamboo.shininess=25;bamboo.cull=pc.CULLFACE_NONE;bamboo.update();
  function ringMesh(profile){
    var positions=[],normals=[],indices=[],segments=64,length=profile.length;
    for(var i=0;i<=segments;i++)for(var j=0;j<length;j++){
      var angle=i*Math.PI*2/segments,a=profile[(j+length-1)%length],b=profile[(j+1)%length],dr=b[0]-a[0],dy=b[1]-a[1],n=Math.hypot(dr,dy)||1;
      positions.push(Math.cos(angle)*profile[j][0],profile[j][1],Math.sin(angle)*profile[j][0]);normals.push(Math.cos(angle)*dy/n,-dr/n,Math.sin(angle)*dy/n);
      if(i<segments){var next=(j+1)%length,k=i*length+j,m=i*length+next;indices.push(k,m,k+length,m,m+length,k+length);}
    }
    var mesh=new pc.Mesh(app.graphicsDevice);mesh.setPositions(positions);mesh.setNormals(normals);mesh.setIndices(indices);mesh.update(pc.PRIMITIVE_TRIANGLES);return mesh;
  }
  var rimMesh=ringMesh([[.105,.083],[.113,.083],[.118,.086],[.118,.092],[.114,.095],[.105,.095],[.102,.091],[.102,.086]]);
  var footMesh=ringMesh([[.100,0],[.104,0],[.107,.003],[.107,.013],[.103,.016],[.100,.013]]);
  function addBand(root,name,mesh){var e=new pc.Entity(name);e.addComponent('render',{meshInstances:[new pc.MeshInstance(mesh,bamboo)],castShadows:false});root.addChild(e);}
  function create(index,withLid){
    var root=new pc.Entity('Food_'+foods[index].id+'_'+(++serial));root.foodIndex=index;root.height=height;root.diameter=.236;
    var model=resources[index].instantiateRenderEntity();root.addChild(model);model.name='User_steamer_model';
    model.setLocalScale(diameter/data[index].width,bodyHeight/data[index].height,diameter/data[index].width);model.setLocalPosition(0,.008,0);
    addBand(root,'Overhanging_steamer_rim',rimMesh);addBand(root,'Inset_nesting_base',footMesh);
    function quality(high){(function visit(e){
      if(e.name.indexOf('Full_detail')===0){e.enabled=true;if(e.render)e.render.meshInstances.forEach(function(mi){if(!mi.teaFullMesh)mi.teaFullMesh=mi.mesh;mi.mesh=high?mi.teaFullMesh:outsideMesh(mi.teaFullMesh,index);});}
      if(e.name.indexOf('Stack_detail')===0)e.enabled=false;
      if(e.render){e.render.castShadows=false;e.render.receiveShadows=true;if(window.TEA_MATERIAL_BINDINGS)e.render.meshInstances.forEach(function(mi,i){var asset=app.assets.get(window.TEA_MATERIAL_BINDINGS.foods[index][i]);if(asset&&asset.resource)mi.material=asset.resource;});}
      e.children.forEach(visit);
    })(model);root.detail=high?'high':'outer-wall';}
    root.setHighDetail=function(value){quality(value);};quality(true);
    var lid=null;
    function ensureLid(){if(lid||!lidSource)return;
      lid=lidSource.clone();lid.name='Movable_bamboo_lid';lid.enabled=true;root.addChild(lid);
      lid.setLocalScale(diameter/.26,1,diameter/.26);lid.setLocalPosition(0,height+.008,0);
      if(lid.render)lid.render.castShadows=false;
    }
    root.ensureLid=ensureLid;if(withLid)ensureLid();
    root.setLidOpen=function(progress){if(lid&&lid.parent===root){
      var y=height+.008,z=0,side=index>=3?1:-1,lower=.338-root.getPosition().y;
      if(progress<.2)y+=.09*progress/.2;
      else if(progress<.45){y+=.09;z=side*.35*(progress-.2)/.25;}
      else if(progress<.8){y=(y+.09)+(lower-y-.09)*(progress-.45)/.35;z=side*.35;}
      else{y=lower;z=side*.35*(1-(progress-.8)/.2);}
      lid.enabled=true;lid.setLocalPosition(0,y,z);lid.setLocalEulerAngles(0,0,0);
    }};
    root.parkLid=function(parent){
      if(!lid||lid.parent!==root)return null;
      var p=lid.getPosition().clone(),q=lid.getRotation().clone(),s=lid.getLocalScale().clone();parent.addChild(lid);lid.setPosition(p);lid.setRotation(q);lid.setLocalScale(s);var parked=lid;lid=null;return parked;
    };
    root.meshes=function(){var result=[];(function visit(e){if(!e.enabled)return;if(e.render)result.push.apply(result,e.render.meshInstances);e.children.forEach(visit);})(model);return result;};
    root.hasPhysicalFood=true;return root;
  }
  return{create:create,diameter:.236,height:height,resources:resources,geometryStats:function(){return shellStats.slice();}};
};

window.createSteamerStacks=function(app,factory,count){
  var stacks=[],step=factory.height-.001;
  window.TEA_FOODS.forEach(function(food,index){
    var root=new pc.Entity('Trolley_stack_'+food.id);app.root.addChild(root);
    root.setPosition(1.30+(index%3-1)*.24,.802,-1+(Math.floor(index/3)-.5)*.244);
    var stack={root:root,index:index,items:[],parkedLids:[]};
    for(var level=0;level<count;level++){
      var item=factory.create(index,level===count-1);root.addChild(item);item.setLocalPosition(0,level*step,0);item.setHighDetail(level===count-1);stack.items.push(item);
    }stacks.push(stack);
  });
  function top(index){var items=stacks[index].items;return items[items.length-1]||null;}
  return{
    stacks:stacks,top:top,counts:function(){return stacks.map(function(s){return s.items.length;});},
    open:function(progress){stacks.forEach(function(s){var item=top(s.index);if(item)item.setLidOpen(progress);});},
    take:function(index){
      var s=stacks[index],item=top(index);if(!item)return null;
      var lid=item.parkLid(app.root);if(lid)s.parkedLids.push(lid);
      var position=item.getPosition().clone(),rotation=item.getRotation().clone();
      s.items.pop();app.root.addChild(item);item.setPosition(position);item.setRotation(rotation);item.setHighDetail(true);
      if(top(index))top(index).setHighDetail(true);return item;
    },
    returnItem:function(index,item){
      var s=stacks[index],previous=top(index);if(previous)previous.setHighDetail(false);
      s.root.addChild(item);item.setLocalPosition(0,s.items.length*step,0);item.setLocalEulerAngles(0,0,0);item.setHighDetail(true);s.items.push(item);
    },
    close:function(){stacks.forEach(function(s){s.parkedLids.forEach(function(lid){lid.destroy();});s.parkedLids=[];var item=top(s.index);if(item){item.ensureLid();item.setLidOpen(0);}});},
    diagnostics:function(){return stacks.map(function(s){var item=top(s.index);return{index:s.index,count:s.items.length,topId:item&&item.getGuid(),topPosition:item&&[item.getPosition().x,item.getPosition().y,item.getPosition().z],physical:!!item&&item.hasPhysicalFood};});}
  };
};
