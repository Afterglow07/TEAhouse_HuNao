import * as THREE from 'three';
import { OrbitControls } from 'three/addons/OrbitControls.js';

const $ = (id) => document.getElementById(id);
const sourceData = {
  night: {url:'https://www.zhihu.com/question/54779319/answer/2055340641928975336', title:'为什么广东早茶没有办法在全国铺开', note:'个人回忆 · 地点和年代待核 · 接口摘要已读，全文待复核'},
  day: {url:'https://www.zhihu.com/question/274578101/answer/413975544', title:'正宗的广式早茶有哪些套路、规矩或规定动作', note:'家庭饮茶经历 · 地点与发表背景待核 · 接口摘要已读，全文待复核'},
  cart: {url:'https://www.zhihu.com/question/25362257/answer/157152490', title:'为什么广州盛行饮早茶', note:'童年回忆 · 年代待核 · 接口摘要已读，全文待复核'}
};
let state={mode:'day', trail:[], openQuestions:[]};
let savedNotice='';
try { const raw=localStorage.getItem('hunaoteahouse-time-v1'); if(raw){const s=JSON.parse(raw);if(s.schemaVersion===1&&['day','night'].includes(s.mode)){state={mode:s.mode,trail:Array.isArray(s.trail)?s.trail.filter(x=>typeof x==='string').slice(0,20):[],openQuestions:Array.isArray(s.openQuestions)?s.openQuestions.filter(x=>typeof x==='string').slice(0,10):[]};savedNotice='已恢复你上次保存的茶楼';}} }catch{savedNotice='本地记录无法读取，已打开新的茶楼';}
function sourceHTML(key){const s=sourceData[key];return `<div class="source"><a href="${s.url}" target="_blank" rel="noopener noreferrer">原回答 · ${s.title}</a><p>${s.note}</p></div>`;}
function remember(label){if(!state.trail.includes(label))state.trail.push(label);renderTrail();}
function renderTrail(){const list=$('trail-list');list.replaceChildren();for(const label of state.trail){const li=document.createElement('li');li.textContent=label;list.append(li);}$('open-question').textContent=state.openQuestions.length?'留着再找答案：'+state.openQuestions.join('；'):'';}
function toast(text){$('toast').textContent=text;$('toast').hidden=false;clearTimeout(toast.timer);toast.timer=setTimeout(()=>$('toast').hidden=true,3600);}
function finding(){const night=state.mode==='night';$('finding').innerHTML=night
  ?`<h2>原来，夜里也有一席茶。</h2><p>一位答主回忆，不同时间段有不同的饮茶节奏，夜茶曾经也很热闹。他又提到，记忆中的夜茶后来停开了。</p><p class="context">这是一个人的经历。它提示我们曾有夜茶，尚不能说明哪家店现在夜里营业。</p><details><summary>这条发现从哪里来？</summary>${sourceHTML('night')}</details>`
  :`<h2>早茶，也可以一路饮到中午。</h2><p>一位答主讲到，家里常常九、十点才到茶楼，边吃边聊到中午，再打包一些点心带回家。</p><p class="context">这是答主的家庭经历。早茶在这段叙述里，也是一段可以慢慢度过的相处时间。</p><details><summary>这条发现从哪里来？</summary>${sourceHTML('day')}</details>`;
  $('time-display').textContent=night?'22:00':'10:00';$('time-caption').textContent=night?'天黑了，这席茶还可以怎样开始？':'天亮的时候，先来饮杯茶。';
  $('day').setAttribute('aria-pressed',String(!night));$('night').setAttribute('aria-pressed',String(night));
  $('followup').textContent=night?'夜茶后来怎样了？':'为什么能一路坐到中午？';$('compare').textContent=night?'快到中午才去呢？':'换到夜里，会是什么经历？';
}
function closeDetail(){ $('detail').hidden=true; sceneAPI?.home(); }
function showDetail(html,target){const d=$('detail');d.innerHTML=html+'<button class="plain close" id="close-detail">收起，继续改茶楼</button>';d.hidden=false;$('close-detail').onclick=closeDetail;sceneAPI?.focus(target);}
function switchMode(mode){if(state.mode===mode)return;state.mode=mode;closeDetail();finding();remember(mode==='night'?'改到夜里 · 遇见夜茶回忆':'改回白天 · 遇见近午饮茶');sceneAPI?.setMode(mode);}
$('day').onclick=()=>switchMode('day');$('night').onclick=()=>switchMode('night');
$('followup').onclick=()=>{
  if(state.mode==='night'){
    showDetail(`<h3>这段夜茶记忆，有一个“后来”。</h3><p>答主的回忆同时包含夜茶的热闹和后来停开这两个部分。同一段经历里，生活也在变化。</p><p>现有摘要没有说明停开的具体原因。我们暂时不能把它归因为租金、作息或其他条件。</p>${sourceHTML('night')}<p class="context">还值得找的材料：是哪一个地点、哪一个年代，又为什么改变？</p>`,'window');
    if(!state.openQuestions.includes('这段夜茶为什么停开'))state.openQuestions.push('这段夜茶为什么停开');remember('追问 · 夜茶的后来');
  }else{
    showDetail(`<h3>这段时间，连着一家人的生活。</h3><p>这位答主描述的是家人边吃边聊，把午饭一起吃完，有时还为家里人带回食物的经历。</p><p>它帮助我们理解一种时间安排，但不能单凭这一条材料解释所有茶楼的久坐规则。我们先保留这段具体的家庭经验。</p>${sourceHTML('day')}`,'table');remember('追问 · 一家人的饮茶时间');
  }
};
$('compare').onclick=()=>{showDetail(`<h3>同样饮茶，两种时间经验。</h3><div class="comparison"><p><strong>近午才离开的家庭</strong><br>一位答主描述，家里九、十点到店，吃点心、冲茶、聊天，直到中午。</p>${sourceHTML('day')}</div><div class="comparison"><p><strong>夜里的热闹与变化</strong><br>另一位答主回忆，夜茶也曾吸引许多人，同时提到后来停开。</p>${sourceHTML('night')}</div><p class="context">两条回答各有自己的情境，地点与年代尚未核齐，不能据此推断两地差异或普遍规律。</p>`,'window');remember('比较 · 白天与夜里的不同经历');};
function cartStory(){showDetail(`<h3>点心车曾是会走动的菜单。</h3><p>一位答主回忆，小时候会从推车上的蒸笼里挑点心，拿取后再在点心纸上盖章。</p><p>在这段记忆中，挑选点心也有看、等和走近的过程。画面里的车是据此设计的示意。</p>${sourceHTML('cart')}`,'cart');remember('遇见 · 推车与盖章的记忆');}
$('cart-story').onclick=cartStory;
$('save').onclick=()=>{try{localStorage.setItem('hunaoteahouse-time-v1',JSON.stringify({...state,schemaVersion:1,savedAt:new Date().toISOString(),sources:sourceData}));toast('已保存在这个浏览器，包括遇见的经历与待解问题。');}catch{toast('浏览器暂时不能保存本地记录，你可以继续体验。');}};
$('reset-camera').onclick=()=>sceneAPI?.home();
let sceneAPI;
finding();remember(state.mode==='night'?'改到夜里 · 遇见夜茶回忆':'白天 · 遇见近午饮茶');
if(savedNotice)toast(savedNotice);

