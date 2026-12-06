/* A camera-held physical book: meshes, hinged hard cover, curved turning leaves and ray-picked pages. */
window.createTeaMenu3D = function (app, camera, menuPosition) {
  'use strict';
  var pc = window.pc, panel = document.getElementById('menu-panel');
  // First-person props have their own depth pass. World furniture can never cut through a held book.
  var bookLayer=new pc.Layer({name:'Held book foreground'});app.scene.layers.push(bookLayer);
  var bookCamera=new pc.Entity('Held_book_camera');camera.addChild(bookCamera);
  bookCamera.addComponent('camera',{priority:10,layers:[bookLayer.id],clearColorBuffer:false,clearDepthBuffer:true,
    nearClip:.03,farClip:5,fov:camera.camera.fov,toneMapping:pc.TONEMAP_ACES,gammaCorrection:pc.GAMMA_SRGB});bookCamera.enabled=false;
  var keyLight=new pc.Entity('Book_reading_light');bookCamera.addChild(keyLight);
  keyLight.addComponent('light',{type:'directional',intensity:.65,color:new pc.Color(1,.94,.82),castShadows:false,layers:[bookLayer.id]});keyLight.setLocalEulerAngles(25,-25,0);
  var root = new pc.Entity('Held_menu_3D'), spreadRoot = new pc.Entity('Opened_paper_block');
  camera.addChild(root); root.addChild(spreadRoot); root.enabled = false;
  var w=.59,h=.82, selected=-1, evidenceIndex=0, spread=0, mode='catalog', ordered=false, active=false, clock=0;
  var flipTime=-1, flipDirection=1, pending=null, tiltX=-9, tiltY=-6, photoImage=null, foodPhotos=[],loaded=false, requestedEvidence=false, closing=false, zoom=1;
  var pickupStart=new pc.Vec3(0,-.4,-1.4);
  var ray=new pc.Ray(), inv=new pc.Mat4(), localHit=new pc.Vec3(), worldHit=new pc.Vec3();
  var zoneSets=[[],[]], pageMaterials=[], pageTextures=[], pageCanvases=[];
  var temporaryTextures=[],settled=false,cameraClearance=.14,nearestBookDepth=0;
  var foods=window.TEA_FOODS;
  var f=foods.map(function(food){return[food.name,food.short];});
  var toolbar=document.getElementById('game-book-toolbar'), hint=document.getElementById('game-book-hint');
  var sourcePanel=document.getElementById('game-book-source');
  var pageButton=document.getElementById('book-next'), prevButton=document.getElementById('book-previous');
  var orderButton=document.getElementById('book-order'), catalogButton=document.getElementById('book-catalog');
  var trolleyButton=document.getElementById('book-trolley');
  var gold=new pc.StandardMaterial(); gold.diffuse.set(.57,.39,.13); gold.metalness=.65;gold.useMetalness=true;gold.shininess=60;gold.update();
  var green=new pc.StandardMaterial();green.diffuse.set(.065,.14,.09);green.shininess=35;green.update();
  var paper=new pc.StandardMaterial();paper.diffuse.set(.73,.67,.51);paper.shininess=4;paper.update();

  function box(name,parent,x,y,z,sx,sy,sz,material) {
    var e=new pc.Entity(name);e.addComponent('render',{type:'box',material:material,layers:[bookLayer.id],castShadows:false,receiveShadows:false});
    e.setLocalPosition(x,y,z);e.setLocalScale(sx,sy,sz);parent.addChild(e);return e;
  }
  function canvasTexture(canvas) {
    var t=new pc.Texture(app.graphicsDevice,{width:canvas.width,height:canvas.height,mipmaps:true,minFilter:pc.FILTER_LINEAR_MIPMAP_LINEAR,magFilter:pc.FILTER_LINEAR,flipY:false});
    t.anisotropy=8;t.setSource(canvas);return t;
  }
  function printMaterial(texture) {
    var m=new pc.StandardMaterial();m.diffuse.set(0,0,0);m.emissiveMap=texture;m.emissive.set(1,1,1);m.useLighting=false;m.useTonemap=false;m.shininess=5;m.cull=pc.CULLFACE_NONE;m.update();return m;
  }
  // Integrate unit tangents along a cylinder: paper keeps its arc length, with no crease.
  function paperPoint(a,phase) {
    var theta=phase*Math.PI,bend=.85*Math.sin(theta),base=theta-bend*.5;
    if(bend<.00001)return [a*w*Math.cos(theta),a*w*Math.sin(theta)];
    return [w*(Math.sin(base+bend*a)-Math.sin(base))/bend,
      w*(Math.cos(base)-Math.cos(base+bend*a))/bend];
  }
  // Sample the full sweep once; camera fitting never depends on the current flip phase.
  var paperSweep=[];
  for(var fp=0;fp<=32;fp++)for(var fx=0;fx<=32;fx++){
    var pt=paperPoint(fx/32,fp/32);
    for(var edge of [-1,1])paperSweep.push(new pc.Vec3(pt[0],edge*(h/2+.006),pt[1]+.025));
  }
  for(var bx of [-w-.03,w+.03])for(var by of [-h/2-.03,h/2+.03])for(var bz of [-.05,.03])paperSweep.push(new pc.Vec3(bx,by,bz));
  function leafMesh(width,height) {
    var p=[],n=[],uv=[],idx=[],cols=32,rows=8;
    for(var iy=0;iy<=rows;iy++)for(var ix=0;ix<=cols;ix++){
      var s=ix/cols,t=iy/rows;p.push(s*width,(t-.5)*height,.006*Math.sin(s*Math.PI));n.push(0,0,1);uv.push(s,1-t);
    }
    for(var y=0;y<rows;y++)for(var x=0;x<cols;x++){var a=y*(cols+1)+x;idx.push(a,a+1,a+cols+1,a+1,a+cols+2,a+cols+1);}
    var m=new pc.Mesh(app.graphicsDevice);m.setPositions(p);m.setNormals(n);m.setUvs(0,uv);m.setIndices(idx);m.update(pc.PRIMITIVE_TRIANGLES);return m;
  }
  function surface(name,parent,x,z,material) {
    var e=new pc.Entity(name);e.addComponent('render',{meshInstances:[new pc.MeshInstance(leafMesh(w,h),material)],layers:[bookLayer.id],castShadows:false,receiveShadows:false});e.setLocalPosition(x,0,z);parent.addChild(e);return e;
  }
  var leftGroup=new pc.Entity('Left_cover_and_pages');spreadRoot.addChild(leftGroup);
  box('Left_hard_cover',leftGroup,-w/2,0,-.020,w+.025,h+.035,.019,green);
  box('Left_paper_edges',leftGroup,-w/2,0,-.005,w-.005,h-.008,.020,paper);
  box('Right_hard_cover',root,w/2,0,-.020,w+.025,h+.035,.019,green);
  box('Right_paper_edges',root,w/2,0,-.005,w-.005,h-.008,.020,paper);
  box('Rounded_spine',root,0,0,-.025,.045,h+.035,.045,green);
  for(var sign of [-1,1])for(var sy of [-1,1])box('Brass_cover_corner',spreadRoot,sign*(w-.014),sy*(h/2-.012),-.014,.025,.04,.012,gold);
  for(var side=0;side<2;side++){
    var c=document.createElement('canvas');c.width=1536;c.height=2160;pageCanvases.push(c);
    var tex=canvasTexture(c);pageTextures.push(tex);var mat=printMaterial(tex);pageMaterials.push(mat);
    surface(side?'Right_printed_page':'Left_printed_page',side?root:leftGroup,side?0:-w,.014,mat);
    // The stacked paper edges remain real geometry when the book is tilted.
    for(var j=0;j<4;j++)box('Layered_paper_edge',side?root:leftGroup,(side?1:-1)*w/2,0,-.013+j*.004,w-.006,h-.004,.001,paper);
  }
  var coverHinge=new pc.Entity('Front_cover_hinge');coverHinge.setLocalPosition(0,0,.020);root.addChild(coverHinge);coverHinge.enabled=false;
  box('Leather_front_cover',coverHinge,w/2,0,0,w+.018,h+.03,.022,green);
  var coverCanvas=document.createElement('canvas');coverCanvas.width=1152;coverCanvas.height=1536;
  var cx=coverCanvas.getContext('2d');cx.setTransform(1.5,0,0,1.5,0,0);cx.fillStyle='#1b3928';cx.fillRect(0,0,768,1024);
  for(var k=0;k<2600;k++){cx.fillStyle=k%2?'#254530':'#173323';cx.fillRect((k*193)%768,(k*397)%1024,2,2);}
  cx.strokeStyle='#b19859';cx.lineWidth=3;cx.strokeRect(35,35,698,954);cx.lineWidth=1;cx.strokeRect(48,48,672,928);
  cx.fillStyle='#d7bf81';cx.textAlign='center';cx.font='72px SimSun';['胡','闹','茶','楼'].forEach(function(t,i){cx.fillText(t,384,280+i*118);});
  cx.font='28px SimSun';cx.fillText('一 盅 两 件',384,860);cx.font='18px SimSun';cx.fillText('点 心 雅 集',384,916);
  var coverTexture=canvasTexture(coverCanvas),coverMaterial=printMaterial(coverTexture);coverMaterial.emissive.set(.12,.12,.12);coverMaterial.shininess=25;coverMaterial.update();
  surface('Gold_lettered_cover',coverHinge,0,.013,coverMaterial);
  var turningHinge=new pc.Entity('Turning_leaf_hinge');turningHinge.setLocalPosition(0,0,.025);root.addChild(turningHinge);
  var turningMaterial=printMaterial(pageTextures[1]);
  turningMaterial.cull=pc.CULLFACE_BACK;turningMaterial.update();
  var turningLeaf=surface('Flexible_turning_leaf',turningHinge,0,0,turningMaterial);turningHinge.enabled=false;
  var backMaterial=printMaterial(pageTextures[0]);backMaterial.cull=pc.CULLFACE_FRONT;backMaterial.twoSidedLighting=false;backMaterial.update();
  var turningBack=surface('Turning_leaf_printed_back',turningHinge,0,-.0006,backMaterial),backUV=[];
  for(var by=0;by<=8;by++)for(var bx=0;bx<=32;bx++)backUV.push(1-bx/32,1-by/8);
  turningBack.render.meshInstances[0].mesh.setUvs(0,backUV);turningBack.render.meshInstances[0].mesh.update(pc.PRIMITIVE_TRIANGLES);

  function atlas(ctx,index,x,y,size) {
    if(foodPhotos[index]){var im=foodPhotos[index],fit=Math.min(size/im.width,size/im.height);ctx.fillStyle='#fffaf0';ctx.fillRect(x,y,size,size);ctx.drawImage(im,x+(size-im.width*fit)/2,y+(size-im.height*fit)/2,im.width*fit,im.height*fit);return;}if(!photoImage)return;
    var cell=photoImage.width/3,cellH=photoImage.height/2;
    ctx.save();ctx.beginPath();ctx.ellipse(x+size/2,y+size/2,size*.49,size*.49,0,0,Math.PI*2);ctx.clip();
    ctx.drawImage(photoImage,(index%3)*cell,Math.floor(index/3)*cellH,cell,cellH,x,y,size,size);ctx.restore();
  }
  function pageBase(ctx,side) {
    ctx.fillStyle='#eee1c4';ctx.fillRect(0,0,1024,1440);
    var g=ctx.createLinearGradient(side?0:1024,0,side?155:869,0);g.addColorStop(0,'#ad9b76');g.addColorStop(1,'#eee1c4');ctx.fillStyle=g;ctx.fillRect(side?0:869,0,155,1440);
    ctx.strokeStyle='#9d7d42';ctx.lineWidth=2;ctx.strokeRect(47,45,930,1345);ctx.lineWidth=1;ctx.strokeRect(56,54,912,1327);
    ctx.textAlign='center';ctx.fillStyle='#5b3a21';ctx.font='28px SimSun';ctx.fillText('胡 闹 茶 楼',512,116);
    ctx.font='22px SimSun';ctx.fillText('—  '+(spread*2+side+1)+'  —',512,1350);
    zoneSets[side]=[];
  }
  function text(ctx,value,x,y,width,lineHeight) {
    var line='';for(var letter of value){if(ctx.measureText(line+letter).width>width){ctx.fillText(line,x,y);line=letter;y+=lineHeight;}else line+=letter;}if(line)ctx.fillText(line,x,y);return y+lineHeight;
  }
  function picture(ctx,side,index,x,y,size,titleY) {
    atlas(ctx,index,x,y,size);ctx.fillStyle='#4d321f';ctx.textAlign='center';ctx.font='47px SimSun';ctx.fillText(f[index][0],x+size/2,titleY);
    ctx.font='25px SimSun';ctx.fillStyle='#716044';ctx.fillText(foods[index].container==='steamer'?'蒸点车 · 一笼':'煎炸烘焙车 · 一碟',x+size/2,titleY+45);
    if(index===selected){ctx.strokeStyle='#98452b';ctx.lineWidth=8;ctx.strokeRect(x+size-70,y+18,48,48);ctx.beginPath();ctx.moveTo(x+size-62,y+41);ctx.lineTo(x+size-49,y+55);ctx.lineTo(x+size-29,y+29);ctx.stroke();}
    zoneSets[side].push({x:x,y:y,w:size,h:titleY+60-y,index:index});
  }
  function render() {
    app.renderNextFrame=true;
    document.dispatchEvent(new CustomEvent('teahouse:dish-selected',{detail:{index:mode==='catalog'?selected:-1}}));
    for(var side=0;side<2;side++){
      var c=pageCanvases[side],ctx=c.getContext('2d');ctx.setTransform(1.5,0,0,1.5,0,0);pageBase(ctx,side);
      if(mode==='catalog') {
        if(!side){ctx.font='65px SimSun';ctx.fillStyle='#4d321f';ctx.fillText(spread<2?'茗香蒸点':'煎炸与烘焙',512,233);picture(ctx,side,spread*3,104,340,816,1235);}
        else{picture(ctx,side,spread*3+1,262,188,500,754);picture(ctx,side,spread*3+2,320,820,384,1270);}
      } else if(mode==='dish') {
        if(!side){ctx.font='62px SimSun';ctx.fillText(f[selected][0],512,230);picture(ctx,side,selected,104,340,816,1235);}
        else {
          ctx.font='64px SimSun';ctx.fillText('请添一味',512,240);ctx.font='29px SimSun';ctx.fillText('第 八 桌',512,322);
          ctx.textAlign='left';ctx.font='50px SimSun';ctx.fillText(f[selected][1],130,520);ctx.textAlign='right';ctx.fillText('壹 份',890,520);
          ctx.strokeStyle='#9e8c65';ctx.beginPath();ctx.moveTo(130,565);ctx.lineTo(890,565);ctx.stroke();
          ctx.save();ctx.translate(735,716);ctx.rotate(-.11);ctx.strokeStyle=ordered?'#a64d33':'#8a7955';ctx.lineWidth=4;ctx.strokeRect(-120,-75,240,150);ctx.font='53px SimSun';ctx.textAlign='center';ctx.fillStyle=ordered?'#a64d33':'#8a7955';ctx.fillText(ordered?'已记单':'未记单',0,18);ctx.restore();
          ctx.fillStyle='#655235';ctx.textAlign='center';ctx.font='30px SimSun';ctx.fillText(ordered?'再到推车边，试一次选点心。':'轻点这页，记下一份。',512,1040);
          zoneSets[1].push({x:80,y:350,w:860,h:850,action:'order'});
        }
      } else {
        if(!side){ctx.font='62px SimSun';ctx.fillText('另一种点法',512,230);picture(ctx,side,evidenceIndex,104,340,816,1235);}
        else {ctx.font='60px SimSun';ctx.fillText('推车还在今天',512,240);ctx.textAlign='left';ctx.font='35px SimSun';ctx.fillStyle='#4d3c25';text(ctx,'香港旅发局介绍：大会堂美心皇宫平日提供单点菜单，周末还有推车点心。',130,410,760,62);text(ctx,'两种选择方式，今天仍可并存。',130,795,760,62);ctx.font='27px SimSun';text(ctx,'这条资料没有证明所有茶楼都按统一顺序演变。',130,1060,760,47);}
      }
      pageTextures[side].setSource(c);
    }
    orderButton.hidden=mode!=='catalog'||selected<0;trolleyButton.hidden=true;catalogButton.hidden=mode==='catalog';
    orderButton.textContent=selected>=0?'确认点单：'+foods[selected].short+'一'+foods[selected].unit:'确认点单';
    document.getElementById('book-evidence').hidden=mode!=='evidence';
    pageButton.disabled=mode!=='catalog'||spread===Math.ceil(foods.length/3)-1;prevButton.disabled=mode==='catalog'&&spread===0;
    hint.textContent=mode==='catalog'?(selected>=0?'已选'+foods[selected].short+'一'+foods[selected].unit+'。确认点单后，看它上桌。':'挑一份想吃的点心：直接点图片。还可以翻页看更多。'):'你已经试过两种点法。现在可以回看线索和原文。';
    document.getElementById('game-book-status').textContent=mode==='catalog'?(selected>=0?'已选：'+foods[selected].name:'第 1 步 · 选你喜欢的点心'):'体验完成 · 回看两种点法';
  }
  function setPrint(material,texture){material.emissiveMap=texture;material.update();}
  function restorePrintedPages(){
    setPrint(pageMaterials[0],pageTextures[0]);setPrint(pageMaterials[1],pageTextures[1]);
    turningHinge.enabled=false;setPrint(turningMaterial,pageTextures[1]);setPrint(backMaterial,pageTextures[0]);
    temporaryTextures.forEach(function(t){t.destroy();});temporaryTextures=[];
  }
  function snapshot(index){var c=document.createElement('canvas');c.width=1536;c.height=2160;c.getContext('2d').drawImage(pageCanvases[index],0,0);return canvasTexture(c);}
  function flip(action,direction) {
    if(flipTime>=0||!active||closing||!settled)return;
    if(window.matchMedia('(prefers-reduced-motion: reduce)').matches){action();render();return;}
    var oldLeft=snapshot(0),oldRight=snapshot(1);temporaryTextures=[oldLeft,oldRight];
    action();render();flipDirection=direction||1;flipTime=0;turningHinge.enabled=true;
    if(flipDirection>0){setPrint(pageMaterials[0],oldLeft);setPrint(pageMaterials[1],pageTextures[1]);setPrint(turningMaterial,oldRight);setPrint(backMaterial,pageTextures[0]);}
    else{setPrint(pageMaterials[0],pageTextures[0]);setPrint(pageMaterials[1],oldRight);setPrint(turningMaterial,pageTextures[1]);setPrint(backMaterial,oldLeft);}
    turningHinge.setLocalEulerAngles(0,flipDirection>0?0:-180,0);
    orderButton.disabled=true;prevButton.disabled=true;pageButton.disabled=true;
    hint.textContent='正在翻页，落页后再选点心。';
  }
  function next(delta) {
    if(mode!=='catalog'){flip(function(){mode='catalog';},delta);return;}
    if(spread+delta<0||spread+delta>=Math.ceil(foods.length/3))return;flip(function(){spread+=delta;},delta);
  }
  prevButton.onclick=function(){next(-1);};pageButton.onclick=function(){next(1);};
  catalogButton.onclick=function(){flip(function(){mode='catalog';});};
  orderButton.onclick=function(){
    if(selected<0)return;
    if(window.teahouse&&teahouse.canFitServing&&!teahouse.canFitServing(selected)){document.getElementById('game-book-hint').textContent='桌面已满，放不下这一份；已经点过的食物会保留。';return;}
    var event=new CustomEvent('teahouse:menu-order',{detail:{index:selected},cancelable:true});if(document.dispatchEvent(event))ordered=true;
  };
  trolleyButton.onclick=function(){document.dispatchEvent(new CustomEvent('teahouse:trolley'));};
  document.getElementById('book-evidence').onclick=function(){sourcePanel.hidden=!sourcePanel.hidden;};
  document.getElementById('book-source-close').onclick=function(){sourcePanel.hidden=true;};
  document.getElementById('book-source-in-book').onclick=function(){sourcePanel.hidden=true;flip(function(){mode='evidence';});};
  // Per-dish photos are 1536px wide (the shared atlas only has 512px cells), so they are
  // what keeps the printed pages sharp. They are fetched after the scene is up, or as soon
  // as the book is opened, so they never compete with the first screen.
  var photosRequested=false;
  function loadMenuPhotos(){
    if(photosRequested)return;photosRequested=true;
    foods.forEach(function(food,i){var im=new Image();im.onload=function(){foodPhotos[i]=im;render();};var key='assets/food-'+food.id+'.webp';im.src=(window.TEA_ASSET_URLS||{})[key]||key;});
    var atlasImage=new Image();atlasImage.onload=function(){photoImage=atlasImage;loaded=true;render();};atlasImage.src=(window.TEA_ASSET_URLS||{})['assets/dim-sum-atlas.png']||'assets/dim-sum-atlas.png';
  }
  setTimeout(loadMenuPhotos,6000);

  var pointDown=null;
  function pageHit(clientX,clientY) {
    var rect=app.graphicsDevice.canvas.getBoundingClientRect(),origin=camera.getPosition(),far=camera.camera.screenToWorld(clientX-rect.left,clientY-rect.top,2);
    ray.origin.copy(origin);ray.direction.copy(far.sub(origin).normalize());
    inv.copy(root.getWorldTransform()).invert();var a=inv.transformPoint(ray.origin),b=inv.transformVector(ray.direction);
    if(Math.abs(b.z)<.00001)return null;var dist=(.017-a.z)/b.z;if(dist<0)return null;
    localHit.copy(b).mulScalar(dist).add(a);
    var side=localHit.x>=0?1:0,px=(side?localHit.x:localHit.x+w)/w*1024,py=(.5-localHit.y/h)*1440;
    if(px<0||px>1024||py<0||py>1440)return null;
    return {side:side,x:px,y:py};
  }
  app.graphicsDevice.canvas.addEventListener('pointerdown',function(e){if(active){pointDown={x:e.clientX,y:e.clientY,moved:false};}});
  app.graphicsDevice.canvas.addEventListener('wheel',function(e){if(active&&!closing){e.preventDefault();zoom=Math.max(.85,Math.min(1.45,zoom-e.deltaY*.0007));app.renderNextFrame=true;}},{passive:false});
  app.graphicsDevice.canvas.addEventListener('pointermove',function(e){
    if(!active||closing||!pointDown)return;
    var dx=e.clientX-pointDown.x,dy=e.clientY-pointDown.y;
    if(Math.abs(dx)+Math.abs(dy)>4)pointDown.moved=true;
    if(pointDown.moved){tiltY=Math.max(-30,Math.min(30,tiltY+dx*.12));tiltX=Math.max(-32,Math.min(12,tiltX+dy*.12));pointDown.x=e.clientX;pointDown.y=e.clientY;app.renderNextFrame=true;}
  });
  app.graphicsDevice.canvas.addEventListener('pointerup',function(e){
    if(!active||closing||!pointDown)return;var moved=pointDown.moved;pointDown=null;if(moved||flipTime>=0||!settled)return;
    var hit=pageHit(e.clientX,e.clientY);if(!hit)return;
    if(hit.y>1260){next(hit.side?1:-1);return;}
    var zone=zoneSets[hit.side].find(function(z){return hit.x>=z.x&&hit.x<=z.x+z.w&&hit.y>=z.y&&hit.y<=z.y+z.h;});
    if(zone&&zone.index!==undefined){selected=zone.index;ordered=false;render();}
    else if(zone&&zone.action==='order'){ordered=true;render();}
  });
  document.addEventListener('keydown',function(e){if(!active)return;if(e.code==='ArrowLeft'){next(-1);e.preventDefault();}if(e.code==='ArrowRight'){next(1);e.preventDefault();}});
  app.on('update',function(dt){
    if(!active)return;
    var previousSettled=settled;settled=!closing&&clock>=1.25;
    if(closing||clock<1.4||flipTime>=0)app.renderNextFrame=true;
    if(closing){clock=Math.max(0,clock-Math.min(dt,.1)*2.3);if(clock===0){active=false;root.enabled=false;bookCamera.enabled=false;return;}}
    else clock=Math.min(1.4,clock+Math.min(dt,.1));
    var reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var t=reduced?1:Math.min(1,clock/1.25),ease=1-Math.pow(1-t,3);
    var aspect=app.graphicsDevice.width/app.graphicsDevice.height;
    var scale=Math.min(1,(aspect*2*Math.tan(camera.camera.fov*Math.PI/360)*1.0*.92)/(w*2));
    root.setLocalScale(scale,scale,scale);
    root.setLocalPosition(pickupStart.x*(1-ease),pickupStart.y*(1-ease)-.025*ease,pickupStart.z*(1-ease)-(1.0/zoom)*ease);
    root.setLocalEulerAngles(-55*(1-ease)+tiltX*ease,tiltY*ease,-6*(1-ease));
    coverHinge.enabled=false;spreadRoot.enabled=true;
    if(flipTime>=0){
      flipTime+=Math.min(dt,.1);var u=Math.min(1,flipTime/1.1),easeFlip=(1-Math.cos(u*Math.PI))*.5;
      var phase=flipDirection>0?easeFlip:1-easeFlip;
      // A continuous cylindrical bend lifts the outside edge; the held book stays still.
      turningHinge.setLocalEulerAngles(0,0,0);turningHinge.setLocalPosition(0,0,.022);
      var mesh=turningLeaf.render.meshInstances[0].mesh,centers=[],positions=[],backPositions=[],normals=[],backNormals=[],cols=32,rows=8;
      for(var iy=0;iy<=rows;iy++)for(var ix=0;ix<=cols;ix++){
        var a=ix/cols,b=iy/rows,point=paperPoint(a,phase);
        centers.push(point[0],(b-.5)*h,point[1]+.003);
      }
      for(var iy=0;iy<=rows;iy++)for(var ix=0;ix<=cols;ix++){
        var n=iy*(cols+1)+ix,L=(iy*(cols+1)+Math.max(0,ix-1))*3,R=(iy*(cols+1)+Math.min(cols,ix+1))*3,D=(Math.max(0,iy-1)*(cols+1)+ix)*3,U=(Math.min(rows,iy+1)*(cols+1)+ix)*3;
        var a=new pc.Vec3(centers[R]-centers[L],centers[R+1]-centers[L+1],centers[R+2]-centers[L+2]),b=new pc.Vec3(centers[U]-centers[D],centers[U+1]-centers[D+1],centers[U+2]-centers[D+2]),normal=new pc.Vec3().cross(a,b).normalize();
        for(var k=0;k<3;k++){var v=k===0?normal.x:k===1?normal.y:normal.z;positions.push(centers[n*3+k]+v*.0007);backPositions.push(centers[n*3+k]-v*.0007);normals.push(v);backNormals.push(-v);}
      }
      mesh.setPositions(positions);mesh.setNormals(normals);mesh.update(pc.PRIMITIVE_TRIANGLES);
      var backMesh=turningBack.render.meshInstances[0].mesh;turningBack.setLocalPosition(0,0,0);backMesh.setPositions(backPositions);backMesh.setNormals(backNormals);backMesh.update(pc.PRIMITIVE_TRIANGLES);
      var shade=1-.08*Math.sin(u*Math.PI);turningMaterial.emissive.set(shade,shade,shade);backMaterial.emissive.set(shade,shade,shade);turningMaterial.update();backMaterial.update();
      if(u>=1){flipTime=-1;restorePrintedPages();orderButton.disabled=false;render();}
    }
    // Fit a fixed envelope for the entire turn, independent of the current paper phase.
    // This avoids the old per-frame pullback that made the whole book appear to dip.
    var view=new pc.Mat4().copy(camera.getWorldTransform()).invert(),m=new pc.Mat4().mul2(view,root.getWorldTransform()),maxZ=-Infinity,pullback=0,tanV=Math.tan(camera.camera.fov*Math.PI/360);
    for(var si=0;si<paperSweep.length;si++){var q=m.transformPoint(paperSweep[si]);maxZ=Math.max(maxZ,q.z);pullback=Math.max(pullback,q.z+cameraClearance,q.z+Math.abs(q.x)/(tanV*aspect*.91),q.z+Math.abs(q.y)/(tanV*.88));}
    if(pullback>0){var pos=root.getLocalPosition();root.setLocalPosition(pos.x,pos.y,pos.z-pullback);maxZ-=pullback;}
    nearestBookDepth=-maxZ;
    pageButton.disabled=!settled||closing||flipTime>=0||mode!=='catalog'||spread===Math.ceil(foods.length/3)-1;
    prevButton.disabled=!settled||closing||flipTime>=0||(mode==='catalog'&&spread===0);orderButton.disabled=!settled||closing||flipTime>=0;
    if(!settled&&!closing)hint.textContent='正在拿起菜单，拿稳后可翻页和点单。';else if(settled&&!previousSettled)render();
  });
  render();
  return {
    open:function(){loadMenuPhotos();restorePrintedPages();active=true;closing=false;clock=0;settled=false;zoom=1;root.enabled=true;bookCamera.enabled=true;mode=requestedEvidence?'evidence':'catalog';requestedEvidence=false;selected=-1;spread=0;ordered=false;tiltX=-9;tiltY=-6;sourcePanel.hidden=true;inv.copy(camera.getWorldTransform()).invert();inv.transformPoint(menuPosition,pickupStart);orderButton.disabled=false;render();},
    close:function(){closing=true;restorePrintedPages();flipTime=-1;pointDown=null;sourcePanel.hidden=true;},
    showEvidence:function(index){evidenceIndex=foods[index]?index:0;requestedEvidence=true;},
    photo:function(index){return '<span class="food-photo" style="--food-x:'+((index%3)*50)+'%;--food-y:'+(index<3?0:100)+'%"></span>';},
    get selection(){var i=Math.max(0,selected);return Object.assign({index:i},foods[i]);},
    get root(){return root;},
    get loaded(){return loaded;},
    get diagnostics(){return{settled:settled,nearestDepth:nearestBookDepth,layerId:bookLayer.id,overlayCamera:bookCamera.camera,overlayActive:bookCamera.enabled,flipping:flipTime>=0,progress:flipTime<0?null:flipTime/1.1,spread:spread,selected:selected};}
  };
};
