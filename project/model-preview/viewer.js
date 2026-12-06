import * as T from 'three';
import {OrbitControls} from './vendor/OrbitControls.js';
import {GLTFLoader} from './vendor/GLTFLoader.js';
import {RoomEnvironment} from './vendor/RoomEnvironment.js';
import {showDiscovery} from './experiences.js';
import {createClock} from './clock.js';
import {createMenuExplorer} from './menu-explorer.js';
const $=id=>document.getElementById(id),stage=$('stage');
showDiscovery('morning');
let renderer,scene,camera,controls,model,preset=null;
let selectedTime='morning',lightBlend=null;
const lightProfiles={
 // 清早：低角度暖阳，柔和金色，室内微暖
 morning:{background:'#e8cfa8',sky:'#ffd9a0',ground:'#8a7d63',ambient:1.05,sunColor:'#ffb86b',sun:2.3,sunPosition:[-6,2,3],fillColor:'#cfe0f5',fill:.5,warm:2.2,warmColor:'#ffb266',environment:.42,exposure:.9},
 // 近午：高角度白光，通透明亮，室内几乎不用暖灯
 noon:{background:'#dfe8ea',sky:'#ffffff',ground:'#7d8d80',ambient:2.2,sunColor:'#fffaf0',sun:3.1,sunPosition:[0,9,1],fillColor:'#e8f2ff',fill:1.05,warm:0,warmColor:'#ffd9a0',environment:.72,exposure:1.1},
 // 夜里：冷蓝环境 + 强烈室内暖灯，明暗对比最大
 night:{background:'#16202c',sky:'#8fa6c9',ground:'#2b3640',ambient:.3,sunColor:'#7f9fd4',sun:.08,sunPosition:[-3,7,4],fillColor:'#9fb8e0',fill:.22,warm:16,warmColor:'#ff9a3c',environment:.14,exposure:.86}
};
const center=new T.Vector3(0,1,0),home=new T.Vector3(5,3.6,6);
let homeRadius=8.5;
let ready=false,dirty=true,renderedFrames=0,explorer=null;

