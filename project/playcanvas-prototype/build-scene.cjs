// Creates native editable PlayCanvas entities. Asset IDs supplied by the MCP build.
const fs = require('node:fs');
function buildScene(M) {
  const rgb=s=>s.match(/../g).map(v=>parseInt(v,16)/255);
  const group=(name,position=[0,0,0],children=[],rotation=[0,0,0])=>({name,position,rotation,children});
  const part=(name,type,position,scale,mat,rotation=[0,0,0])=>({name,position,scale,rotation,components:{render:{type,materialAssets:[M[mat]],castShadows:true,receiveShadows:true}}});
  const box=(n,p,s,m,r)=>part(n,'box',p,s,m,r);
  const cyl=(n,p,s,m,r)=>part(n,'cylinder',p,s,m,r);
  const sphere=(n,p,s,m)=>part(n,'sphere',p,s,m);
  const beam=(name,a,b,r,mat)=>{const dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],len=Math.hypot(dx,dy,dz);const pitch=Math.acos(dy/len)*180/Math.PI,yaw=Math.atan2(dx,dz)*180/Math.PI;return cyl(name,a.map((v,i)=>(v+b[i])/2),[r*2,len,r*2],mat,[pitch,yaw,0]);};
  const shell=[];
  shell.push(box('地基',[0,-.15,0],[8.8,.3,9],'stone'));
  for(let i=0;i<12;i++)for(let j=0;j<13;j++)shell.push(box('水磨石地砖_'+i+'_'+j,[-3.85+i*.7,.006,-4.2+j*.7],[.692,.022,.692],(i+j)%5===0?'stone2':'floor'));
  shell.push(box('门廊地面',[0,-.04,5.25],[8.8,.14,2.1],'stone'));
  // Left and right walls have matching three window bays, actual openings above dado.
  function windowBay(name,x,z,rot=0,width=1.9){
    const c=[],h=1.6,y=1.85;
    c.push(box('窗下石台',[0,1.02,0],[width+.16,.1,.27],'stone'));
    for(const sx of [-1,1])c.push(box('木窗竖边',[sx*width/2,y,0],[.085,h+.12,.12],'green'));
    for(const yy of [y-h/2,y+h/2])c.push(box('木窗横边',[0,yy,0],[width,.085,.12],'green'));
    const paneW=width/4;
    for(let i=0;i<4;i++){
      let cx=-width/2+paneW*(i+.5);
      c.push(box('透光玻璃_'+i,[cx,y,0],[paneW-.055,h-.08,.028],i%3===1?'amberglass':'glass'));
      c.push(box('竖梃_'+i,[cx-paneW/2,y,.02],[.035,h,.1],'green'));
      c.push(box('中横梃_'+i,[cx,y-.3,.025],[paneW,.036,.1],'green'));
      c.push(box('中横梃_'+i,[cx,y+.3,.025],[paneW,.036,.1],'green'));
      c.push(box('菱格_'+i,[cx,y+.6,.055],[paneW*.6,.026,.045],'green',[0,0,40]));
      c.push(box('菱格_'+i,[cx,y+.6,.055],[paneW*.6,.026,.045],'green',[0,0,-40]));
    }
    return group(name,[x,0,z],c,[0,rot,0]);
  }
  for(const side of [-1,1]){
    const x=side*4.22;
    shell.push(box('侧墙裙',[x,.5,0],[.2,1,8.6],'tile'));
    shell.push(box('侧墙顶',[x,3.16,0],[.22,.9,8.6],'plaster'));
    for(const z of [-4.2,-2.8,0,2.8,4.2])shell.push(box('侧墙柱',[x,1.85,z],[.24,1.75,.32],'plaster'));
    for(const z of [-2.1,0,2.1])shell.push(windowBay((side<0?'左':'右')+'侧满洲窗_'+z,x,z,90,1.92));
    // Fill the short portions between bays. Window dimensions agree on both sides.
    for(const z of [-3.68,-1.05,1.05,3.68])shell.push(box('窗间墙',[x,1.85,z],[.21,1.72,z===-3.68||z===3.68?1.1:.18],'plaster'));
    shell.push(box('墙裙压边',[x,1.04,0],[.25,.065,8.6],'green'));
    for(let z=-4.1;z<4.2;z+=.35)shell.push(box('墙裙砖缝',[x-side*.108,.52,z],[.009,.96,.009],'grout'));
    for(const y of [.24,.49,.74])shell.push(box('墙裙水平缝',[x-side*.109,y,0],[.008,.009,8.5],'grout'));
  }
  shell.push(box('后墙',[0,1.8,-4.3],[8.6,3.6,.22],'plaster'));
  shell.push(box('后墙青釉砖',[0,.5,-4.17],[8.4,1,.055],'tile'));
  shell.push(box('后墙腰线',[0,1.04,-4.1],[8.4,.065,.08],'green'));
  shell.push(box('天花板',[0,3.65,0],[8.7,.14,8.8],'plaster'));
  for(const x of [-3.8,0,3.8])shell.push(box('木顶纵梁',[x,3.48,0],[.22,.25,8.6],'wood'));
  for(const z of [-4.1,-2.1,0,2.1,4.1])shell.push(box('木顶横梁',[0,3.42,z],[8.5,.25,.18],'wood'));
  // Front has a real central opening; blank upper mounting zone is reserved for plaque.
  for(const x of [-2.65,2.65]){
    shell.push(box('前立面墙裙',[x,.48,4.3],[3.1,.96,.24],'tile'));
    shell.push(windowBay('正面满洲窗_'+x,x,4.3,0,2.65));
  }
  for(const x of [-4.2,-1.08,1.08,4.2])shell.push(box('门面石柱',[x,1.55,4.3],[.24,3.1,.34],'stone'));
  shell.push(box('门上石梁',[0,2.9,4.3],[2.4,.24,.42],'stone'));
  shell.push(box('牌匾安装预留墙面',[0,3.27,4.32],[3.6,.44,.28],'plaster'));
  for(const x of [-.85,.85])shell.push(box('牌匾安装小铜销',[x,3.3,4.48],[.045,.045,.055],'brass'));
  shell.push(box('门面顶梁',[0,3.54,4.3],[8.6,.24,.38],'wood'));
  shell.push(box('门槛',[0,.025,4.3],[2,.05,.34],'stone'));
  // Independent hinged door roots. Open by default to establish an inviting entry.
  function door(name,x,sign){const c=[box('门框中板',[sign*.48,1.3,0],[.92,2.55,.075],'wood'),box('绿色门芯',[sign*.48,1.78,.046],[.72,1.23,.025],'green')];
    for(let i=0;i<4;i++)c.push(box('门芯木格',[sign*.48,1.32+i*.3,.075],[.76,.025,.025],'brass'));
    for(let i=0;i<3;i++)c.push(box('门芯竖格',[sign*(.2+i*.28),1.78,.075],[.025,1.23,.025],'wood'));
    c.push(cyl('铜门把',[sign*.79,1.18,.095],[.045,.2,.045],'brass'));
    c.push(box('门下装饰板',[sign*.48,.48,.049],[.72,.68,.022],'woodLight'));
    return group(name,[x,0,4.28],c,[0,sign*78,0]);}
  // Tables/chairs are unit-scale roots so replacements inherit a useful transform.
  function chair(name,x,z,angle){const c=[];
    c.push(cyl('圆藤座',[0,.46,0],[.47,.055,.47],'rattan'));
    for(const xx of [-.15,.15])for(const zz of [-.15,.15])c.push(beam('椅脚',[xx,.04,zz],[xx*.9,.45,zz*.9],.026,'wood'));
    for(const zz of [-.15,.15])c.push(beam('椅脚横撑',[-.16,.18,zz],[.16,.18,zz],.016,'wood'));
    for(const xx of [-.18,.18])c.push(beam('靠背柱',[xx,.42,.15],[xx,.92,.2],.025,'wood'));
    c.push(box('藤靠背',[0,.75,.19],[.32,.28,.035],'rattan'));
    c.push(box('靠背顶',[0,.94,.2],[.42,.045,.05],'wood'));
    return group(name,[x,0,z],c,[0,angle,0]);}
  function table(name,x,z){const c=[cyl('圆桌木边',[0,.765,0],[1.28,.09,1.28],'wood'),cyl('浅石桌面',[0,.816,0],[1.18,.018,1.18],'tabletop'),cyl('中央桌柱',[0,.4,0],[.13,.68,.13],'wood')];
    for(let i=0;i<4;i++){let a=i*Math.PI/2;c.push(beam('桌脚',[0,.13,0],[Math.sin(a)*.46,.06,Math.cos(a)*.46],.04,'wood'));}
    return group(name,[x,0,z],c);}
  const furniture=[];
  const tablePos=[[-1.85,1.35],[1.95,.2],[-1.85,-1.85]];
  for(let i=0;i<tablePos.length;i++){
    const [x,z]=tablePos[i];furniture.push(table('圆桌_'+(i+1),x,z));
    for(const a of [0,Math.PI/2,Math.PI,Math.PI*1.5]){
      // Main aisle is free: no chair is placed on the east side of first table.
      if(i===0&&a===Math.PI/2)continue;
      let px=x+Math.sin(a)*.95,pz=z+Math.cos(a)*.95;
      furniture.push(chair('木藤椅_'+(i+1)+'_'+a.toFixed(1),px,pz,a*180/Math.PI));
    }
  }
  function teaSet(name,x,z){const c=[cyl('茶盘',[0,.835,0],[.46,.025,.37],'woodLight'),sphere('白瓷茶壶',[0,.92,0],[.18,.14,.16],'porcelain'),cyl('壶盖',[0,1.002,0],[.12,.024,.12],'porcelain'),sphere('壶钮',[0,1.025,0],[.035,.033,.035],'brass'),beam('壶嘴',[.07,.94,0],[.145,.98,0],.022,'porcelain')];
    // Handle uses segments around an actual hole; no solid dark disk.
    for(let i=0;i<12;i++){const a=i*Math.PI*2/12,b=(i+1)*Math.PI*2/12;c.push(beam('壶把',[-.095-Math.cos(a)*.047,.94+Math.sin(a)*.045,0],[-.095-Math.cos(b)*.047,.94+Math.sin(b)*.045,0],.009,'porcelain'));}
    for(const [cx,cz] of [[.13,.12],[-.13,.12]]){c.push(cyl('茶碟',[cx,.858,cz],[.1,.014,.1],'porcelain'));c.push(cyl('小茶杯',[cx,.888,cz],[.065,.045,.065],'porcelain'));c.push(cyl('杯中茶',[cx,.912,cz],[.052,.003,.052],'tea'));}
    return group(name,[x,0,z],c);}
  for(let i=0;i<tablePos.length;i++){let [x,z]=tablePos[i];furniture.push(teaSet('茶具_'+(i+1),x-.12,z-.18));}
  // Menu is its own root on the first table.
  const menu=group('纸菜单_可替换',[-1.55,.845,1.59],[box('菜单纸',[0,0,0],[.27,.008,.37],'paper')],[0,-18,0]);
  furniture.push(menu);
  // Rear tea counter, independent unit.
  const counter=[box('柜体',[0,.52,0],[3.4,1.04,.7],'wood'),box('石柜面',[0,1.07,0],[3.5,.09,.78],'tabletop')];
  for(const xx of [-1.12,0,1.12])counter.push(box('柜门',[xx,.53,.36],[1.02,.85,.035],'green'));
  for(const xx of [-.8,.4,1.45])counter.push(sphere('柜门铜钮',[xx,.7,.4],[.04,.04,.03],'brass'));
  furniture.push(group('茶水柜',[0,0,-3.65],counter));
  // A small display shelf adds depth without inventing signage.
  const shelf=[];for(const y of [1.5,2.2,2.9])shelf.push(box('木搁板',[0,y,0],[2.8,.065,.28],'wood'));
  for(const x of [-1.3,1.3])shelf.push(box('架边',[x,2.2,0],[.065,1.5,.26],'wood'));
  for(let i=0;i<8;i++)shelf.push(cyl('茶罐_'+i,[-1.03+(i%4)*.67,i<4?1.7:2.4,0],[.23,.32,.23],i%2?'porcelain':'tin'));
  furniture.push(group('茶叶架',[0,0,-4.04],shelf));
  const lights=[];
  lights.push({name:'日光',position:[-3,5,4],rotation:[-52,-35,0],components:{light:{type:'directional',color:[1,.91,.73],intensity:1.5,castShadows:true,shadowResolution:2048,shadowDistance:20,normalOffsetBias:.06,shadowBias:.2,numCascades:2}}});
  for(const [x,z] of [[-1.85,1.35],[1.95,.2],[-1.85,-1.85]]){
    const lamp=[cyl('吊杆',[0,3.13,0],[.018,.55,.018],'brass'),cyl('灯罩外沿',[0,2.86,0],[.57,.08,.57],'green'),part('搪瓷灯罩','cone',[0,2.96,0],[.54,.22,.54],'green'),cyl('灯罩亮面',[0,2.811,0],[.45,.015,.45],'lamp')];
    lights.push(group('独立吊灯',[x,0,z],lamp));
    lights.push({name:'暖灯_'+x+'_'+z,position:[x,2.67,z],rotation:[-90,0,0],components:{light:{type:'omni',color:[1,.8,.51],intensity:.8,range:5,castShadows:false}}});
  }
  // Soft window fill lets the real wall openings read without HDR dependencies.
  for(const side of [-1,1])lights.push({name:'窗边柔光_'+side,position:[side*3.7,2,0],components:{light:{type:'omni',color:side<0?[.72,.88,1]:[1,.9,.69],intensity:.65,range:8,castShadows:false}}});
  const outside=[];
  outside.push(box('外侧地面',[0,-.2,0],[50,.2,50],'outside'));
  for(const side of [-1,1]){outside.push(box('远处院墙',[side*10,1.1,-1],[.3,2.4,20],'outsideWall'));for(const z of [-4,2,8]){outside.push(cyl('院外树干',[side*7,1.2,z],[.13,2.4,.13],'wood'));outside.push(sphere('院外树冠',[side*7,3,z],[2.8,3,2.6],'leaf'));}}
  return [group('店铺壳_独立模块',[0,0,0],shell),door('左门_旋转轴',-1,1),door('右门_旋转轴',1,-1),group('家具_各件可移动',[0,0,0],furniture),group('照明',[0,0,0],lights),group('窗外环境',[0,0,0],outside),{name:'茶客视角',position:[0,1.65,5.8],rotation:[-6,0,0],components:{camera:{fov:65,nearClip:.045,farClip:80,clearColor:[.65,.73,.72,1],toneMapping:3,gammaCorrection:1},audiolistener:{enabled:true}}}];
}
module.exports={buildScene};
