/* Hi3D fine-asset walk-in teahouse viewer with the menu sample hotspot. */
(function () {
  'use strict';

  var canvas = document.getElementById('app-canvas');
  var status = document.getElementById('status');
  var stats = document.getElementById('stats');
  var hotspot = document.getElementById('hotspot');
  var panel = document.getElementById('menu-panel');
  var approach = document.getElementById('menu-approach');
  var guide = document.getElementById('menu-guide');
  var returnFocus = null;
  var trolleyActive = false, trolleyTime = 0, trolleyTaken = false, trolleyOpened = false, servingTime = 0;
  var orderActive=false, orderTime=0, orderArrived=false, orderDone=false, orderParts=[], orderLook=null;
  var trolleyCompleteShown=false, trolleyLook=null;
  var orderPanel=document.getElementById('order-experience');
  var servingParts = [], foodFactory = null, foods=window.TEA_FOODS;
  var stackController=null, servedTrolleyBasket=null, tableDishes=[];
  var activeStation='menu',paperBatch=null,paperIds=new Set();
  function currentDishes(){return tableDishes.filter(function(d){return d.station===activeStation;});}
  var activeCart=0,nextCart=0,cartSwitch=null;
  var cartLaneX=1.82,cartStartZ=-4.05,cartStopZ=-2.45,cartTravelSeconds=3.2;
  function cartPath(progress){var t=pc.math.clamp(progress,0,1);t=t*t*(3-2*t);return new pc.Vec3(cartLaneX,0,cartStartZ+(cartStopZ-cartStartZ)*t);}
  var selectedTrolleyProp=null;
  var trolleyFoods=[], selectedTrolleyIndex=-1, lastOrderIndex=0, lidProgress=0;
  var cartParts = [], menuMeshes = [], savedView = null;
  var tableMenuEntity = null, restoreMenuTimer = null, menuStowed=false;
  var exploring = !!((window.TeaRecordChoice&&TeaRecordChoice.active)||(window.TeaOpening&&TeaOpening.active));
  var movementFrames=[],pixelBudget=700000,qualityAdjusted=false;
  // Rendering is on demand, so a still view can afford native resolution; only motion
  // needs the reduced budget. Sharp when you stop and look, fast while you move.
  var sharpRatio=1,moveRatio=1,sharpNow=false,sharpTimer=null,lastCamState=null,lastTrolleyTime=0;
  var trolleyPanel = document.getElementById('trolley-experience');
  var trolleyTake = document.getElementById('trolley-take');

  var app = window.TEA_EXISTING_APP || new pc.Application(canvas, {
    mouse: new pc.Mouse(canvas),
    touch: new pc.TouchDevice(canvas),
    graphicsDeviceOptions: { antialias: true, alpha: false, preserveDrawingBuffer: false, powerPreference:'high-performance' }
  });
  app.setCanvasFillMode(pc.FILLMODE_FILL_WINDOW);
  app.setCanvasResolution(pc.RESOLUTION_AUTO);
  // DOM exploration and a stationary view do not need repeated GPU passes.
  app.autoRender=false;
  var renderedFrames=0;
  app.on('postrender',function(){renderedFrames++;});
  function requestRender(){app.renderNextFrame=true;}
  function resizeView(){
    var area=Math.max(1,innerWidth*innerHeight),dpr=window.devicePixelRatio||1;
    sharpRatio=Math.min(dpr,2,Math.sqrt(4200000/area));
    moveRatio=Math.min(dpr,1,Math.sqrt(pixelBudget/area));
    applyPixelRatio(sharpNow?sharpRatio:moveRatio);
  }
  function applyPixelRatio(ratio){
    var device=app.graphicsDevice;
    if(Math.abs(device.maxPixelRatio-ratio)<0.01)return;
    device.maxPixelRatio=ratio;app.resizeCanvas(innerWidth,innerHeight);requestRender();
  }
  function setSharp(on){if(sharpNow===on)return;sharpNow=on;applyPixelRatio(on?sharpRatio:moveRatio);}
  function markMoving(){setSharp(false);if(sharpTimer)clearTimeout(sharpTimer);sharpTimer=setTimeout(function(){setSharp(true);},280);}
  resizeView();window.addEventListener('resize',resizeView);
  document.addEventListener('visibilitychange',function(){if(!document.hidden)requestRender();});
  app.scene.ambientLight = new pc.Color(0.30, 0.285, 0.25);
  app.scene.gammaCorrection = pc.GAMMA_SRGB;
  app.scene.toneMapping = pc.TONEMAP_ACES;
  app.scene.exposure = 1.08;

  var sun = new pc.Entity('窗边晨光');
  sun.addComponent('light', {
    type: 'spot',
    color: new pc.Color(1, 0.86, 0.64),
    intensity: 2.15,
    castShadows: true,
    shadowType: pc.SHADOW_PCF3,
    shadowResolution: 1024,
    shadowDistance: 16,
    shadowBias: 0.035,
    normalOffsetBias: 0.025,
    range:30, innerConeAngle:45, outerConeAngle:65, falloffMode:pc.LIGHTFALLOFF_LINEAR,
    shadowUpdateMode:pc.SHADOWUPDATE_THISFRAME
  });
  sun.setPosition(-7, 10, 3); sun.lookAt(1.3, 0, -2.0);
  app.root.addChild(sun);

  var fill = new pc.Entity('室内柔和补光');
  fill.addComponent('light', { type: 'omni', color: new pc.Color(0.72, 0.80, 1.0), intensity: 0.22, range: 13, castShadows: false });
  fill.setPosition(2.4, 2.35, -1.8);
  app.root.addChild(fill);

  var camera = new pc.Entity('茶客视角');
  camera.addComponent('camera', {
    clearColor: new pc.Color(0.18, 0.17, 0.14),
    fov: 68,
    nearClip: 0.03,
    farClip: 100,
    toneMapping: pc.TONEMAP_ACES,
    gammaCorrection: pc.GAMMA_SRGB
  });
  app.root.addChild(camera);

  var layout = window.TEAHOUSE_LAYOUT;
  if (!layout) throw new Error('Missing scene-layout.js');
  var spawn = new pc.Vec3(layout.spawn[0], layout.spawn[1], layout.spawn[2]);
  var yaw = layout.yaw, pitch = layout.pitch, keys = {}, drag = null, open = false, ready = false;
  function applyLook() { camera.setPosition(spawn); camera.setEulerAngles(pitch, yaw, 0);requestRender(); }
  applyLook();

  function reset() {
    spawn.set(layout.spawn[0], layout.spawn[1], layout.spawn[2]);
    yaw = layout.yaw; pitch = layout.pitch; keys = {}; drag = null;
    applyLook();
    guide.textContent = '入口左前方的桌上有菜单。可自行走近，或点“切到菜单桌边”。';
  }

  // Blender exports this layout so interaction coordinates stay aligned with the art scene.
  var menuPos = new pc.Vec3(layout.menuPos[0], layout.menuPos[1], layout.menuPos[2]);
  window.TeaMenuBook = window.createTeaMenu3D(app, camera, menuPos);
  var colliders = layout.colliders;
  var lamps = layout.lamps;
  var bounds = layout.bounds;

  var root = null;
  function trolleyFocus(){var narrow=innerWidth/innerHeight<.85;return {position:spawn.clone(),targetPosition:new pc.Vec3(cartLaneX,activeCart===1?1.35:1.95,-.85),yaw:yaw,pitch:pitch,targetPitch:activeCart===1?-15:-30,deltaYaw:((0-yaw+540)%360)-180};}
  function focusTrolley(){var look=trolleyFocus();spawn.copy(look.targetPosition);yaw+=look.deltaYaw;pitch=look.targetPitch;applyLook();}
  function canStand(x, z) {
    if (x < bounds.minX || x > bounds.maxX || z < bounds.minZ || z > bounds.maxZ) return false;
    var r = layout.playerRadius || .18;
    for (var i = 0; i < colliders.length; i++) {
      var c = colliders[i];
      if (c.shape === 'circle') {
        if ((x-c.centerX)*(x-c.centerX)+(z-c.centerZ)*(z-c.centerZ) < (r+c.radius)*(r+c.radius)) return false;
        continue;
      }
      var nearestX = Math.max(c.minX, Math.min(c.maxX, x));
      var nearestZ = Math.max(c.minZ, Math.min(c.maxZ, z));
      if ((x-nearestX)*(x-nearestX) + (z-nearestZ)*(z-nearestZ) < r*r) return false;
    }
    return true;
  }

  function menuReach() {
    var p = camera.getPosition(), dx = menuPos.x - p.x, dz = menuPos.z - p.z;
    var a = yaw * Math.PI / 180;
    return { distance: Math.hypot(dx, dz), facing: -Math.sin(a) * dx - Math.cos(a) * dz > 0.1 };
  }

  approach.addEventListener('click', function () {
    if (!ready || open || trolleyActive || orderActive || exploring) return;
    if(activeStation!=='menu')switchStation('menu');
    if(menuStowed){setOpen(true);return;}
    // Find an unoccupied viewing position; never place the visitor inside a chair.
    var origin = camera.getPosition(), best = null;
    for (var radius = 1.05; radius <= 1.3; radius += 0.05) {
      for (var i = 0; i < 72; i++) {
        var angle = i * Math.PI / 36;
        var x = menuPos.x + Math.cos(angle) * radius, z = menuPos.z + Math.sin(angle) * radius;
        if (!canStand(x, z)) continue;
        var distance = Math.hypot(origin.x - x, origin.z - z);
        if (!best || distance < best.distance) best = { x: x, z: z, distance: distance };
      }
    }
    if (!best) {
      guide.textContent = '桌边暂时没有可站立的位置，请沿过道走近菜单。';
      return;
    }
    spawn.set(best.x, 1.62, best.z);
    var dx = menuPos.x - best.x, dz = menuPos.z - best.z;
    yaw = Math.atan2(-dx, -dz) * 180 / Math.PI;
    pitch = Math.atan2(menuPos.y - 1.62, Math.hypot(dx, dz)) * 180 / Math.PI;
    keys = {}; drag = null; applyLook();
    guide.textContent = '已到菜单桌边。点击下方“翻开桌上菜单”，或按 E。';
    hotspot.style.display = 'block';
    hotspot.focus();
  });

  app.on('update', function (dt) {
    if(keys.KeyW||keys.KeyS||keys.KeyA||keys.KeyD||keys.ArrowUp||keys.ArrowDown||keys.ArrowLeft||keys.ArrowRight){movementFrames.push(dt*1000);if(movementFrames.length>300)movementFrames.shift();if(!qualityAdjusted&&movementFrames.length>=40){var recent=movementFrames.slice(-40).sort(function(a,b){return a-b;});qualityAdjusted=true;if(recent[20]>24){pixelBudget=520000;resizeView();}}}
    dt = Math.min(dt, 0.1);
    // Any camera, cart or page motion drops to the reduced resolution; 280ms of stillness
    // brings back the sharp frame. Reading the menu or inspecting a dish is always sharp.
    var camPos=camera.getPosition(),camRot=camera.getEulerAngles();
    var camMoved=!lastCamState||Math.abs(camPos.x-lastCamState[0])+Math.abs(camPos.y-lastCamState[1])+Math.abs(camPos.z-lastCamState[2])>0.0008||Math.abs(camRot.x-lastCamState[3])+Math.abs(camRot.y-lastCamState[4])+Math.abs(camRot.z-lastCamState[5])>0.02;
    var bookFlipping=!!(window.TeaMenuBook&&window.TeaMenuBook.diagnostics&&window.TeaMenuBook.diagnostics.flipping);
    var cartMoving=Math.abs(trolleyTime-lastTrolleyTime)>0.0001;
    lastCamState=[camPos.x,camPos.y,camPos.z,camRot.x,camRot.y,camRot.z];lastTrolleyTime=trolleyTime;
    if(camMoved||bookFlipping||cartMoving)markMoving();
    if(window.TeaOpening&&TeaOpening.active){TeaOpening.frame(dt,{app:app,camera:camera,ready:ready&&!!(window.TeaDecorAssets&&TeaDecorAssets.ready)&&!!(window.TeaVisit&&TeaVisit.state.ready)});return;}
    if (!ready) {requestRender();return;}
    if(exploring||document.hidden){app.renderNextFrame=false;return;}
    if(!stackController)requestRender();
    if (!open && !trolleyActive && !orderActive && !exploring && !paperBatch) {
      var f = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0);
      var s = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0);
      if (f || s) {
        var n = Math.hypot(f, s), a = yaw * Math.PI / 180, v = 1.55 * dt / n;
        var fx = -Math.sin(a), fz = -Math.cos(a);
        var rx = Math.cos(a), rz = -Math.sin(a);
        var dx = (fx * f + rx * s) * v, dz = (fz * f + rz * s) * v;
        var p = camera.getPosition();
        var steps = Math.max(1, Math.ceil(Math.hypot(dx,dz)/.025));
        for (var step=0; step<steps; step++) {
          if (canStand(p.x + dx/steps, p.z)) p.x += dx/steps;
          if (canStand(p.x, p.z + dz/steps)) p.z += dz/steps;
        }
        spawn.set(p.x, 1.62, p.z);
        applyLook();
      }
    }
    var reach = menuReach();
    hotspot.style.display = (activeStation==='menu' && !menuStowed && !open && !trolleyActive && !orderActive && !exploring && reach.distance < 1.35 && reach.facing) ? 'block' : 'none';
    if(orderActive&&!orderArrived){
      orderTime=Math.min(1,orderTime+dt/1.4);var progress=1-Math.pow(1-orderTime,3);
      orderParts.forEach(function(part){part.node.setPosition(part.start.x+part.delta.x*progress,part.start.y+part.delta.y*progress+Math.sin(progress*Math.PI)*.12,part.start.z+part.delta.z*progress);});
      yaw=orderLook.yaw+orderLook.deltaYaw*progress;pitch=orderLook.pitch+(orderLook.targetPitch-orderLook.pitch)*progress;applyLook();
      sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;
      if(orderTime>=1){orderArrived=true;orderDone=true;recordTableDish(orderParts[0].node,'menu');document.getElementById('order-title').textContent=foods[lastOrderIndex].name+'已经上桌';
        document.getElementById('order-text').textContent='你点的'+foods[lastOrderIndex].short+'已送到桌上，现在共 '+currentDishes().length+' 份。可以继续点餐，也可以到推车再选一份。';
        document.getElementById('order-more').hidden=false;document.getElementById('order-compare').hidden=false;document.getElementById('order-explore').hidden=false;
        document.dispatchEvent(new CustomEvent('teahouse:dish-served',{detail:{mode:'menu',index:lastOrderIndex,station:activeStation}}));document.getElementById('order-compare').focus();}
    }
    if (trolleyActive) {
      if(cartSwitch){
        requestRender();cartSwitch.time=Math.min(1,cartSwitch.time+dt/cartTravelSeconds);var away=cartSwitch.time;
        cartParts.forEach(function(part){part.node.setPosition(cartPath(1-away));});
        if(cartSwitch.time>=1){var targetCart=cartSwitch.target;cartSwitch=null;beginCart(targetCart,true);}
        return;
      }
      if(trolleyTime<1||(trolleyOpened&&lidProgress<1)||(trolleyTaken&&servingTime<1))requestRender();
      // 车辆行进途中不逐帧重画阴影（固定顶光+平地，肉眼几乎无差），只在起步与到达时各刷新一次，显著降低推车动画开销。
      if ((trolleyTime > 0 && trolleyTime - dt/cartTravelSeconds <= 0) || (trolleyTime < 1 && trolleyTime + dt/cartTravelSeconds >= 1)) sun.light.shadowUpdateMode = pc.SHADOWUPDATE_THISFRAME;
      trolleyTime = Math.min(1, trolleyTime + dt / cartTravelSeconds);
      var t = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 1 - Math.pow(1 - trolleyTime, 3);
      // Keep a clear viewing position while the trolley travels down the aisle.
      if(trolleyTime<1||trolleyTime-dt/cartTravelSeconds<1)cartParts.forEach(function (part) { part.node.setPosition(cartPath(trolleyTime)); });
      if (trolleyOpened&&lidProgress<1){lidProgress=Math.min(1,lidProgress+dt/1.25);stackController.open(lidProgress);sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;}
      if (t >= 1 && trolleyTake.disabled&&!trolleyOpened) { document.dispatchEvent(new CustomEvent('teahouse:cart-arrived',{detail:{cart:activeCart}})); trolleyTake.disabled = false; document.getElementById('trolley-title').textContent=activeCart===0?'蒸点车到了，打开笼盖':'煎炸烘焙车到了';document.getElementById('trolley-text').textContent=activeCart===0?'六摞蒸笼，每摞一种点心。打开盖子挑选。':'三层展示架，六种点心，每种三碟平放。点任意一碟查看菜名。';document.getElementById('trolley-switch').disabled=false; }
      if (trolleyTaken && servingParts.length) {
        servingTime = Math.min(1, servingTime + dt / 1.15);
        var u = 1 - Math.pow(1 - servingTime, 3);
        servingParts.forEach(function (part) {
          part.node.setPosition(part.start.x + part.delta.x * u, part.start.y + part.delta.y * u + Math.sin(u * Math.PI) * .22, part.start.z + part.delta.z * u);
          if(part.scaleStart!==undefined)part.node.setLocalScale(part.scaleStart+(1-part.scaleStart)*u,part.scaleStart+(1-part.scaleStart)*u,part.scaleStart+(1-part.scaleStart)*u);
        });
        var follow = servingParts[0].node.getPosition(), eye = camera.getPosition();
        yaw = Math.atan2(eye.x - follow.x, eye.z - follow.z) * 180 / Math.PI;
        pitch = Math.atan2(follow.y - eye.y, Math.hypot(follow.x - eye.x, follow.z - eye.z)) * 180 / Math.PI;
        applyLook();
        if(servingTime>=1&&!trolleyCompleteShown){trolleyCompleteShown=true;document.getElementById('trolley-switch').disabled=false;servedTrolleyBasket=servingParts[0].node;recordTableDish(servedTrolleyBasket,'trolley');
          document.getElementById('trolley-title').textContent=foods[selectedTrolleyIndex].name+'已经上桌';
          document.getElementById('trolley-text').textContent='桌上现在共 '+currentDishes().length+' 份，之前的点心都保留。这款还剩 '+stackController.counts()[selectedTrolleyIndex]+' '+foods[selectedTrolleyIndex].unit+'。';
          document.getElementById('trolley-evidence').hidden=false;document.getElementById('trolley-another').hidden=false;document.getElementById('trolley-explore').hidden=false;
          document.dispatchEvent(new CustomEvent('teahouse:dish-served',{detail:{mode:'trolley',index:selectedTrolleyIndex,station:activeStation}}));document.getElementById('trolley-explore').focus();}
      }
    }
  });

  canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  canvas.addEventListener('pointerdown', function (e) {
    if (e.button !== 0) return;
    canvas.tabIndex=0;canvas.focus({preventScroll:true});
    canvas.setPointerCapture(e.pointerId);
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, travel:0 };
  });
  canvas.addEventListener('pointermove', function (e) {
    if (!drag || drag.id !== e.pointerId || open || trolleyActive || orderActive || exploring) return;
    drag.travel += Math.hypot(e.clientX - drag.x, e.clientY - drag.y);
    yaw -= (e.clientX - drag.x) * 0.18;
    pitch = pc.math.clamp(pitch - (e.clientY - drag.y) * 0.16, -68, 62);
    drag.x = e.clientX; drag.y = e.clientY;
    applyLook();
  });
  function endDrag(e) {
    if (!drag || drag.id !== e.pointerId) return;
    var clicked = drag.travel < 8 && e.type === 'pointerup';
    drag = null;
    if(!clicked||!ready||open||orderActive||exploring||paperBatch)return;
    if(document.body.classList.contains('free-roam')&&!trolleyActive&&window.TeaDecorAssets&&TeaDecorAssets.pick(e.clientX,e.clientY))return;
    if(trolleyActive){
      if(trolleyOpened&&!trolleyTaken){
        var box=canvas.getBoundingClientRect(),origin=camera.getPosition().clone();
        var end=camera.camera.screenToWorld(e.clientX-box.left,e.clientY-box.top,100);
        var ray=new pc.Ray(origin,end.sub(origin).normalize()),hit=new pc.Vec3(),best=null;
        trolleyFoods.forEach(function(prop){prop.meshes().forEach(function(mesh){if(mesh.aabb.intersectsRay(ray,hit)){var distance=origin.distance(hit);if(!best||distance<best.distance)best={index:prop.foodIndex,prop:prop,distance:distance};}});});
        if(best)chooseTrolleyFood(best.index,best.prop);
      }return;
    }
    if(!menuMeshes.length||menuStowed||activeStation!=='menu')return;
    var rect = canvas.getBoundingClientRect(), origin = camera.getPosition().clone();
    var far = camera.camera.screenToWorld(e.clientX - rect.left, e.clientY - rect.top, 100);
    var ray = new pc.Ray(origin, far.sub(origin).normalize());
    if (menuMeshes.some(function (mesh) { return mesh.aabb.intersectsRay(ray); })) {
      var reach = menuReach();
      if (reach.distance < 1.35) setOpen(true);
      else guide.textContent = '看见菜单了。再走近一点，或点“切到菜单桌边”。';
    }
  }
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);

  document.addEventListener('teahouse:opening-complete',function(){keys={};drag=null;exploring=!!(window.TeaRecordChoice&&TeaRecordChoice.active);requestRender();});
  document.addEventListener('teahouse:records-open',function(){keys={};drag=null;exploring=true;requestRender();});
  document.addEventListener('teahouse:records-close',function(){keys={};drag=null;exploring=!!((window.TeaExploration&&TeaExploration.active)||(window.TeaDecorKnowledge&&TeaDecorKnowledge.active)||(window.TeaDishKnowledge&&TeaDishKnowledge.active));requestRender();});
  document.addEventListener('teahouse:adventure-open',function(){keys={};drag=null;exploring=true;requestRender();});
  document.addEventListener('teahouse:adventure-close',function(){keys={};drag=null;exploring=!!((window.TeaExploration&&TeaExploration.active)||(window.TeaDecorKnowledge&&TeaDecorKnowledge.active)||(window.TeaDishKnowledge&&TeaDishKnowledge.active)||(window.TeaQuestions&&TeaQuestions.active));requestRender();});
  document.addEventListener('teahouse:questions-open',function(){keys={};drag=null;exploring=true;requestRender();});
  document.addEventListener('teahouse:questions-close',function(){keys={};drag=null;exploring=!!((window.TeaExploration&&TeaExploration.active)||(window.TeaDecorKnowledge&&TeaDecorKnowledge.active)||(window.TeaDishKnowledge&&TeaDishKnowledge.active));requestRender();});
  document.addEventListener('teahouse:decor-open',function(){keys={};drag=null;exploring=true;requestRender();});
  document.addEventListener('teahouse:decor-close',function(){keys={};drag=null;exploring=!!(window.TeaExploration&&TeaExploration.active);requestRender();});
  document.addEventListener('teahouse:walk',function(e){if(!exploring&&!open&&!orderActive&&!trolleyActive){keys[e.detail.code]=!!e.detail.down;requestRender();}});
  window.addEventListener('blur',function(){keys={};drag=null;});
  function setOpen(v) {
    clearTimeout(restoreMenuTimer);
    if (tableMenuEntity) {
      if (v) tableMenuEntity.enabled=false;
      else restoreMenuTimer=setTimeout(function(){tableMenuEntity.enabled=!menuStowed;sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;},650);
    }
    if(v&&activeStation!=='menu')switchStation('menu');
    if (v) returnFocus = document.activeElement;
    open = v; keys = {}; drag = null;
    panel.classList.toggle('show', v);
    panel.setAttribute('aria-hidden', String(!v));
    document.getElementById('hud').inert = v;
    document.body.classList.toggle('menu-held', v);
    if (v) { window.TeaMenuBook.open(); document.getElementById('menu-close').focus(); }
    else {
      window.TeaMenuBook.close();
      var reach = menuReach();
      hotspot.style.display = ready && reach.distance < 1.35 && reach.facing ? 'block' : 'none';
      var target = returnFocus && returnFocus !== document.body && returnFocus.getClientRects().length
        ? returnFocus : (hotspot.style.display === 'block' ? hotspot : approach);
      target.focus();
    }
  }
  document.addEventListener('keydown', function (e) {
    if (exploring||e.target.closest('input,textarea,select')) return;
    var key = e.code || e.key;
    if (key === 'Escape' && open) { setOpen(false); return; }
    if(orderActive){if(key==='Escape')finishMenuOrder();return;}
    if (trolleyActive) { if (key === 'Escape') finishTrolley(); return; }
    if (open) {
      if (key === 'Tab') {
        var stops = Array.from(panel.querySelectorAll('button:not(:disabled), input, a[href], summary')).filter(function (el) { return el.getClientRects().length; });
        var first = stops[0], last = stops[stops.length - 1];
        if (!panel.contains(document.activeElement)) { first.focus(); e.preventDefault(); }
        else if (e.shiftKey && document.activeElement === first) { last.focus(); e.preventDefault(); }
        else if (!e.shiftKey && document.activeElement === last) { first.focus(); e.preventDefault(); }
      }
      return;
    }
    if (key === 'KeyE') {
      e.preventDefault();
      if (!ready) { guide.textContent = '场景还在加载，请稍等。'; return; }
      var reach = menuReach();
      if (reach.distance < 1.35 && reach.facing) setOpen(true);
      else guide.textContent = reach.distance >= 1.35
        ? '还没到菜单桌边。点“切到菜单桌边”，再按 E 翻开菜单。'
        : '菜单在你身后。拖动画面转向桌子，或点“切到菜单桌边”。';
      return;
    }
    if (['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].indexOf(key) >= 0) {
      keys[key] = true; e.preventDefault();
    }
  });
  document.addEventListener('keyup', function (e) { keys[e.code || e.key] = false; });
  window.addEventListener('blur', function () { keys = {}; drag = null; });
  hotspot.addEventListener('click', function () { setOpen(true); });
  document.getElementById('menu-close').addEventListener('click', function () { setOpen(false); });
  document.getElementById('menu-return').addEventListener('click', function () { setOpen(false); });
  document.getElementById('reset').addEventListener('click', reset);
  var shadowBtn = document.getElementById('shadow-toggle');
  shadowBtn.addEventListener('click', function () {
    sun.light.castShadows = !sun.light.castShadows;
    sun.light.shadowUpdateMode = pc.SHADOWUPDATE_THISFRAME;
    requestRender();
    shadowBtn.textContent = sun.light.castShadows ? '关闭光影' : '开启光影';
  });
  document.getElementById('export').addEventListener('click', function () {
    var a = document.createElement('a');
    a.href = window.hi3dUrl;
    a.download = '茶楼-空桌与窗边修正版-v3.glb';
    document.body.appendChild(a); a.click(); a.remove();
  });

  var tableSlots=[[-.27,.22],[0,.30],[.27,.22],[-.30,-.08],[.30,-.08]];
  function tableServingPosition(index,planned){
    var dishes=currentDishes().concat(planned||[]);
    var steam=foods[index]&&foods[index].container==='steamer',chosen=-1,level=0;
    for(var i=0;i<tableSlots.length;i++)if(!dishes.some(function(d){return d.slot===i;})){chosen=i;break;}
    if(chosen<0&&steam){
      var least=4;
      tableSlots.forEach(function(_,i){var here=dishes.filter(function(d){return d.slot===i;});
        if(here.length<least&&here.length<3&&here.every(function(d){return foods[d.node.foodIndex].container==='steamer';})){chosen=i;level=here.length;least=here.length;}});
    }
    if(chosen<0)return null;
    var slot=tableSlots[chosen],pos=new pc.Vec3(layout.interactiveTable.x+slot[0],layout.tableTopY+.003+level*.099,layout.interactiveTable.z+slot[1]);
    pos.tableSlot=chosen;pos.tableLevel=level;return pos;
  }
  function recordTableDish(node,source){
    if(tableDishes.some(function(dish){return dish.node===node;}))return;
    tableDishes.push({node:node,source:source,station:activeStation,slot:node.tableSlot,level:node.tableLevel});
    if(window.TeaDecorAssets)TeaDecorAssets.registerDish(node);
  }
  function rememberTablePlace(node,pos){node.tableSlot=pos.tableSlot;node.tableLevel=pos.tableLevel;}
  function stowTableMenu(){menuStowed=true;clearTimeout(restoreMenuTimer);if(tableMenuEntity)tableMenuEntity.enabled=false;hotspot.style.display='none';approach.textContent='拿起菜单点单';}
  function finishMenuOrder(){
    // Only an unfinished delivery is cancelled; completed dishes belong to the table.
    if(!orderArrived){orderParts.forEach(function(part){stackController.returnItem(lastOrderIndex,part.node);});document.dispatchEvent(new CustomEvent('teahouse:serving-cancelled',{detail:{mode:'menu'}}));}
    orderParts=[];orderActive=false;orderPanel.hidden=true;document.body.classList.remove('trolley-active');document.getElementById('hud').inert=false;
    keys={};drag=null;sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;
    guide.textContent='桌上已有 '+currentDishes().length+' 份点心。可以继续翻菜单或到推车挑选。';approach.focus();
  }
  document.addEventListener('teahouse:menu-order',function(event){
    if(orderActive||trolleyActive||exploring||paperBatch){event.preventDefault();return;}
    if(activeStation!=='menu'&&!switchStation('menu')){event.preventDefault();return;}
    if(!foodFactory){document.getElementById('game-book-hint').textContent='点心还在准备，请稍后再确认。';event.preventDefault();return;}
    var index=event.detail&&event.detail.index;if(!Number.isInteger(index)||!foods[index]){event.preventDefault();return;}
    var target=tableServingPosition(index);if(!target){document.getElementById('game-book-hint').textContent='桌面已满，放不下这一份。已点的食物会保留；可以返回茶楼或继续看其他点心。';event.preventDefault();return;}
    var reserved=stackController.reserve(index);if(!reserved){document.getElementById('game-book-hint').textContent='这道点心已售完，请换一道。';event.preventDefault();return;}
    stowTableMenu();lastOrderIndex=index;orderParts=[];var node=reserved;stackController.close();rememberTablePlace(node,target);app.root.addChild(node);
    var start=target.clone().add(new pc.Vec3(1.1,.23,.15));node.setPosition(start);
    orderParts=[{node:node,start:start,delta:target.clone().sub(start)}];
    orderLook={yaw:yaw,pitch:pitch};var eye=camera.getPosition(),targetYaw=Math.atan2(eye.x-target.x,eye.z-target.z)*180/Math.PI;
    orderLook.deltaYaw=((targetYaw-yaw+540)%360)-180;orderLook.targetPitch=Math.atan2(target.y-eye.y,Math.hypot(target.x-eye.x,target.z-eye.z))*180/Math.PI;
    setOpen(false);orderActive=true;orderTime=0;orderArrived=false;keys={};drag=null;document.dispatchEvent(new CustomEvent('teahouse:serving-start',{detail:{mode:'menu'}}));
    orderPanel.hidden=false;document.body.classList.add('trolley-active');document.getElementById('hud').inert=true;
    document.getElementById('order-title').textContent='点单已确认，等'+foods[index].short+'上桌';
    document.getElementById('order-text').textContent='你点了一'+foods[index].unit+foods[index].short+'，正在送来。';
    document.getElementById('order-compare').hidden=true;document.getElementById('order-more').hidden=true;document.getElementById('order-explore').hidden=true;document.getElementById('order-return').focus();
  });
  document.getElementById('order-return').addEventListener('click',function(){finishMenuOrder();});
  document.getElementById('order-more').addEventListener('click',function(){finishMenuOrder();setOpen(true);});
  document.getElementById('order-compare').addEventListener('click',function(){finishMenuOrder();document.dispatchEvent(new CustomEvent('teahouse:trolley'));});

  var trolleyChoices=document.getElementById('trolley-choices');
  function syncTrolleyTops(){trolleyFoods=[];window.TEA_CARTS[activeCart].indices.forEach(function(i){var items=activeCart===1?stackController.items(i):[stackController.top(i)];items.forEach(function(item){if(item)trolleyFoods.push(item);});});}
  function renderTrolleyChoices(){
    var counts=stackController.counts();
    trolleyChoices.innerHTML=window.TEA_CARTS[activeCart].indices.map(function(index){var food=foods[index];return '<button type="button" data-food="'+index+'" aria-pressed="false" '+(!counts[index]?'disabled':'')+'><span>'+food.name+'</span><small>余 '+counts[index]+' '+food.unit+'</small></button>';}).join('');
    trolleyChoices.querySelectorAll('button').forEach(function(button){button.onclick=function(){chooseTrolleyFood(Number(button.dataset.food));};});
  }
  function chooseTrolleyFood(index,prop){
    if(!trolleyOpened||trolleyTaken||cartSwitch||!foods[index]||foods[index].cart!==activeCart||!stackController.top(index))return;
    selectedTrolleyIndex=index;selectedTrolleyProp=prop||stackController.top(index);
    trolleyChoices.querySelectorAll('button').forEach(function(button){button.setAttribute('aria-pressed',String(Number(button.dataset.food)===index));});
    trolleyTake.hidden=false;trolleyTake.disabled=!tableServingPosition(index);trolleyTake.textContent=activeCart===0?'取最上面一笼'+foods[index].short:'端走一碟'+foods[index].short;
    document.getElementById('trolley-title').textContent='已选'+foods[index].name;
    document.getElementById('trolley-text').textContent=trolleyTake.disabled?'桌面已满，放不下这一份。已经点过的食物会保留；可以继续查看菜名或返回对比。':activeCart===0?'取走最上面这一笼，下面继续保留。':'端走你点中的这一碟，其余盘子保持原位。';
  }
  function finishTrolley(){
    if(trolleyTaken&&servingTime<1&&servingParts.length){stackController.returnItem(selectedTrolleyIndex,servingParts[0].node);document.dispatchEvent(new CustomEvent('teahouse:serving-cancelled',{detail:{mode:'trolley'}}));}
    trolleyActive=false;trolleyOpened=false;cartSwitch=null;nextCart=1-activeCart;servingParts=[];stackController.close();syncTrolleyTops();
    cartParts.forEach(function(part){part.node.setPosition(part.position);});
    stackController.carts.forEach(function(cart){cart.enabled=false;});
    sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;
    trolleyPanel.hidden=true;trolleyPanel.classList.remove('picking');trolleyChoices.hidden=true;
    document.body.classList.remove('trolley-active');document.getElementById('hud').inert=false;
    if(savedView){spawn.copy(savedView.position);yaw=savedView.yaw;pitch=savedView.pitch;applyLook();}
    guide.textContent=trolleyTaken&&servingTime>=1?'桌上已有 '+currentDishes().length+' 份点心，两辆车的余量也保留。':'回到茶楼。还可以翻开菜单或看看点心车。';approach.focus();
  }
  function beginCart(cart,preserveView){
    if(!foodFactory||!stackController){guide.textContent='点心模型尚在加载，请稍后再试。';return;}
    if(!preserveView)savedView={position:camera.getPosition().clone(),yaw:yaw,pitch:pitch};
    activeCart=cart;stackController.setActive(cart);cartParts=[{node:stackController.carts[cart],position:cartPath(0)}];
    cartParts[0].node.setPosition(cartParts[0].position);
    stowTableMenu();setOpen(false);trolleyActive=true;trolleyTime=0;trolleyTaken=false;trolleyOpened=false;lidProgress=0;selectedTrolleyIndex=-1;selectedTrolleyProp=null;
    servingParts=[];servingTime=0;trolleyCompleteShown=false;keys={};drag=null;syncTrolleyTops();
    document.body.classList.add('trolley-active');document.getElementById('hud').inert=true;
    trolleyLook=trolleyFocus();focusTrolley();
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
    if(activeStation!=='trolley'&&!switchStation('trolley'))return;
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
  trolleyTake.addEventListener('click',function(){
    if(!trolleyOpened){
      trolleyOpened=true;trolleyTake.hidden=true;trolleyPanel.classList.add('picking');trolleyChoices.hidden=false;
      document.getElementById('trolley-title').textContent=activeCart===0?'开盖看看，挑一笼喜欢的':'六种煎炸烘焙点心，选一碟';
      document.getElementById('trolley-text').textContent=activeCart===0?'点最上层蒸笼或下方菜名，再确认取走。':'点展示车里的整碟点心或下方菜名，再确认端走。';renderTrolleyChoices();
    }else{
      if(selectedTrolleyIndex<0||!stackController.top(selectedTrolleyIndex))return;
      var target=tableServingPosition(selectedTrolleyIndex);if(!target){chooseTrolleyFood(selectedTrolleyIndex,selectedTrolleyProp);return;}
      trolleyTaken=true;document.getElementById('trolley-switch').disabled=true;trolleyTake.hidden=true;trolleyChoices.hidden=true;trolleyPanel.classList.remove('picking');
      var prop=stackController.take(selectedTrolleyIndex,selectedTrolleyProp);syncTrolleyTops();rememberTablePlace(prop,target);var start=prop.getPosition().clone();
      servingParts=[{node:prop,start:start,delta:target.sub(start)}];servingTime=0;document.dispatchEvent(new CustomEvent('teahouse:serving-start',{detail:{mode:'trolley'}}));
      document.getElementById('trolley-title').textContent='正在把'+foods[selectedTrolleyIndex].short+'端到桌上';
      document.getElementById('trolley-text').textContent=activeCart===0?'整笼移到桌上，下一笼继续保留。':'食品和瓷碟一起移到桌上，之前点过的不会撤掉。';document.getElementById('trolley-evidence').hidden=true;
    }
  });
  document.getElementById('trolley-another').addEventListener('click',function(){
    servingParts=[];servingTime=0;trolleyTaken=false;trolleyCompleteShown=false;selectedTrolleyIndex=-1;selectedTrolleyProp=null;
    trolleyLook=trolleyFocus();focusTrolley();
    trolleyPanel.classList.add('picking');trolleyChoices.hidden=false;trolleyTake.hidden=true;renderTrolleyChoices();
    document.getElementById('trolley-another').hidden=true;document.getElementById('trolley-evidence').hidden=true;document.getElementById('trolley-explore').hidden=true;
    document.getElementById('trolley-title').textContent='再挑一份';document.getElementById('trolley-text').textContent='桌上已有 '+currentDishes().length+' 份点心。瓷碟独立平放，蒸笼只和蒸笼叠放；没有空位时会提示。';
  });
  document.getElementById('trolley-return').addEventListener('click',finishTrolley);
  document.getElementById('trolley-evidence').addEventListener('click',function(){var index=selectedTrolleyIndex;finishTrolley();window.TeaMenuBook.showEvidence(index);setOpen(true);});
  document.getElementById('cart-call').addEventListener('click',function(){document.dispatchEvent(new CustomEvent('teahouse:trolley'));});

  document.addEventListener('teahouse:explore-request',function(e){
    if(!ready||!stackController)return;
    if(stationBusy())return;
    if(open)setOpen(false);
    if(orderActive)finishMenuOrder();
    if(trolleyActive)finishTrolley();
    exploring=true;keys={};drag=null;
    document.dispatchEvent(new CustomEvent('teahouse:explore-open',{detail:e.detail}));
  });
  document.addEventListener('teahouse:explore-close',function(){exploring=false;keys={};drag=null;requestRender();});
  document.addEventListener('teahouse:explore-try',function(e){
    if(e.detail.mode==='trolley')document.dispatchEvent(new CustomEvent('teahouse:trolley'));
    else {if(!switchStation('menu'))return;approach.click();setOpen(true);}
  });

  function submitPaper(id,quantities){
    if(paperIds.has(id))return {ok:true,duplicate:true,id:id};
    if(!ready||!stackController||activeStation!=='paper'||stationBusy())return {ok:false,error:'请在三桌空闲时交单。'};
    if(!Array.isArray(quantities)||quantities.length!==foods.length||quantities.some(function(n){return !Number.isInteger(n)||n<0||n>6;}))return {ok:false,error:'份数应填写0到6的整数。'};
    var indices=[];quantities.forEach(function(n,i){for(var j=0;j<n;j++)indices.push(i);});
    if(!indices.length)return {ok:false,error:'请先填写至少一份点心。'};
    if(indices.length>8)return {ok:false,error:'一张纸单最多点8份，请分轮加单。'};
    var stock=stackController.counts();var short=quantities.findIndex(function(n,i){return n>stock[i];});if(short>=0)return {ok:false,error:stock[short]===0?foods[short].name+'暂时售完，请换一道。':foods[short].name+'本次无法供应所填份数，请修改或换一道。'};
    var planned=[],targets=[];for(var k=0;k<indices.length;k++){var pos=tableServingPosition(indices[k],planned);if(!pos)return {ok:false,error:'这张桌暂时放不下整单，请减少份数。'};targets.push(pos);planned.push({slot:pos.tableSlot,level:pos.tableLevel,node:{foodIndex:indices[k]}});}
    var parts=[];try{indices.forEach(function(index,i){var node=stackController.reserve(index);if(!node)throw new Error('库存已变化，请修改后重试。');rememberTablePlace(node,targets[i]);var start=targets[i].clone().add(new pc.Vec3(-.85,.25,.20));node.setPosition(start);parts.push({node:node,index:index,start:start,target:targets[i],arrived:false});});}catch(e){parts.forEach(function(p){stackController.returnItem(p.index,p.node);});return {ok:false,error:e.message};}
    stackController.close();paperIds.add(id);paperBatch={id:id,station:'paper',parts:parts,time:0};keys={};drag=null;
    document.dispatchEvent(new CustomEvent('teahouse:serving-start',{detail:{mode:'paper',station:'paper',orderId:id}}));requestRender();return {ok:true,id:id};
  }
  app.on('update',function(dt){if(!paperBatch||document.hidden)return;paperBatch.time+=Math.min(dt,.1);var batch=paperBatch,finished=[];
    batch.parts.forEach(function(p,i){if(p.arrived)return;var t=pc.math.clamp((batch.time-i*.20)/1.4,0,1),k=1-Math.pow(1-t,3);p.node.setPosition(p.start.x+(p.target.x-p.start.x)*k,p.start.y+(p.target.y-p.start.y)*k+Math.sin(t*Math.PI)*.08,p.start.z+(p.target.z-p.start.z)*k);if(t>=1){p.arrived=true;recordTableDish(p.node,'paper');finished.push(p);}});
    var pending=batch.parts.some(function(p){return !p.arrived;});if(!pending)paperBatch=null;
    finished.forEach(function(p,i){document.dispatchEvent(new CustomEvent('teahouse:dish-served',{detail:{mode:'paper',index:p.index,station:batch.station,orderId:batch.id,pending:pending||i<finished.length-1}}));});
    if(finished.length)document.dispatchEvent(new CustomEvent('teahouse:paper-progress',{detail:{id:batch.id,arrived:batch.parts.filter(function(p){return p.arrived;}).length,total:batch.parts.length,pending:pending}}));requestRender();
  });
  ['paper','community'].forEach(function(name){document.addEventListener('teahouse:'+name+'-open',function(){keys={};drag=null;exploring=true;requestRender();});document.addEventListener('teahouse:'+name+'-close',function(){keys={};drag=null;exploring=!!((window.TeaExploration&&TeaExploration.active)||(window.TeaDecorKnowledge&&TeaDecorKnowledge.active)||(window.TeaDishKnowledge&&TeaDishKnowledge.active)||(window.TeaPaper&&TeaPaper.active));requestRender();});});
  function stationBusy(){return !!paperBatch||(orderActive&&!orderArrived)||(trolleyActive&&trolleyTaken&&servingTime<1);}
  function switchStation(mode){
    if(!ready||!stackController||!['menu','trolley','paper'].includes(mode)||stationBusy())return false;
    if(window.TeaDishKnowledge&&TeaDishKnowledge.active)TeaDishKnowledge.close();
    if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();
    if(open)setOpen(false);
    if(orderActive)finishMenuOrder();
    if(trolleyActive)finishTrolley();
    if(window.TeaPaper&&TeaPaper.active)TeaPaper.close();
    activeStation=mode;keys={};drag=null;
    layout.interactiveTable.x=mode==='paper'?3.40:.23999999463558197;layout.interactiveTable.z=mode==='trolley'?-2.2499961256980896:.45000001788139343;
    spawn.set(mode==='paper'?2.43:1.25,1.62,mode==='trolley'?-1.10:1.60);yaw=mode==='paper'?-40:40;pitch=-32;applyLook();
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
    if(mode==='paper'){TeaPaper.open();return;}
    if(mode==='menu'){approach.click();setOpen(true);}else document.dispatchEvent(new CustomEvent('teahouse:trolley',{detail:{cart:0}}));
  });
  // Real table labels use the same camera as the scene; no new art assets required.
  var stationMarkers=['menu','trolley','paper'].map(function(mode){var b=document.createElement('button');b.className='table-marker';b.textContent=mode==='menu'?'一桌 · 菜单点单':mode==='trolley'?'二桌 · 推车选点':'三桌 · 拿点心纸';b.hidden=true;b.onclick=function(){switchStation(mode);};document.body.appendChild(b);return {button:b,mode:mode,position:new pc.Vec3(mode==='paper'?3.4:.24,1.02,mode==='trolley'?-2.25:.45)};});
  app.on('update',function(){
    stationMarkers.forEach(function(m){
      var screen=camera.camera.worldToScreen(m.position),box=canvas.getBoundingClientRect();
      var ahead=m.position.clone().sub(camera.getPosition()).dot(camera.forward)>0;
      m.button.hidden=(m.mode==='paper'&&activeStation==='paper')||!ready||open||trolleyActive||orderActive||exploring||!!(window.TeaDishKnowledge&&TeaDishKnowledge.active)||!ahead||screen.x<45||screen.x>box.width-45||screen.y<60||screen.y>box.height-40;
      if(!m.button.hidden){m.button.style.left=(screen.x+box.left)+'px';m.button.style.top=(screen.y+box.top)+'px';}
    });
  });

  async function makeFoodProps(){
    try{
      foodFactory=await window.loadFoodPropFactory(app,root,function(done,total){stats.textContent='正在载入整笼点心 '+done+' / '+total;});
      stackController=window.createSteamerStacks(app,foodFactory,6);syncTrolleyTops();
      stackController.carts.forEach(function(cart){cart.setPosition(cartPath(0));cart.enabled=false;});
      cartParts=[{node:stackController.carts[0],position:stackController.carts[0].getPosition().clone()}];
      var cartFill=new pc.Entity('Trolley_detail_fill');cartFill.addComponent('light',{type:'omni',color:new pc.Color(1,.90,.72),intensity:.75,range:3,castShadows:false});cartFill.setPosition(1.52,2.1,-.7);app.root.addChild(cartFill);
      document.getElementById('cart-call').disabled=false;document.dispatchEvent(new CustomEvent('teahouse:ready'));stats.textContent='两辆车 · 十二款立体点心 · 整笼或整碟取餐';sun.light.shadowUpdateMode=pc.SHADOWUPDATE_THISFRAME;if(new URLSearchParams(location.search).has('cart'))document.dispatchEvent(new CustomEvent('teahouse:trolley'));
      if(!exploring)requestRender();
    }catch(error){console.error(error);guide.textContent='点心模型加载失败，请刷新后重试。';}
  }

  // Load the Blender art-directed scene; the original Hi3D asset remains untouched.
  var glbUrl = (window.TEA_ASSET_URLS||{})[layout.asset] || encodeURI(layout.asset);
  window.hi3dUrl = glbUrl;
  var existingScene=(window.TEA_ASSET_IDS||{})[layout.asset];
  var asset = existingScene?app.assets.get(existingScene):new pc.Asset('胡闹茶楼美术修复版', 'container', { url: glbUrl });
  asset.on('error', function (err) {
    status.textContent = '美术版场景加载失败';
    status.className = '';
    console.error('Art-directed GLB load error', err);
  });
  if(!existingScene)app.assets.add(asset);
  if(!asset.resource)app.assets.load(asset);
  asset.ready(function () {
    root = asset.resource.instantiateRenderEntity();
    root.name = '胡闹茶楼_美术修复版_v1';
    if(window.TEA_MATERIAL_BINDINGS)(function bind(e){var ids=window.TEA_MATERIAL_BINDINGS.scene[e.name];if(ids&&e.render)e.render.meshInstances.forEach(function(mi,i){var asset=app.assets.get(ids[i]);if(asset&&asset.resource)mi.material=asset.resource;});e.children.forEach(bind);})(root);
    app.root.addChild(root);
    // The second experience uses the existing third table, without a paper menu.
    var cartTableMenu=root.findByName('menu_set_3');if(cartTableMenu)cartTableMenu.enabled=false;var paperBook=root.findByName('menu_set_2');if(paperBook)paperBook.enabled=false;
    // 中央纵梁原先压在招牌与两处吊扇的正中轴线上，投影成一根“穿模”木柱；把它移到走道一侧，保留结构感又避开招牌与吊扇。
    (function fixCenterBeam(e) {
      if (e.name === 'ceiling_long_beam.001') {
        var p = e.getPosition();
        e.setPosition(0.4, p.y, p.z);
      }
      e.children.forEach(fixCenterBeam);
    })(root);
    // 后墙两根立柱原先从茶柜背板与层板中穿过；把它们退到柜体背后、仍贴在墙面前，柜体外观与柱间距不变。
    (function fixCabinetColumns(e) {
      if (e.name === 'back_wall_column.001' || e.name === 'back_wall_column.002') {
        var p = e.getPosition();
        e.setPosition(p.x, p.y, -6.65);
      }
      e.children.forEach(fixCabinetColumns);
    })(root);
    (function interactionParts(e) {
      if (/^cart_/.test(e.name)) e.enabled=false;
      else if (false) {
        var part = { node:e, position:e.getPosition().clone() };
        cartParts.push(part);

      }
      if (/menu_interactive/.test(e.name) && e.render) { tableMenuEntity=e; menuMeshes.push.apply(menuMeshes, e.render.meshInstances); }
      e.children.forEach(interactionParts);
    })(root);
    // Radius .80m clears the table mesh while retaining the central walking aisle.
    (function spaceChairs(e){if(/^chair.*_set_\d+$/.test(e.name)){var table=root.findByName('table_set_'+e.name.match(/_set_(\d+)$/)[1]);if(table){var p=e.getPosition().clone(),t=table.getPosition(),dx=p.x-t.x,dz=p.z-t.z,len=Math.hypot(dx,dz),mx=dx*(.80/len-1),mz=dz*(.80/len-1);e.setPosition(p.x+mx,p.y,p.z+mz);var c=layout.colliders.find(function(c){return c.name===e.name;});if(c){c.minX+=mx;c.maxX+=mx;c.minZ+=mz;c.maxZ+=mz;}}}e.children.forEach(spaceChairs);})(root);
    // 点心模型约 74MB，延后到场景首帧呈现之后再下载（见下方 ready 之后），避免与场景 preload 抢带宽拖慢首屏。
    window.createTeaDecor({app:app,root:root,camera:camera}).catch(function(e){console.error(e);document.dispatchEvent(new CustomEvent('teahouse:decor-error'));});
    (function shadowFlags(e) {
      if (e.render) {
        e.render.receiveShadows = true;
        var n = (e.name || '').toLowerCase();
        // 只让大件（桌、椅、招牌、推车、柜体、梁柱）投射阴影；茶罐/杯碟/点心/植物叶片等小件关闭投射，
        // 显著降低移动与车辆动画时 SHADOWUPDATE_THISFRAME 每帧重画阴影贴图的成本。
        var small = /tea_canister|tea_cup|tea_liquor|tea_tray|teapot|cabinet_door|art_|wall_art|clock|frame|fan_blade|fan_hub|fan_stem|pendant|canister|leaf|stem|plant|new_teacup|menu_set|cart_steamer_rim/;
        var excluded = /floor|ground|architecture_ceiling|heritage_left|地面/;
        e.render.castShadows = !excluded.test(n) && !small.test(n);
      }
      e.children.forEach(shadowFlags);
    })(root);
    var staticGroup = app.batcher.addGroup('Fixed tea-house architecture', false, 7);
    (function batchStatic(e) {
      if (e.enabled && e.render && !/^cart_|^menu_interactive/.test(e.name)) e.render.batchGroupId = staticGroup.id;
      e.children.forEach(batchStatic);
    })(root);
    app.batcher.generate([staticGroup.id]);
    sun.light.shadowUpdateMode = pc.SHADOWUPDATE_THISFRAME;
    [[-0.92, 1.92, 0.15], [-0.92, 1.92, -4.15]].forEach(function (p, i) {
      var l = new pc.Entity('窗光补偿_' + i);
      l.addComponent('light', { type: 'omni', color: new pc.Color(1, 0.84, 0.58), intensity: 0.52, range: 5.2, castShadows: false });
      l.setPosition(p[0], p[1], p[2]);
      app.root.addChild(l);
    });
    lamps.forEach(function (p, i) {
      var l = new pc.Entity('吊灯暖光_' + i);
      l.addComponent('light', { type: 'omni', color: new pc.Color(1, 0.76, 0.46), intensity: 0.58, range: 4.8, castShadows: false });
      l.setPosition(p[0], p[1], p[2]);
      app.root.addChild(l);
    });
    var meshes = 0;
    (function count(e) {
      if (e.render && e.render.meshInstances) meshes += e.render.meshInstances.length;
      e.children.forEach(count);
    })(root);
    stats.textContent = '轻量修正版 · 视高 1.62 m · 椅子与通道已校正';
    status.textContent = '大空间茶楼已加载';
    status.className = 'ok';
    ready = true;
    approach.disabled = false;
    guide.textContent = '入口左前方的桌上有菜单。可自行走近，或点“切到菜单桌边”。';
    window.teahouse = {
      app: app, root: root, camera: camera, reset: reset, switchStation:switchStation,submitPaper:submitPaper, canFitServing:function(index){return !!tableServingPosition(index);},
      get performance(){return{onDemand:!app.autoRender,renderedFrames:renderedFrames,resolution:[app.graphicsDevice.width,app.graphicsDevice.height],pixelBudget:pixelBudget,sharp:sharpNow,ratios:[sharpRatio,moveRatio],movementFrames:movementFrames.slice(),drawCalls:app.stats.drawCalls.total,triangles:app.stats.frame.triangles,foodGeometry:foodFactory&&foodFactory.geometryStats()};},
      get foodState(){return {ready:!!stackController,menuStowed:menuStowed,tableMenuVisible:!!tableMenuEntity&&tableMenuEntity.enabled,station:activeStation,paperPending:!!paperBatch,totalTableCount:tableDishes.length,tableCapacity:tableSlots.length,activeCart:activeCart,switching:!!cartSwitch,trolleyTime:trolleyTime,tableCount:currentDishes().length,tableDishes:tableDishes.map(function(d){var p=d.node.getPosition();return{index:d.node.foodIndex,id:d.node.getGuid(),source:d.source,station:d.station,container:foods[d.node.foodIndex].container,height:d.node.height,slot:d.slot,level:d.level,position:[p.x,p.y,p.z]};}),stacks:stackController?stackController.diagnostics():[],counts:stackController?stackController.counts():[],trolleyActive:trolleyActive,servingTime:servingTime,servedTrolley:servedTrolleyBasket?{index:servedTrolleyBasket.foodIndex,id:servedTrolleyBasket.getGuid()}:null,lastOrderIndex:lastOrderIndex,trolleySelection:selectedTrolleyIndex,trolleyOpened:trolleyOpened,orderArrived:orderArrived,trolleyFoods:trolleyFoods.map(function(p){return p.foodIndex;}),served:tableDishes.map(function(d){return d.node.foodIndex;})};},
      teleport: function (x, z, y, p) {
        spawn.set(x, 1.62, z); yaw = y === undefined ? yaw : y; pitch = p === undefined ? pitch : p;
        applyLook();
      }
    };
    // 场景已就绪并呈现首帧后，再开始下载 12 款点心模型（约 74MB）。
    // 期间点单/叫推车/交单都有 !foodFactory / !stackController 保护，会提示“点心还在准备”。
    setTimeout(makeFoodProps, 1200);
  });

  if(!window.TEA_EXISTING_APP)app.start();
})();
