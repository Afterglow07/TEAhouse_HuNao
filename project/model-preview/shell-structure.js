import * as T from './vendor/three.module.js';
// A single geometric source for all five views. This is a structural draft,
// not a recreation of the approved ImageGen material finish.
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(1800,1400);renderer.setPixelRatio(1);renderer.setClearColor('#ffffff');
renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;
document.body.append(renderer.domElement);
const scene=new T.Scene(),camera=new T.OrthographicCamera(-4.5,4.5,3.5,-3.5,.01,100);
scene.add(new T.HemisphereLight('#ffffff','#b7ac94',2.5));
const sun=new T.DirectionalLight('#fff6e5',3);sun.position.set(4,8,6);scene.add(sun);
const fill=new T.DirectionalLight('#e8f1ff',1.3);fill.position.set(-5,3,-4);scene.add(fill);
const mat=color=>new T.MeshStandardMaterial({color,roughness:.78});
const stone=mat('#d8cbb3'),cream=mat('#eee2c9'),wood=mat('#56321f'),green=mat('#294c34'),brass=mat('#ad823c');
const root=new T.Group();scene.add(root);
function box(w,h,d,x,y,z,m){const mesh=new T.Mesh(new T.BoxGeometry(w,h,d),m);mesh.position.set(x,y,z);root.add(mesh);return mesh;}
function texture(draw,w=512,h=512){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t;}
const floorTex=texture((c,w,h)=>{c.fillStyle='#d6cebc';c.fillRect(0,0,w,h);let seed=182;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};for(let i=0;i<8000;i++){c.fillStyle=['#a59c88','#e7e0cb','#b9b39f','#737965'][i%4];c.fillRect(rnd()*w,rnd()*h,1+rnd()*2,1+rnd()*2);}});floorTex.wrapS=floorTex.wrapT=T.RepeatWrapping;floorTex.repeat.set(3,2);
const floorMat=new T.MeshStandardMaterial({map:floorTex,roughness:.9});
const tileTex=texture((c,w,h)=>{c.fillStyle='#31583b';c.fillRect(0,0,w,h);c.strokeStyle='#c2b080';c.lineWidth=3;for(let i=0;i<=8;i++){c.beginPath();c.moveTo(i*w/8,0);c.lineTo(i*w/8,h);c.stroke();c.beginPath();c.moveTo(0,i*h/8);c.lineTo(w,i*h/8);c.stroke();}});tileTex.wrapS=tileTex.wrapT=T.RepeatWrapping;tileTex.repeat.set(4,1);
const tileMat=new T.MeshStandardMaterial({map:tileTex,roughness:.65});
box(6.3,.16,4.3,0,-.08,0,stone);box(6.08,.035,4.08,0,.018,0,floorMat);
// Rear wall and its wall skirt.
box(6,.0+3,.16,0,1.5,-2,cream);box(5.96,.82,.19,0,.41,-2,tileMat);
// Left wall: exactly three bays and two identical leaves per bay = six leaves.
box(.16,.85,4,-3,.425,0,green);
const glassTexture=texture((c,w,h)=>{
 c.fillStyle='#f0e6bc';c.fillRect(0,0,w,h);c.fillStyle='#87a65b';c.fillRect(0,0,28,h);c.fillRect(w-28,0,28,h);c.fillRect(0,0,w,20);c.fillRect(0,h-20,w,20);
 c.strokeStyle='#294c34';c.lineWidth=12;c.strokeRect(6,6,w-12,h-12);
 const diamond=(y,r,color)=>{c.beginPath();c.moveTo(w/2,y-r);c.lineTo(w/2+r,y);c.lineTo(w/2,y+r);c.lineTo(w/2-r,y);c.closePath();c.fillStyle=color;c.fill();c.stroke();};
 c.beginPath();c.moveTo(w/2,20);c.lineTo(w/2,h-20);c.stroke();diamond(h*.22,54,'#e4ae35');diamond(h*.5,64,'#aa4338');diamond(h*.78,54,'#e4ae35');
},256,768);
const glassMat=new T.MeshStandardMaterial({map:glassTexture,side:T.DoubleSide,roughness:.4});
for(let bay=0;bay<3;bay++){
 const z=-1.32+bay*1.32;
 box(.2,3,.09,-3,1.5,z-.66,stone);
 for(let leaf=0;leaf<2;leaf++){
  const p=new T.Mesh(new T.PlaneGeometry(.56,1.8),glassMat);p.rotation.y=Math.PI/2;p.position.set(-3,1.81,z+(leaf===0?-.31:.31));root.add(p);
  box(.16,.09,.6,-3,.88,z+(leaf===0?-.31:.31),wood);box(.16,.09,.6,-3,2.75,z+(leaf===0?-.31:.31),wood);
 }
}
box(.2,3,.1,-3,1.5,2,stone);box(.2,3,.1,-3,1.5,-2,stone);
// Roof is open. Beams have fixed world positions and never face the camera.
for(const z of [-2,2])box(6.2,.18,.18,0,3.02,z,wood);
for(const x of [-3,3])box(.18,.18,4.2,x,3.02,0,wood);
for(const x of [-1.5,0,1.5])box(.12,.11,4,x,3.08,0,wood);
for(const [x,z] of [[3,2],[3,-2]]){box(.2,3,.2,x,1.5,z,stone);box(.24,.14,.24,x,.13,z,stone);box(.28,.13,.28,x,2.91,z,stone);}
// Rear narrow lattice, physically the same on both sides.
box(.6,1.55,.05,.4,1.98,-1.9,wood);
box(.5,1.45,.065,.4,1.98,-1.86,cream);
for(let i=0;i<7;i++)box(.52,.035,.09,.4,1.31+i*.22,-1.83,wood);
for(const x of [.24,.56])box(.035,1.45,.09,x,1.98,-1.83,wood);
// Front portal is in XY, z=+2: strictly perpendicular to the YZ window wall.
const cx=-2.12,z=2.02,outerR=.89,innerR=.66,spring=1.67;
const arch=new T.Shape();arch.moveTo(cx-outerR,0);arch.lineTo(cx-outerR,spring);arch.absarc(cx,spring,outerR,Math.PI,0,true);arch.lineTo(cx+outerR,0);arch.lineTo(cx+innerR,0);arch.lineTo(cx+innerR,spring);arch.absarc(cx,spring,innerR,0,Math.PI,false);arch.lineTo(cx-innerR,0);arch.closePath();
const portal=new T.Mesh(new T.ExtrudeGeometry(arch,{depth:.19,bevelEnabled:false,curveSegments:32}),stone);portal.position.z=z-.095;root.add(portal);
for(const x of [cx-outerR+.1,cx+outerR-.1]){box(.26,.17,.31,x,.13,z,stone);box(.29,.12,.3,x,1.61,z,stone);}
box(1.92,.45,.2,cx,2.55,z,stone);
const signTex=texture((c,w,h)=>{c.fillStyle='#613b23';c.fillRect(0,0,w,h);c.strokeStyle='#b88b42';c.lineWidth=8;c.strokeRect(5,5,w-10,h-10);c.fillStyle='#e3b85e';c.textAlign='center';c.textBaseline='middle';c.font='bold 100px SimSun';c.fillText('胡闹茶楼',w/2,h/2);},768,192);
box(1.65,.33,.07,cx,2.55,z+.13,wood);
const sign=new T.Mesh(new T.PlaneGeometry(1.62,.31),new T.MeshStandardMaterial({map:signTex,roughness:.7}));sign.position.set(cx,2.55,z+.171);root.add(sign);
// Simple built-in flower relief on the portal crown.
for(let i=0;i<5;i++){const mesh=new T.Mesh(new T.SphereGeometry(.065,16,12),mat('#aa6655'));const a=i/5*Math.PI*2;mesh.scale.z=.35;mesh.position.set(cx+Math.sin(a)*.095,2.89+Math.cos(a)*.095,z+.14);root.add(mesh);}
const center=new T.Vector3(0,1.48,0);
const poses={full:[8,6.2,9],front:[0,1.48,12],back:[0,1.48,-12],left:[-12,1.48,0],right:[12,1.48,0]};
function setView(name){camera.position.set(...poses[name]);camera.lookAt(center);camera.updateProjectionMatrix();renderer.render(scene,camera);window.structureReady=true;return {view:name,windowLeaves:6,windowBays:3,signFace:'+Z',camera:camera.position.toArray()};}
window.shellStructure={setView,getPNG:()=>renderer.domElement.toDataURL('image/png'),design:{windowBays:3,windowLeaves:6,width:6,depth:4,signFace:'+Z',status:'结构校准稿'}};
setView('full');