// ---- 走进茶楼：第一人称漫游 ----
// 模型是 Hi3D 生成的单个整体网格，内部空间真实存在，但没有独立碰撞体；
// 用一个略小于模型包围盒的活动范围限制，避免走出茶楼或掉到地面以下。
const walkBounds={minX:-1.25,maxX:1.25,minZ:-1.45,maxZ:1.55,eyeY:0.98};
let walking=false,yaw=0,pitch=0;
let dragging=false,lastX=0,lastY=0;
const keys=new Set();
function applyLook(){camera.rotation.order='YXZ';camera.rotation.set(pitch,yaw,0);}
function setWalkHUD(on){
  const hud=$('walk-hud');if(hud)hud.hidden=!on;
  const enter=$('walk-enter');if(enter)enter.setAttribute('aria-pressed',String(on));
  const hint=$('hint');if(hint)hint.textContent=on?'拖动环顾 · WASD 走动 · 1/2/3 换时段 · ESC 退出':'拖动旋转 · 滚轮缩放 · 右键平移';
  const hudText=$('walk-hud-text');
  if(hudText)hudText.textContent='拖动环顾 · WASD 走动 · 1/2/3 换时段 · ESC 退出';
}
function enterWalk(){
  if(!ready)return;
  walking=true;keys.clear();dragging=false;preset=null;
  controls.enabled=false;
  camera.up.set(0,1,0);
  camera.position.set(0,walkBounds.eyeY,1.45);
  yaw=0;pitch=0;applyLook();
  setWalkHUD(true);
  // 不请求鼠标锁定：WorkBuddy 右侧面板是 iframe，浏览器会禁止 pointer lock。
  // 改用「按住拖动」环顾，任何环境都能用。
  dirty=true;
}
function exitWalk(){
  if(!walking)return;
  walking=false;keys.clear();dragging=false;
  controls.enabled=true;
  camera.up.set(0,1,0);camera.position.copy(home);
  controls.target.copy(center);camera.lookAt(center);controls.update();
  setWalkHUD(false);dirty=true;
}
function updateWalk(dt){
  if(!walking)return;
  let fwd=0,side=0;
  if(keys.has('KeyW')||keys.has('ArrowUp'))fwd+=1;
  if(keys.has('KeyS')||keys.has('ArrowDown'))fwd-=1;
  if(keys.has('KeyD')||keys.has('ArrowRight'))side+=1;
  if(keys.has('KeyA')||keys.has('ArrowLeft'))side-=1;
  if(!fwd&&!side)return;
  const len=Math.hypot(fwd,side);fwd/=len;side/=len;
  const step=1.15*dt;
  camera.position.x=Math.max(walkBounds.minX,Math.min(walkBounds.maxX,camera.position.x+(-Math.sin(yaw)*fwd+Math.cos(yaw)*side)*step));
  camera.position.z=Math.max(walkBounds.minZ,Math.min(walkBounds.maxZ,camera.position.z+(-Math.cos(yaw)*fwd-Math.sin(yaw)*side)*step));
  camera.position.y=walkBounds.eyeY;
  dirty=true;
}
$('walk-enter')?.addEventListener('click',()=>walking?exitWalk():enterWalk());
$('walk-exit')?.addEventListener('click',exitWalk);
// 按住拖动环顾：左键/触摸都可用，不依赖鼠标锁定。
function startDrag(x,y){if(!walking)return;dragging=true;lastX=x;lastY=y;}
function moveDrag(x,y){
  if(!walking||!dragging)return;
  yaw-=(x-lastX)*0.0042;pitch-=(y-lastY)*0.0042;
  lastX=x;lastY=y;
  pitch=Math.max(-1.3,Math.min(1.3,pitch));applyLook();dirty=true;
}
function endDrag(){dragging=false;}
document.addEventListener('keydown',e=>{
  if(document.querySelector('dialog[open]'))return;
  if(!walking)return;
  if(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)){keys.add(e.code);e.preventDefault();return;}
  if(e.code==='Escape'){exitWalk();return;}
  // setTime 定义在 try 块作用域内，这里通过点击对应按钮触发，避免作用域问题。
  if(e.code==='Digit1')$('morning')?.click();
  if(e.code==='Digit2')$('noon')?.click();
  if(e.code==='Digit3')$('night')?.click();
});
document.addEventListener('keyup',e=>keys.delete(e.code));
function failure(message){$('loading').hidden=true;$('error-message').textContent=message;$('error').hidden=false;}
$('retry').onclick=()=>location.reload();
 try{
 renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1;stage.append(renderer.domElement);
 // 漫游中按住拖动环顾（鼠标 + 触摸），此时 renderer 已就绪。
 renderer.domElement.addEventListener('mousedown',e=>{if(e.button===0)startDrag(e.clientX,e.clientY);});
 window.addEventListener('mousemove',e=>moveDrag(e.clientX,e.clientY));
 window.addEventListener('mouseup',endDrag);
 renderer.domElement.addEventListener('touchstart',e=>{if(!walking||e.touches.length!==1)return;const t=e.touches[0];startDrag(t.clientX,t.clientY);},{passive:true});
 renderer.domElement.addEventListener('touchmove',e=>{if(!walking||e.touches.length!==1)return;const t=e.touches[0];moveDrag(t.clientX,t.clientY);e.preventDefault();},{passive:false});
 window.addEventListener('touchend',endDrag);
 scene=new T.Scene();scene.background=new T.Color(lightProfiles.morning.background);camera=new T.PerspectiveCamera(36,1,.01,100);camera.position.copy(home);
 controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.minDistance=2.1;controls.maxDistance=18;controls.target.copy(center);controls.maxPolarAngle=Math.PI*.95;controls.addEventListener('change',()=>dirty=true);controls.addEventListener('start',()=>{preset=null;renderer.domElement.style.opacity='1';});
 const pm=new T.PMREMGenerator(renderer),room=new RoomEnvironment();const env=pm.fromScene(room,.04);scene.environment=env.texture;scene.environmentIntensity=.65;room.dispose();pm.dispose();
 const ambient=new T.HemisphereLight('#fff3e2','#708373',2);scene.add(ambient);
 const sun=new T.DirectionalLight('#fff3de',2.4);sun.position.set(-3,6,4);scene.add(sun);
 const fill=new T.DirectionalLight('#dfe9ff',.9);fill.position.set(4,3,-4);scene.add(fill);
 const warm=new T.PointLight('#ffbd70',0,10,2);warm.position.set(0,2.7,.5);scene.add(warm);
 function resize(){const w=stage.clientWidth,h=stage.clientHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(T.MathUtils.degToRad(36)/2)*Math.max(1,1.05/camera.aspect)));camera.updateProjectionMatrix();dirty=true;}new ResizeObserver(resize).observe(stage);resize();
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 function snapshotLight(){return {background:scene.background.clone(),sky:ambient.color.clone(),ground:ambient.groundColor.clone(),ambient:ambient.intensity,sunColor:sun.color.clone(),sun:sun.intensity,sunPosition:sun.position.clone(),fillColor:fill.color.clone(),fill:fill.intensity,warm:warm.intensity,warmColor:warm.color.clone(),environment:scene.environmentIntensity,exposure:renderer.toneMappingExposure};}
 function applyLight(from,profile,t){
  for(const [object,key,field] of [[scene,'background','background'],[ambient,'color','sky'],[ambient,'groundColor','ground'],[sun,'color','sunColor'],[fill,'color','fillColor'],[warm,'color','warmColor']])object[key].copy(from[field]).lerp(new T.Color(profile[field]),t);
  ambient.intensity=T.MathUtils.lerp(from.ambient,profile.ambient,t);sun.intensity=T.MathUtils.lerp(from.sun,profile.sun,t);fill.intensity=T.MathUtils.lerp(from.fill,profile.fill,t);warm.intensity=T.MathUtils.lerp(from.warm,profile.warm,t);
  sun.position.copy(from.sunPosition).lerp(new T.Vector3(...profile.sunPosition),t);scene.environmentIntensity=T.MathUtils.lerp(from.environment,profile.environment,t);renderer.toneMappingExposure=T.MathUtils.lerp(from.exposure,profile.exposure,t);
  stage.style.backgroundColor=scene.background.getStyle();dirty=true;
 }
 applyLight(snapshotLight(),lightProfiles.morning,1);
 let clock=null;
 function setTime(name){
  if(!lightProfiles[name])return;
  selectedTime=name;lightBlend={from:snapshotLight(),profile:lightProfiles[name],start:performance.now()};
  for(const id of Object.keys(lightProfiles))$(id).setAttribute('aria-pressed',String(id===name));
  document.body.dataset.time=name;showDiscovery(name);clock?.setTime(name,true);dirty=true;
 }
 for(const id of Object.keys(lightProfiles))$(id).onclick=()=>setTime(id);
 let last=performance.now();
 function loop(now){requestAnimationFrame(loop);if(document.hidden){last=now;return;}const dt=Math.min((now-last)/1000,.1);last=now;
  explorer?.update();
  if(lightBlend){const a=lightBlend,t=reduced.matches?1:T.MathUtils.clamp((now-a.start)/1800,0,1);applyLight(a.from,a.profile,t*t*(3-2*t));if(t===1)lightBlend=null;}
  // 漫游时绝不调用 controls.update()：它会用旧球坐标覆盖第一人称相机位置。
  if(walking){updateWalk(dt);if(dirty){renderer.render(scene,camera);renderedFrames++;dirty=false;}return;}
  if(preset){
   const a=preset,t=reduced.matches?1:T.MathUtils.clamp((now-a.start)/a.duration,0,1);
   if(t>=.4&&!a.applied){
    controls.enableDamping=false;controls.update();controls.target.copy(center);
    camera.up.set(0,1,0);camera.position.setFromSpherical(a.to).add(center);camera.lookAt(center);controls.update();controls.enableDamping=true;a.applied=true;dirty=true;
   }
   const phase=t<.4?t/.4:(t-.4)/.6;
   const ease=phase*phase*(3-2*phase);
   renderer.domElement.style.opacity=String(t<.4?a.opacity*(1-ease):ease);
   if(t===1){renderer.domElement.style.opacity='1';preset=null;}
  }
  controls.update();if(!dirty)return;renderer.render(scene,camera);renderedFrames++;dirty=false;
 }requestAnimationFrame(loop);
 new GLTFLoader().load(new URLSearchParams(location.search).has('original')?'./model.glb':'./茶楼地面修正版.glb',g=>{
  model=g.scene;model.updateMatrixWorld(true);const bounds=new T.Box3().setFromObject(model),size=bounds.getSize(new T.Vector3()),origin=bounds.getCenter(new T.Vector3());const scale=4/Math.max(size.x,size.y,size.z);model.scale.setScalar(scale);model.position.set(-origin.x*scale,-bounds.min.y*scale,-origin.z*scale);scene.add(model);
  // 叠加真正会走针的 3D 挂钟（原始 Hi3D 模型不变）
  clock=createClock(scene,T);clock.setTime(selectedTime,false);
  const fitted=new T.Box3().setFromObject(model);center.copy(fitted.getCenter(new T.Vector3()));controls.target.copy(center);home.set(5,center.y+3.4,6);camera.position.copy(home);
  homeRadius=home.distanceTo(center);controls.minDistance=fitted.getBoundingSphere(new T.Sphere()).radius*1.08;
  let triangles=0,vertices=0,meshes=0;const materials=new Set(),textures=new Set();model.traverse(o=>{if(o.isMesh){meshes++;triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;vertices+=o.geometry.attributes.position.count;const mats=Array.isArray(o.material)?o.material:[o.material];for(const m of mats){materials.add(m);for(const value of Object.values(m))if(value?.isTexture)textures.add(value);}}});
  const images=[...textures].map(t=>({width:t.image?.width,height:t.image?.height}));
  if(new URLSearchParams(location.search).has('inspect'))window.floorInspection={model,scene,camera,controls,T,renderer};
  $('info').textContent=`${new URLSearchParams(location.search).has('original')?'原始模型':'地面修补副本'}；${Math.round(triangles).toLocaleString('zh-CN')} 三角面；${meshes} 个网格；${materials.size} 个材质。`;
  $('loading').hidden=true;document.querySelectorAll('button').forEach(b=>b.disabled=false);ready=true;dirty=true;
  explorer=createMenuExplorer({T,stage,camera,controls});
  window.modelPreview={get ready(){return ready;},get mode(){return selectedTime;},get lightTransitioning(){return !!lightBlend;},get lighting(){return {background:scene.background.getHexString(),ambient:ambient.intensity,sun:sun.intensity,warm:warm.intensity,sunPosition:sun.position.toArray()};},get frames(){return renderedFrames;},get drawCalls(){return renderer.info.render.calls;},triangles,vertices,meshes,materials:materials.size,images,originalBounds:{size:size.toArray(),center:origin.toArray()},get camera(){return camera.position.toArray();},get target(){return controls.target.toArray();},get transitioning(){return !!preset;},get radius(){return camera.position.distanceTo(controls.target);},get walking(){return walking;},get look(){return {yaw,pitch};},get walkBounds(){return {...walkBounds};},get clock(){return clock?{time:clock.time,label:clock.label,position:clock.mesh.position.toArray()}:null;},enterWalk,exitWalk};
 },e=>{const pct=e.total?Math.round(e.loaded/e.total*100):0;$('progress').value=pct;$('load-state').textContent=e.total?`模型读取 ${pct}% · 随后解码贴图`:`已读取 ${(e.loaded/1e6).toFixed(1)} MB`;},e=>{console.error(e);failure('模型未能加载，请确认项目中的GLB文件仍存在，再重新加载。');});
 function changeView(name){
  // Flush remaining manual-orbit inertia before capturing a new transition.
  controls.enableDamping=false;controls.update();controls.enableDamping=true;
  const from=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
  let theta=from.theta,phi=from.phi,radius=from.radius;
  if(name==='home'){const h=new T.Spherical().setFromVector3(home.clone().sub(center));theta=h.theta;phi=h.phi;radius=homeRadius;}
  if(name==='front'){theta=0;phi=Math.PI/2-.12;}
  if(name==='back'){theta=Math.PI;phi=Math.PI/2-.12;}
  if(name==='top'){theta=0;phi=.055;}


  // Named views use a fixed pose behind a fade, avoiding long orbital motion
  // and azimuth ambiguity near the top-view pole. Manual orbit stays available.
  preset={start:performance.now(),duration:650,to:new T.Spherical(radius,phi,theta),opacity:Number(renderer.domElement.style.opacity||1),applied:false};
  for(const id of ['home','front','back','top'])$(id).setAttribute('aria-pressed',String(id===name));
  dirty=true;
 }
 for(const id of ['home','front','back','top'])$(id).onclick=()=>changeView(id);
 $('wire').onclick=()=>{const active=$('wire').getAttribute('aria-pressed')!=='true';$('wire').setAttribute('aria-pressed',String(active));model?.traverse(o=>{if(o.isMesh)for(const m of Array.isArray(o.material)?o.material:[o.material])m.wireframe=active;});dirty=true;};
 $('capture').onclick=()=>{renderer.render(scene,camera);const a=document.createElement('a');a.download=`胡闹茶楼-${{morning:'清早',noon:'近午',night:'夜里'}[selectedTime]}.png`;a.href=renderer.domElement.toDataURL('image/png');a.click();};
 renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();failure('显卡上下文中断，请关闭其他大型三维页面后重新加载。');});
}catch(e){console.error(e);failure('当前浏览器无法启动三维显示，请使用支持WebGL的浏览器重试。');}

