// Temporary presentation props share the catalog and atlas; each can be replaced by a user-supplied GLB.
window.createFoodPropFactory=function(app,sceneRoot,atlas){
  var pc=window.pc,foods=window.TEA_FOODS,meshes=[],materials=[];
  var sourceBasket=sceneRoot.findByName('cart_steamer_0_1');
  var sourceRim=sceneRoot.findByName('cart_steamer_rim.001');
  var sourceLid=sceneRoot.findByName('cart_steamer_lid_0');
  var porcelain=new pc.StandardMaterial();porcelain.diffuse.set(.84,.85,.79);porcelain.shininess=70;porcelain.update();
  var metal=new pc.StandardMaterial();metal.diffuse.set(.63,.64,.60);metal.useMetalness=true;metal.metalness=.65;metal.shininess=50;metal.update();
  foods.forEach(function(food,index){
    var radiusX=index===3?.135:.117,radiusZ=index===3?.105:.117;
    var y=food.container==='steamer'?.058:.016,p=[0,y,0],n=[0,1,0],uv=[((index%3)+.5)/3,(Math.floor(index/3)+.5)/2],indices=[];
    for(var i=0;i<=64;i++){
      var a=i*Math.PI*2/64,x=Math.cos(a),z=Math.sin(a);
      p.push(x*radiusX,y,z*radiusZ);n.push(0,1,0);uv.push(((index%3)+x*.49+.5)/3,(Math.floor(index/3)-z*.49+.5)/2);
      if(i<64)indices.push(0,i+2,i+1);
    }
    var mesh=new pc.Mesh(app.graphicsDevice);mesh.setPositions(p);mesh.setNormals(n);mesh.setUvs(0,uv);mesh.setIndices(indices);mesh.update(pc.PRIMITIVE_TRIANGLES);meshes.push(mesh);
    var mat=new pc.StandardMaterial();mat.useLighting=false;mat.diffuse.set(0,0,0);mat.emissive.set(1,1,1);mat.emissiveMap=atlas;mat.cull=pc.CULLFACE_NONE;mat.update();materials.push(mat);
  });
  function clonePart(source,parent,name,x,y,z){
    var e=source.clone();e.name=name;e.enabled=true;parent.addChild(e);e.setLocalPosition(x,y,z);return e;
  }
  function create(index,withLid){
    var food=foods[index],root=new pc.Entity('Food_'+food.id);root.foodIndex=index;
    if(food.container==='steamer'){
      clonePart(sourceBasket,root,'Bamboo_basket',0,0,0);
      var a=sourceBasket.getPosition(),b=sourceRim.getPosition();clonePart(sourceRim,root,'Basket_rim',b.x-a.x,b.y-a.y,b.z-a.z);
    }else{
      var plate=new pc.Entity('Porcelain_plate');plate.addComponent('render',{type:'cylinder',material:porcelain});plate.setLocalPosition(0,.007,0);plate.setLocalScale(index===3?.30:.28,.014,index===3?.24:.28);root.addChild(plate);
    }
    var content=new pc.Entity('Food_image_'+food.id);content.addComponent('render',{meshInstances:[new pc.MeshInstance(meshes[index],materials[index])],castShadows:false});root.addChild(content);
    var lid=null,lidBase=food.container==='steamer'?.065:.05;
    if(withLid){
      if(food.container==='steamer')lid=clonePart(sourceLid,root,'Basket_lid',0,lidBase,0);
      else{
        lid=new pc.Entity('Dish_cover');root.addChild(lid);lid.setLocalPosition(0,lidBase,0);
        var cover=new pc.Entity('Cover');cover.addComponent('render',{type:'cylinder',material:metal});cover.setLocalScale(index===3?.29:.27,.022,index===3?.23:.27);lid.addChild(cover);
        var knob=new pc.Entity('Cover_handle');knob.addComponent('render',{type:'sphere',material:metal});knob.setLocalPosition(0,.021,0);knob.setLocalScale(.033,.023,.033);lid.addChild(knob);
      }
    }
    root.setLidOpen=function(progress){if(lid){lid.enabled=true;lid.setLocalPosition(0,lidBase+.13*progress,-.12*progress);lid.setLocalEulerAngles(-65*progress,0,0);}};
    root.hideLid=function(){if(lid)lid.enabled=false;};
    root.meshes=function(){var result=[];(function each(e){if(e.render)result.push.apply(result,e.render.meshInstances);e.children.forEach(each);})(root);return result;};
    return root;
  }
  return {create:create};
};
