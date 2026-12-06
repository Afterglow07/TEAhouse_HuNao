/* Approved watercolor keepsake; current-round text is always drawn live. */
(function(){
 'use strict';var W=900,M=54,INK='#173e28',MUTED='#58624b',PAPER='#fff0d6',art;
 function illustration(){if(!art)art=new Promise(function(resolve,reject){var im=new Image(),paths=location.pathname.includes('/playcanvas-static/')?['tea-card-watercolor.png','assets/tea-card-watercolor.png']:['assets/tea-card-watercolor.png','tea-card-watercolor.png'],i=0;im.onload=function(){resolve(im);};im.onerror=function(){if(++i<paths.length){im.src=paths[i];return;}art=null;reject(new Error('Card illustration unavailable'));};im.src=paths[0];});return art;}
 async function create(card,stamp){
  await document.fonts.ready;var im=await illustration(),m=document.createElement('canvas').getContext('2d'),ops=[],y=48,maxY=0;
  function font(size,serif){return (serif?'bold ':'')+size+'px '+(serif?'KaiTi,STKaiti,SimSun,serif':'SimSun,"Microsoft YaHei",serif');}
  function lines(value,size,width,serif){m.font=font(size,serif);var out=[],s='';Array.from(String(value||'')).forEach(function(ch){if(ch==='\n'){out.push(s);s='';}else if(s&&m.measureText(s+ch).width>width){out.push(s);s=ch;}else s+=ch;});if(s)out.push(s);return out;}
  function text(value,size,x,width,leading,serif,color){var rows=lines(value,size,width,serif);rows.forEach(function(t,i){ops.push({type:'text',t:t,x:x,y:y+i*leading,size:size,serif:serif,color:color||INK});});y+=rows.length*leading;}
  function at(t,x,yy,size,serif,color){ops.push({type:'text',t:t,x:x,y:yy,size:size,serif:serif,color:color||INK});}
  function rule(yy){ops.push({type:'line',x:M,y:yy,x2:W-M,y2:yy});}
  function section(n,title,content){rule(y);y+=25;var start=y;at(n,M+3,start+1,29,true);at(title,M+47,start,32,true);var left=M+235;content(left,W-M-left);y=Math.max(y,start+48);ops.push({type:'line',x:left-20,y:start-3,x2:left-20,y2:y-3});y+=23;}
  at('胡闹茶楼',M,y,39,true);at(stamp.replaceAll('/','.'),W-M-200,y+5,27,false);y+=72;
  text('今日饮茶卡',94,M+26,W-M*2-112,114,true);ops.push({type:'seal',x:W-M-70,y:136});
  text('— 一盅两件，慢慢发现。',31,M+100,W-M*2-100,48,false);y+=6;
  ops.push({type:'art',x:32,y:y,w:W-64,h:490});y+=490;
  text(card.title,39,M+20,W-M*2-40,57,true);y+=22;
  section('一','今日点单',function(x,width){if(card.orders.length){card.orders.forEach(function(o){text(o.name+' × '+o.count,32,x,width,49,true);});}else{text('还没有点心送到桌上',28,x,width,44,false,MUTED);}y+=8;text('点单方式：'+(card.methods.join('、')||'尚未完成点单'),25,x,width,39,false,MUTED);});
  section('二','茶席回味',function(x,width){text(card.reflection,29,x,width,47,false);});
  section('三','今日发现',function(x,width){if(card.read.length)card.read.forEach(function(r){text(r.name,29,x,width,45,false);});else text('还没有展开物件知识，下次慢慢逛。',28,x,width,44,false,MUTED);});
  if(card.recommendations.length)section('四','下回再探',function(x,width){card.recommendations.forEach(function(r,i){text(r.question,30,x,width,46,true);y+=6;text(r.reason,24,x,width,38,false,MUTED);if(i<card.recommendations.length-1)y+=19;});});
  rule(y);y+=30;
  text('— 知乎寻源 · 茶楼有回响 —',30,M+135,W-M*2-135,46,true);y+=12;
  text(card.generated?'回顾由知乎直答依据本轮记录生成':'按本轮真实记录整理',22,M,W-M*2,34,false,MUTED);
  text('上方茶点为主题插画，实际点单以本卡记录为准。',20,M,W-M*2,32,false,MUTED);
  if(card.recommendations.some(function(r){return r.sources&&r.sources.length;})){
   y+=20;text('寻源索引',25,M,W-M*2,40,true);
   card.recommendations.forEach(function(r){(r.sources||[]).forEach(function(s){text(s.title+(s.author?' · '+s.author:''),22,M,W-M*2,34,false,MUTED);text(s.url,19,M,W-M*2,29,false,MUTED);y+=10;});});
  }y+=55;
  var H=Math.ceil(y),scale=Math.min(2,Math.sqrt(12000000/(W*H))),canvas=document.createElement('canvas');canvas.width=Math.floor(W*scale);canvas.height=Math.floor(H*scale);var c=canvas.getContext('2d');c.scale(scale,scale);c.fillStyle=PAPER;c.fillRect(0,0,W,H);
  /* Use the illustration's own blank paper for a quiet continuous texture. */
  var texture=document.createElement('canvas');texture.width=160;texture.height=72;texture.getContext('2d').drawImage(im,450,0,160,72,0,0,160,72);c.fillStyle=c.createPattern(texture,'repeat');c.fillRect(0,0,W,H);
  c.textBaseline='top';ops.forEach(function(o){if(o.type==='text'){c.font=font(o.size,o.serif);c.fillStyle=o.color;c.fillText(o.t,o.x,o.y);maxY=Math.max(maxY,o.y+o.size);}else if(o.type==='line'){c.strokeStyle=INK;c.lineWidth=.8;c.beginPath();c.moveTo(o.x,o.y);c.lineTo(o.x2,o.y2);c.stroke();}else if(o.type==='art'){c.drawImage(im,o.x,o.y,o.w,o.h);}else if(o.type==='seal'){c.save();c.translate(o.x+34,o.y+34);c.rotate(-.035);c.strokeStyle='#a23d25';c.fillStyle='#a23d25';c.lineWidth=3;c.strokeRect(-34,-34,68,77);c.lineWidth=1;c.strokeRect(-29,-29,58,67);c.font='bold 25px KaiTi,serif';c.fillText('饮咗',-25,-23);c.fillText('茶未',-25,8);c.restore();}});
  c.strokeStyle=INK;c.lineWidth=1.3;c.strokeRect(15,15,W-30,H-30);c.lineWidth=.8;c.strokeRect(23,23,W-46,H-46);
  [[23,23],[W-23,23],[23,H-23],[W-23,H-23]].forEach(function(p){c.strokeRect(p[0]-7,p[1]-7,14,14);});
  if(maxY>H-30)throw new Error('Card content exceeds export bounds');
  var blob=await new Promise(function(resolve,reject){canvas.toBlob(function(b){if(b)resolve(b);else reject(new Error('PNG encoding failed'));},'image/png');});
  return{blob:blob,width:canvas.width,height:canvas.height,logicalHeight:H,maxContentY:maxY};
 }
 window.TeaCardPoster={create:create};
})();
