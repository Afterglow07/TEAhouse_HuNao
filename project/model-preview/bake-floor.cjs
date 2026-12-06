const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');const fs=require('node:fs');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']});try{const p=await b.newPage({acceptDownloads:true});await p.goto('http://127.0.0.1:5181/?inspect&original',{waitUntil:'networkidle'});await p.waitForFunction(()=>window.floorInspection,null,{timeout:90000});
const report=await p.evaluate(async()=>{const {model}=floorInspection;let mesh;model.traverse(o=>{if(o.isMesh)mesh=o});const geo=mesh.geometry,pos=geo.attributes.position,uv=geo.attributes.uv,idx=geo.index,m=mesh.material;
const input=new Image();input.src='./floor-repair-stone.png';await input.decode();const patch=document.createElement('canvas');patch.width=input.width;patch.height=input.height;const pc=patch.getContext('2d');pc.drawImage(input,0,0);pc.globalCompositeOperation='multiply';pc.fillStyle='#999999';pc.fillRect(0,0,patch.width,patch.height);
const color=document.createElement('canvas'),mr=document.createElement('canvas');color.width=color.height=mr.width=mr.height=8192;const cx=color.getContext('2d'),mx=mr.getContext('2d');cx.drawImage(m.map.image,0,0);mx.drawImage(m.metalnessMap.image,0,0);
let count=0;
for(let i=0;i<idx.count;i+=3){const ids=[idx.getX(i),idx.getX(i+1),idx.getX(i+2)];const pts=ids.map(j=>[pos.getX(j),pos.getY(j),pos.getZ(j)]),x=pts.reduce((s,v)=>s+v[0],0)/3,y=pts.reduce((s,v)=>s+v[1],0)/3,z=pts.reduce((s,v)=>s+v[2],0)/3;
if(y<-.248||y>-.223||x<.17||x>.39||z<-.25||z>-.045)continue;
const a=pts[1].map((v,j)=>v-pts[0][j]),b=pts[2].map((v,j)=>v-pts[0][j]),nx=a[1]*b[2]-a[2]*b[1],ny=a[2]*b[0]-a[0]*b[2],nz=a[0]*b[1]-a[1]*b[0];
const target=ids.map(j=>[uv.getX(j)*8192,uv.getY(j)*8192]);const mid=[target.reduce((s,v)=>s+v[0],0)/3,target.reduce((s,v)=>s+v[1],0)/3];const clip=target.map(v=>{const dx=v[0]-mid[0],dy=v[1]-mid[1],len=Math.hypot(dx,dy);return[v[0]+dx/(len||1)*1.5,v[1]+dy/(len||1)*1.5]});const source=pts.map(v=>[(v[0]-.17)/.22*patch.width,(v[2]+.25)/.205*patch.height]);
const [s0,s1,s2]=source,[t0,t1,t2]=target;const dx1=s1[0]-s0[0],dy1=s1[1]-s0[1],dx2=s2[0]-s0[0],dy2=s2[1]-s0[1],det=dx1*dy2-dx2*dy1;if(Math.abs(det)<1e-8)continue;
const A=((t1[0]-t0[0])*dy2-(t2[0]-t0[0])*dy1)/det,C=(dx1*(t2[0]-t0[0])-dx2*(t1[0]-t0[0]))/det,B=((t1[1]-t0[1])*dy2-(t2[1]-t0[1])*dy1)/det,D=(dx1*(t2[1]-t0[1])-dx2*(t1[1]-t0[1]))/det;
const alpha=Math.min(1,Math.max(0,Math.min(x-.17,.39-x,z+.25,-.045-z)/.012));
for(const ctx of [cx,mx]){ctx.save();ctx.beginPath();clip.forEach((v,j)=>j?ctx.lineTo(...v):ctx.moveTo(...v));ctx.closePath();ctx.clip();ctx.globalAlpha=alpha;}
cx.setTransform(A,B,C,D,t0[0]-A*s0[0]-C*s0[1],t0[1]-B*s0[0]-D*s0[1]);cx.drawImage(patch,0,0);cx.restore();cx.save();cx.globalAlpha=alpha;cx.strokeStyle='rgb(141,129,115)';cx.lineWidth=4;cx.lineJoin='round';cx.stroke();cx.restore();mx.fillStyle='#ffff00';mx.fillRect(0,0,8192,8192);mx.restore();count++;}
window.bakedFloor={color,mr};return{triangles:count,region:{x:[.17,.39],z:[-.25,-.045],y:[-.24,-.233]}}});console.log(JSON.stringify(report));
for(const kind of ['color','mr']){const download=p.waitForEvent('download');await p.evaluate(async kind=>{const blob=await new Promise(r=>window.bakedFloor[kind].toBlob(r,'image/jpeg',.97));const a=document.createElement('a');a.download=kind+'.jpg';a.href=URL.createObjectURL(blob);a.click();},kind);await(await download).saveAs('model-preview/qa/floor-fixed-'+kind+'.jpg');}
fs.writeFileSync('model-preview/qa/floor-bake-report.json',JSON.stringify(report));}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});



