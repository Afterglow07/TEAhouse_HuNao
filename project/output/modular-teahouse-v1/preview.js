import * as T from 'three';
import {GLTFLoader} from '/vendor/GLTFLoader.js';
import {OrbitControls} from '/vendor/OrbitControls.js';
import {RoomEnvironment} from '/vendor/RoomEnvironment.js';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setSize(innerWidth,innerHeight);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;document.body.prepend(renderer.domElement);
const scene=new T.Scene();scene.background=new T.Color('#d9dfd9');
const camera=new T.PerspectiveCamera(65,innerWidth/innerHeight,.03,100);
camera.rotation.order='YXZ';
const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(),.04).texture;scene.environmentIntensity=.6;pm.dispose();
scene.add(new T.HemisphereLight('#fff5e2','#889c93',2.4));
for(const [color,intensity,pos]of [['#fff0d4',2.6,[1,5,4]],['#d9eaff',1.2,[4,2,-1]]]){const l=new T.DirectionalLight(color,intensity);l.position.set(...pos);scene.add(l)}
const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.maxDistance=15;controls.minDistance=.3;controls.maxPolarAngle=Math.PI*.49;
let ready=false,mode='walk',yaw=0,pitch=0,frames=0;const keys=new Set(),status=document.querySelector('#status'),hint=document.querySelector('#hint');
function inside(){mode='walk';keys.clear();controls.enabled=false;camera.position.set(1.4,1.65,1.55);camera.lookAt(-.5,1.15,-.45);camera.rotation.order='YXZ';yaw=camera.rotation.y;pitch=camera.rotation.x;hint.textContent='拖动环顾 · WASD / 方向键行走';}
function overview(){mode='orbit';keys.clear();controls.enabled=true;camera.position.set(4.3,3.6,5);controls.target.set(0,1.2,0);controls.update();hint.textContent='拖动旋转 · 滚轮缩放 · 右键平移';}
function table(){mode='walk';keys.clear();controls.enabled=false;camera.position.set(.98,1.23,.86);camera.lookAt(.25,.80,-.10);camera.rotation.order='YXZ';yaw=camera.rotation.y;pitch=camera.rotation.x;hint.textContent='独立桌椅与菜单 · 拖动查看细节';}
document.querySelector('#walk').onclick=()=>ready&&inside();document.querySelector('#orbit').onclick=()=>ready&&overview();document.querySelector('#table').onclick=()=>ready&&table();
new GLTFLoader().load('./茶楼-独立资产组合-v1.glb',g=>{scene.add(g.scene);g.scene.traverse(o=>{if(o.isMesh){o.material.envMapIntensity=.65}});ready=true;status.hidden=true;inside();window.teahouse.model=g.scene;},e=>{if(e.total)status.textContent=`正在载入模型 ${Math.round(e.loaded/e.total*100)}%`;},e=>{status.textContent='载入失败，请通过启动预览.cmd打开';window.teahouse.error=String(e);});
let dragging=false,lastX=0,lastY=0;
renderer.domElement.addEventListener('pointerdown',e=>{if(mode!=='walk')return;dragging=true;lastX=e.clientX;lastY=e.clientY;renderer.domElement.setPointerCapture(e.pointerId)});
renderer.domElement.addEventListener('pointermove',e=>{if(!dragging||mode!=='walk')return;yaw-=(e.clientX-lastX)*.004;pitch=T.MathUtils.clamp(pitch-(e.clientY-lastY)*.004,-1.3,1.3);lastX=e.clientX;lastY=e.clientY;camera.rotation.set(pitch,yaw,0,'YXZ')});
for(const type of ['pointerup','pointercancel'])renderer.domElement.addEventListener(type,()=>dragging=false);
const movement=['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'];
addEventListener('keydown',e=>{if(movement.includes(e.code)){e.preventDefault();keys.add(e.code)}});addEventListener('keyup',e=>keys.delete(e.code));addEventListener('blur',()=>keys.clear());
function passable(x,z){if(x< -.80||x>1.49||z< -1.63||z>1.65)return false;if(Math.hypot(x-.25,z+.1)<.69)return false;for(const [cx,cz]of [[.25,.72],[.25,-.92],[-.57,-.1],[1.07,-.1]])if(Math.hypot(x-cx,z-cz)<.38)return false;return true;}
const clock=new T.Clock();function animate(){requestAnimationFrame(animate);const dt=Math.min(clock.getDelta(),.04);if(mode==='orbit')controls.update();else if(ready){let f=Number(keys.has('KeyW')||keys.has('ArrowUp'))-Number(keys.has('KeyS')||keys.has('ArrowDown')),s=Number(keys.has('KeyD')||keys.has('ArrowRight'))-Number(keys.has('KeyA')||keys.has('ArrowLeft'));const n=Math.hypot(f,s)||1;f/=n;s/=n;const dx=(-Math.sin(yaw)*f+Math.cos(yaw)*s)*dt*1.15,dz=(-Math.cos(yaw)*f-Math.sin(yaw)*s)*dt*1.15;if(passable(camera.position.x+dx,camera.position.z))camera.position.x+=dx;if(passable(camera.position.x,camera.position.z+dz))camera.position.z+=dz;}renderer.render(scene,camera);frames++;}animate();
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)});
window.teahouse={get ready(){return ready},get mode(){return mode},get frames(){return frames},get position(){return camera.position.toArray()},get triangles(){return renderer.info.render.triangles},inside,overview,table};
