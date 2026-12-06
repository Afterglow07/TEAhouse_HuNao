/* Standalone storyboard demo: existing porcelain -> tea mist -> existing room. */
(function(){
 'use strict';
 var original=TeaOpening.frame,started=false,closed=false,paused=false,time=0,duration=11,stage,pot,nozzle,cup,liquor,stream,ripple,steam=[],lastContext;
 var stageX=1.82,stageZ=-1.18,cupX=stageX+.05,cupY=.797,cupZ=stageZ;
 var ui=document.createElement('section');ui.id='tea-demo-ui';ui.setAttribute('aria-label','斟茶入席动画小样');
 ui.innerHTML='<header class="tea-demo-head"><p>斟茶入席 · 动画小样</p><div class="tea-demo-actions"><button id="tea-demo-pause" disabled aria-pressed="false">暂停</button><button id="tea-demo-skip" disabled>跳过小样</button></div></header><div id="tea-demo-fog" aria-hidden="true"></div><div id="tea-demo-loading"><h1>一盅两件</h1><p role="status">正在准备茶具与茶楼…</p></div><p id="tea-demo-caption"></p><div id="tea-demo-end"><h1>胡闹茶楼</h1><p>茶已斟好，等你入席。</p><button id="tea-demo-replay">重播动画</button><button id="tea-demo-enter">进入茶楼体验</button></div>';
 document.body.appendChild(ui);document.body.classList.add('tea-demo-active');
 var pauseButton=ui.querySelector('#tea-demo-pause'),fog=ui.querySelector('#tea-demo-fog'),caption=ui.querySelector('#tea-demo-caption'),end=ui.querySelector('#tea-demo-end');end.inert=true;
 function smooth(a,b,v){var t=pc.math.clamp((v-a)/(b-a),0,1);return t*t*t*(t*(t*6-15)+10);}
 function clone(name,parent){var src=teahouse.root.findByName(name);if(!src)throw new Error('Missing demo source '+name);var e=src.clone();e.name='TeaDemo_'+name;parent.addChild(e);e.setPosition(src.getPosition());function unbatch(n){n.enabled=true;if(n.render){n.render.batchGroupId=-1;n.render.meshInstances.forEach(function(m){m.visible=true;m.castShadow=false;m.receiveShadow=true;});}n.children.forEach(unbatch);}unbatch(e);return e;}
 function paintTexture(app,ring){var c=document.createElement('canvas');c.width=c.height=128;var g=c.getContext('2d');if(ring){g.strokeStyle='rgba(255,220,145,.7)';g.lineWidth=2;g.beginPath();g.arc(64,64,43,0,Math.PI*2);g.stroke();}else{var grad=g.createRadialGradient(64,64,3,64,64,62);grad.addColorStop(0,'rgba(255,248,233,.65)');grad.addColorStop(.35,'rgba(255,248,233,.28)');grad.addColorStop(1,'rgba(255,248,233,0)');g.fillStyle=grad;g.fillRect(0,0,128,128);}var tex=new pc.Texture(app.graphicsDevice,{mipmaps:true});tex.setSource(c);return tex;}
 function transparentMaterial(texture,opacity){var m=new pc.StandardMaterial();m.diffuse.set(1,1,1);m.emissive.set(.85,.80,.71);m.emissiveMap=texture;m.opacityMap=texture;m.opacityMapChannel='a';m.opacity=opacity;m.blendType=pc.BLEND_NORMAL;m.depthWrite=false;m.cull=pc.CULLFACE_NONE;m.update();return m;}
 function build(ctx){
  stage=new pc.Entity('TeaPourDemoStage');ctx.app.root.addChild(stage);
  var table=clone('table_set_1',stage),tp=table.getPosition().clone();table.setPosition(stageX,tp.y,stageZ);
  var tray=clone('tea_tray_1',stage);tray.setPosition(stageX-.06,tray.getPosition().y,stageZ);
  var source=teahouse.root.findByName('teapot_body_1').getPosition().clone();pot=new pc.Entity('TeaDemo_PourPivot');stage.addChild(pot);
  ['body','lid','knob','spout','handle'].forEach(function(part){var e=clone('teapot_'+part+'_1',pot),src=teahouse.root.findByName('teapot_'+part+'_1').getPosition();e.setLocalPosition(src.x-source.x,src.y-source.y,src.z-source.z);});
  nozzle=new pc.Entity('TeaDemo_Nozzle');pot.addChild(nozzle);nozzle.setLocalPosition(.14,.057,0);
  cup=clone('tea_cup_1_0',stage);cup.setPosition(cupX,cupY,cupZ);liquor=clone('tea_liquor_1_0',stage);liquor.setPosition(cupX,.81,cupZ);
  var tea=new pc.StandardMaterial();tea.diffuse.set(.48,.25,.07);tea.useMetalness=true;tea.metalness=0;tea.shininess=100;tea.opacity=.88;tea.blendType=pc.BLEND_NORMAL;tea.update();stream=new pc.Entity('TeaDemo_TeaStream');stream.addComponent('render',{type:'cylinder',material:tea,castShadows:false});stage.addChild(stream);
  var steamTex=paintTexture(ctx.app,false);for(var i=0;i<12;i++){var m=transparentMaterial(steamTex,.1),p=new pc.Entity('TeaDemo_Steam_'+i);p.addComponent('render',{type:'plane',material:m,castShadows:false,receiveShadows:false});stage.addChild(p);steam.push({node:p,material:m,phase:i/12});}
  ripple=new pc.Entity('TeaDemo_Ripple');ripple.addComponent('render',{type:'plane',material:transparentMaterial(paintTexture(ctx.app,true),.3),castShadows:false});stage.addChild(ripple);
  var fill=new pc.Entity('TeaDemo_PorcelainLight');fill.addComponent('light',{type:'omni',color:new pc.Color(1,.85,.63),intensity:.55,range:1.6,castShadows:false});fill.setPosition(stageX+.12,1.3,stageZ+.5);stage.addChild(fill);
 }
 function draw(ctx){
  var t=time,lift=smooth(1.1,2.5,t)*(1-smooth(4.9,6.3,t)),tilt=smooth(1.6,2.7,t)*(1-smooth(4.9,6.3,t));
  stage.enabled=t<6.95;pot.setPosition(stageX-.12+.04*lift,.853+.22*lift,stageZ);pot.setEulerAngles(0,0,-58*tilt);
  var fill=smooth(2.5,5,t),surface=.81+.026*fill;liquor.setPosition(cupX,surface,cupZ);
  var flowing=smooth(2.5,2.8,t)*(1-smooth(4.7,5,t));stream.enabled=flowing>.01;
  if(stream.enabled){var a=nozzle.getPosition().clone(),b=new pc.Vec3(cupX,surface+.002,cupZ),mid=a.clone().add(b).mulScalar(.5);stream.setPosition(mid);stream.lookAt(b);stream.rotateLocal(90,0,0);stream.setLocalScale(.0038*flowing,a.distance(b),.0038*flowing);}
  var ring=(t*.85)%1;ripple.enabled=flowing>.01;ripple.setPosition(cupX,surface+.002,cupZ);ripple.setLocalScale(.025+.035*ring,1,.025+.035*ring);ripple.render.meshInstances[0].material.opacity=.35*(1-ring)*flowing;ripple.render.meshInstances[0].material.update();
  var focus=smooth(4.5,6.2,t),rise=smooth(.8,3,t),lookY=.875+.09*lift-.03*focus;
  if(t<6.95){ctx.camera.camera.fov=innerWidth/innerHeight<.85?64-2*focus:38-3*focus;ctx.camera.setPosition(stageX+.26-.06*focus,1.19-.1*focus,stageZ+.52-.12*focus);ctx.camera.lookAt(new pc.Vec3(stageX-.015+.06*focus,lookY,stageZ));}
  else{var wide=smooth(7,10.8,t);ctx.camera.camera.fov=68;ctx.camera.setPosition(1.82,1.62,1.1-.25*wide);ctx.camera.setEulerAngles(-12,0,0);}
  steam.forEach(function(s,i){var u=(t*.17+s.phase)%1,alpha=Math.sin(Math.PI*u)*.34*rise;s.node.setPosition(cupX+Math.sin(u*6+i)*.025,cupY+.04+u*.42,cupZ+Math.cos(u*4+i)*.022);s.node.setRotation(ctx.camera.getRotation());s.node.rotateLocal(90,0,0);var size=.055+u*.20;s.node.setLocalScale(size,1,size);s.material.opacity=alpha;s.material.update();});
  fog.style.opacity=String(smooth(5.8,6.95,t)*(1-smooth(7,8.65,t)));
  caption.textContent=t<2.4?'一盅清茶，慢慢斟。':t<5.8?'一盅两件，留一点慢时光。':'';caption.style.opacity=String(t<5.8?smooth(.4,1.2,t)*(1-smooth(5.1,5.8,t)):0);
  var done=t>=duration;end.classList.toggle('shown',done);end.inert=!done;pauseButton.disabled=done;ctx.app.renderNextFrame=true;
 }
 function replay(){if(!started||closed)return;time=TeaOpening.reducedMotion?duration:0;paused=false;pauseButton.textContent='暂停';pauseButton.setAttribute('aria-pressed','false');end.classList.remove('shown');end.inert=true;if(TeaOpening.reducedMotion)draw(lastContext);lastContext.app.renderNextFrame=true;}
 function enter(){if(!started||closed)return;closed=true;stage.destroy();lastContext.camera.camera.fov=68;ui.remove();document.body.classList.remove('tea-demo-active');document.getElementById('opening-skip').click();}
 pauseButton.onclick=function(){paused=!paused;pauseButton.textContent=paused?'继续':'暂停';pauseButton.setAttribute('aria-pressed',String(paused));};ui.querySelector('#tea-demo-skip').onclick=enter;ui.querySelector('#tea-demo-enter').onclick=enter;ui.querySelector('#tea-demo-replay').onclick=replay;
 TeaOpening.frame=function(dt,ctx){
  if(closed){original(dt,ctx);return;}
  lastContext=ctx;if(!TeaOpening.ready){original(dt,ctx);return;}
  if(!started){build(ctx);started=true;ui.querySelector('#tea-demo-loading').hidden=true;pauseButton.disabled=false;ui.querySelector('#tea-demo-skip').disabled=false;pauseButton.focus();if(TeaOpening.reducedMotion){time=duration;draw(ctx);return;}}
  if(document.hidden){ctx.app.renderNextFrame=false;return;}
  if(time>=duration||paused){ctx.app.renderNextFrame=false;return;}
  time=Math.min(duration,time+dt);draw(ctx);
 };
 window.TeaPourDemo={replay:replay,enter:enter,get state(){return {started:started,closed:closed,paused:paused,time:time,duration:duration,phase:time<2.5?'closeup':time<5?'pour':time<6.95?'steam':'wide',stageVisible:!!stage&&stage.enabled};}};
})();