function buildScene(){
  const stage=$('stage');
  const renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.7));renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.25;stage.append(renderer.domElement);
  const scene=new THREE.Scene();scene.background=new THREE.Color('#e5ece8');
  const camera=new THREE.PerspectiveCamera(35,1,.1,100);const homePos=new THREE.Vector3(9,7.8,11.6),homeTarget=new THREE.Vector3(0,.9,0);camera.position.copy(homePos);
  const controls=new OrbitControls(camera,renderer.domElement);controls.target.copy(homeTarget);controls.enableDamping=true;controls.enablePan=false;controls.minDistance=7;controls.maxDistance=21;controls.minPolarAngle=.35;controls.maxPolarAngle=1.35;controls.minAzimuthAngle=-.65;controls.maxAzimuthAngle=1.5;
  const mat=(color,extra={})=>new THREE.MeshStandardMaterial({color,roughness:.82,...extra});
  const wood=mat('#745037'),darkwood=mat('#443c2d'),bamboo=mat('#c9a26c'),green=mat('#436b55'),wall=mat('#ded4b5'),cream=mat('#ded4bf'),porcelain=mat('#e7e7d9'),metal=mat('#666c62');
  function mesh(geo,material,x,y,z,parent=scene){const m=new THREE.Mesh(geo,material);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
  const box=(w,h,d,m,x,y,z,g)=>mesh(new THREE.BoxGeometry(w,h,d),m,x,y,z,g);
  const cyl=(r1,r2,h,m,x,y,z,g,n=28)=>mesh(new THREE.CylinderGeometry(r1,r2,h,n),m,x,y,z,g);
  const sphere=(r,m,x,y,z,g)=>mesh(new THREE.SphereGeometry(r,16,12),m,x,y,z,g);
  function rod(a,b,r,m,g=scene){const v=new THREE.Vector3().subVectors(b,a);const q=cyl(r,r,v.length(),m,...new THREE.Vector3().addVectors(a,b).multiplyScalar(.5).toArray(),g,10);q.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize());return q;}
  function ring(r,t,m,x,y,z,g=scene){const q=mesh(new THREE.TorusGeometry(r,t,6,32),m,x,y,z,g);q.rotation.x=Math.PI/2;return q;}
  function textPlane(text,w,h,color,bg,x,y,z,g=scene,size=80){const c=document.createElement('canvas');c.width=1024;c.height=256;const ctx=c.getContext('2d');ctx.fillStyle=bg;ctx.fillRect(0,0,c.width,c.height);ctx.fillStyle=color;ctx.font=`600 ${size}px "KaiTi", "Microsoft YaHei", serif`;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,512,128);const tex=new THREE.CanvasTexture(c);tex.colorSpace=THREE.SRGBColorSpace;const q=mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:tex,roughness:1}),x,y,z,g);return q;}
  const hemi=new THREE.HemisphereLight('#fff3db','#728773',2.4);scene.add(hemi);const sun=new THREE.DirectionalLight('#fff0ca',3.2);sun.position.set(-3,8,5);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-6,right:6,top:6,bottom:-6});sun.shadow.bias=-.001;scene.add(sun);
  box(7,.26,5.7,mat('#b5c1b5'),0,-.26,0);box(6.6,.18,5.35,cream,0,-.06,0);
  const tiles=[mat('#dadbc7'),mat('#b8c5b4')];for(let x=0;x<10;x++)for(let z=0;z<8;z++)box(.646,.025,.646,tiles[(x+z)%2],(x-4.5)*.65,.044,(z-3.5)*.65);
  // Two open sides keep the building usable as a miniature cutaway.
  box(6.65,3.2,.14,wall,0,1.55,-2.62);box(.14,3.2,5.3,wall,-3.3,1.55,0);
  box(6.7,.12,.25,darkwood,0,3.15,-2.62);box(.22,.12,5.35,darkwood,-3.3,3.15,0);
  box(6.65,.23,.18,green,0,.15,-2.52);box(.18,.23,5.3,green,-3.19,.15,0);
  const windowGroup=new THREE.Group();scene.add(windowGroup);
  const glassColors=['#bc8a43','#80a5a0','#9d6757','#9eaf84'];
  for(const wx of [-1.85,1.85]){
    box(1.65,1.6,.09,green,wx,1.95,-2.48,windowGroup);
    for(let a=0;a<3;a++)for(let b=0;b<3;b++){const gm=mat(glassColors[(a+b)%4],{emissive:glassColors[(a+b)%4],emissiveIntensity:.06,roughness:.5});box(.43,.4,.04,gm,wx+(a-1)*.5,1.95+(b-1)*.46,-2.414,windowGroup);}
    for(let i=0;i<4;i++){box(.045,1.5,.07,darkwood,wx-.75+i*.5,1.95,-2.38,windowGroup);box(1.55,.035,.07,darkwood,wx,1.26+i*.46,-2.38,windowGroup);}
  }
  textPlane('胡 闹 茶 楼',2.2,.55,'#e2cc91','#385643',0,2.72,-2.48);
  // A wall clock with separately controlled hands.
  const cg=new THREE.Group();cg.position.set(0,1.77,-2.44);scene.add(cg);const face=mesh(new THREE.CircleGeometry(.32,40),new THREE.MeshStandardMaterial({color:'#eee5c8'}),0,0,0,cg);const clockrim=mesh(new THREE.TorusGeometry(.33,.045,8,40),wood,0,0,.01,cg);
  for(let i=0;i<12;i++){const ang=i*Math.PI/6;const tick=box(.018,.045,.01,darkwood,Math.sin(ang)*.265,Math.cos(ang)*.265,.025,cg);tick.rotation.z=-ang;}
  const hourPivot=new THREE.Group();cg.add(hourPivot);box(.025,.15,.015,darkwood,0,.07,.04,hourPivot);const minutePivot=new THREE.Group();cg.add(minutePivot);box(.014,.24,.015,darkwood,0,.11,.045,minutePivot);minutePivot.rotation.z=0;hourPivot.rotation.z=-10*Math.PI/6;
  const glowMat=mat('#e5d2a7',{emissive:'#ffc27a',emissiveIntensity:.1});const warmLights=[];
  for(const lx of [-1.6,1.6]){rod(new THREE.Vector3(lx,3.2,-.6),new THREE.Vector3(lx,2.64,-.6),.014,darkwood);cyl(.1,.37,.23,green,lx,2.58,-.6);cyl(.29,.29,.025,glowMat,lx,2.45,-.6);const light=new THREE.PointLight('#ffc986',0,7,2);light.position.set(lx,2.35,-.6);scene.add(light);warmLights.push(light);}
  // Separate objects can later be replaced by Hi3D GLB assets.
  function teapot(g,x,y,z){sphere(.11,porcelain,x,y,z,g);cyl(.065,.1,.04,porcelain,x,y+.1,z,g);sphere(.027,darkwood,x,y+.14,z,g);rod(new THREE.Vector3(x+.05,y,z),new THREE.Vector3(x+.2,y+.12,z),.028,porcelain,g);const handle=mesh(new THREE.TorusGeometry(.075,.014,6,18),porcelain,x-.1,y+.025,z,g);}
  function chair(x,z,rot){const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=rot;scene.add(g);cyl(.22,.22,.07,bamboo,0,.49,0,g);for(const dx of [-.15,.15])for(const dz of [-.15,.15])rod(new THREE.Vector3(dx,.06,dz),new THREE.Vector3(dx,.48,dz),.023,wood,g);for(const dx of [-.18,.18])rod(new THREE.Vector3(dx,.48,-.16),new THREE.Vector3(dx,.98,-.16),.026,bamboo,g);box(.4,.13,.045,bamboo,0,.9,-.16,g);for(let i=-1;i<=1;i++)box(.018,.28,.025,bamboo,i*.1,.72,-.16,g);return g;}
  function table(x,z){const g=new THREE.Group();g.position.set(x,0,z);scene.add(g);cyl(.66,.66,.11,wood,0,.83,0,g);cyl(.52,.52,.025,mat('#c7b395'),0,.895,0,g);cyl(.07,.11,.69,darkwood,0,.42,0,g);for(let i=0;i<3;i++){const a=i*2*Math.PI/3;rod(new THREE.Vector3(0,.23,0),new THREE.Vector3(Math.sin(a)*.4,.08,Math.cos(a)*.4),.045,darkwood,g);}teapot(g,.1,.98,.04);for(let i=0;i<3;i++){const a=i*2*Math.PI/3;cyl(.06,.04,.07,porcelain,Math.sin(a)*.36,.96,Math.cos(a)*.36,g);cyl(.1,.1,.015,porcelain,Math.sin(a)*.36,.918,Math.cos(a)*.36,g);}cyl(.15,.15,.04,bamboo,-.18,.93,-.2,g);sphere(.065,mat('#ddd0b6'),-.18,.98,-.2,g);return g;}
  table(-1.35,.15);table(1.15,-.7);table(.9,1.5);
  for(const [x,z,a]of[[-2.1,.4,-1.2],[-1,-.8,2.9],[-.7,.85,.6],[1.9,-.65,1.4],[1.05,-1.65,3.1],[.2,1.65,-1.4],[1.55,2.2,.7]])chair(x,z,a);
  // Small stylised tea guests represent scene performance, not source authors.
  function guest(x,z,color,rot){const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=rot;scene.add(g);const cloth=mat(color),skin=mat('#d7ae88');cyl(.16,.2,.35,cloth,0,.81,0,g);sphere(.13,skin,0,1.12,0,g);const hair=sphere(.134,mat('#49483f'),0,1.16,-.025,g);hair.scale.y=.6;for(const dx of [-.09,.09]){box(.1,.32,.12,darkwood,dx,.41,.08,g);rod(new THREE.Vector3(dx*1.5,.94,0),new THREE.Vector3(dx*1.8,.82,.2),.044,skin,g);}return g;}
  guest(-2.1,.4,'#789281',1.4);guest(1.05,-1.65,'#b29172',0);guest(1.55,2.2,'#92867b',2.7);
  const cart=new THREE.Group();cart.position.set(-2.2,.04,1.72);scene.add(cart);
  for(const y of [.28,.86])box(.83,.055,.58,wood,0,y,0,cart);for(const x of [-.37,.37])for(const z of [-.25,.25]){box(.035,.85,.035,metal,x,.54,z,cart);const wheel=cyl(.085,.085,.04,darkwood,x,.1,z,cart,16);wheel.rotation.x=Math.PI/2;}
  for(const [x,z]of[[-.19,-.12],[.17,.12]])for(let i=0;i<3;i++){cyl(.155,.155,.11,bamboo,x,.95+i*.12,z,cart);ring(.15,.012,darkwood,x,1.01+i*.12,z,cart);}
  rod(new THREE.Vector3(-.45,.65,-.26),new THREE.Vector3(-.45,.99,-.26),.02,metal,cart);rod(new THREE.Vector3(-.45,.99,-.26),new THREE.Vector3(-.45,.99,.26),.02,metal,cart);
  // Birdcage rings and uprights are deliberately light geometry.
  const cage=new THREE.Group();cage.position.set(-2.88,2,1.5);scene.add(cage);for(const y of [-.2,0,.2])ring(.21,.012,bamboo,0,y,0,cage);for(let i=0;i<12;i++){const a=i*Math.PI/6;rod(new THREE.Vector3(Math.cos(a)*.21,-.2,Math.sin(a)*.21),new THREE.Vector3(Math.cos(a)*.15,.29,Math.sin(a)*.15),.008,bamboo,cage);}rod(new THREE.Vector3(0,.3,0),new THREE.Vector3(0,1.15,0),.01,darkwood,cage);cyl(.21,.21,.035,wood,0,-.23,0,cage);
  box(.7,.08,.75,green,-2.82,.6,-1.65); // a small side cabinet
  textPlane('饮 茶',.8,.65,'#49593f','#ded1a7',-2.85,2.4,2.2).rotation.y=Math.PI/2;
  const ground=mesh(new THREE.PlaneGeometry(200,200),mat('#e5ece8'),0,-.43,0);ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;ground.castShadow=false;
  let lightValue=state.mode==='night'?1:0,targetNight=lightValue,focus=null;
  function focusTo(kind){const destinations={cart:[new THREE.Vector3(3.7,4.1,7.5),new THREE.Vector3(-1.7,.8,1.1)],window:[new THREE.Vector3(4.7,3.6,6.9),new THREE.Vector3(.3,1.4,-1.4)],table:[new THREE.Vector3(5.2,4.4,7.5),new THREE.Vector3(.3,.7,.5)]};const pair=destinations[kind];if(pair)focus={position:pair[0],target:pair[1]};}
  controls.addEventListener('start',()=>{focus=null;});
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dayColor=new THREE.Color('#e5ece8'),nightColor=new THREE.Color('#233932'),dayFloor=new THREE.Color('#e5ece8'),nightFloor=new THREE.Color('#45564c');
  function resize(){const w=stage.clientWidth,h=stage.clientHeight;renderer.setSize(w,h,false);camera.aspect=w/h;camera.fov=Math.min(60,THREE.MathUtils.radToDeg(2*Math.atan(Math.tan(THREE.MathUtils.degToRad(35)/2)*Math.max(1,.95/camera.aspect))));camera.updateProjectionMatrix();}new ResizeObserver(resize).observe(stage);resize();
  function animate(){requestAnimationFrame(animate);lightValue=THREE.MathUtils.lerp(lightValue,targetNight,reduced?1:.06);scene.background.copy(dayColor).lerp(nightColor,lightValue);ground.material.color.copy(dayFloor).lerp(nightFloor,lightValue);hemi.intensity=2.4-lightValue*1.65;sun.intensity=3.2-lightValue*3.05;for(const l of warmLights)l.intensity=lightValue*5;glowMat.emissiveIntensity=.1+lightValue*2;for(const pane of windowGroup.children)if(pane.material.emissive)pane.material.emissiveIntensity=.06+lightValue*.14;if(focus){camera.position.lerp(focus.position,reduced?1:.07);controls.target.lerp(focus.target,reduced?1:.07);if(camera.position.distanceTo(focus.position)<.015)focus=null;}controls.update();renderer.render(scene,camera);}
  renderer.domElement.addEventListener('webglcontextlost',(e)=>{e.preventDefault();$('render-error').hidden=false;});
  const ray=new THREE.Raycaster();let pointerStart=null;renderer.domElement.addEventListener('pointerdown',e=>{pointerStart={x:e.clientX,y:e.clientY};});renderer.domElement.addEventListener('pointerup',e=>{if(!pointerStart||Math.hypot(e.clientX-pointerStart.x,e.clientY-pointerStart.y)>7)return;const rect=renderer.domElement.getBoundingClientRect();ray.setFromCamera(new THREE.Vector2((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1),camera);if(ray.intersectObjects(cart.children,true).length)cartStory();pointerStart=null;});
  animate();$('loading').hidden=true;
  sceneAPI={setMode(mode){targetNight=mode==='night'?1:0;hourPivot.rotation.z=-10*Math.PI/6;},home(){focus={position:homePos.clone(),target:homeTarget.clone()};},focus:focusTo};
  // Small observable state for meaningful smoke checks without exposing credentials.
  window.teahouse={get mode(){return state.mode;},get sceneObjects(){return scene.children.length;},get rendered(){return renderer.info.render.calls>0;},get lightMode(){return targetNight;},get camera(){return camera.position.toArray();}};
}
try{buildScene();}catch(error){$('loading').hidden=true;$('render-error').hidden=false;console.error('3D scene initialization failed',error);}
