/* One cached PNG supplies both the on-screen keepsake and the download. */
(function(){
 'use strict';var W=900,M=64,INK='#254a38',MUTED='#58654b',PAPER='#f5eddc',LINE='#bdbea6',ACCENT='#93613d',images=new Map();
 function loadPhoto(id){var key='assets/food-'+id+'.png',url=(window.TEA_ASSET_URLS||{})[key];if(!url)return Promise.resolve(null);if(images.has(url))return images.get(url);var p=new Promise(function(resolve){var im=new Image();im.onload=function(){resolve(im);};im.onerror=function(){resolve(null);};im.src=url;});images.set(url,p);return p;}
 async function create(card,stamp){
  await document.fonts.ready;
  var m=document.createElement('canvas').getContext('2d'),ops=[],y=64,maxY=0,photos=await Promise.all(card.orders.map(function(o){return loadPhoto(o.id);}));
  function font(size,serif){return size+'px '+(serif?'KaiTi,STKaiti,SimSun,serif':'"Microsoft YaHei",sans-serif');}
  function lines(text,size,width,serif){m.font=font(size,serif);var rows=[],line='';Array.from(String(text||'')).forEach(function(ch){if(ch==='\n'){rows.push(line);line='';return;}if(line&&m.measureText(line+ch).width>width){rows.push(line);line=ch;}else line+=ch;});if(line)rows.push(line);return rows;}
  function text(t,size,color,x,width,leading,serif){var rows=lines(t,size,width||W-M*2,serif);rows.forEach(function(row,i){ops.push({type:'text',text:row,x:x===undefined?M:x,y:y+i*leading,size:size,color:color||INK,serif:serif});});y+=rows.length*leading;return rows;}
  function rule(gap){y+=gap||0;ops.push({type:'line',y:y});y+=28;}
  function label(t){text(t,30,MUTED,M,W-2*M,44,false);y+=8;}
  ops.push({type:'text',text:'胡闹茶楼',x:M,y:y,size:42,color:INK,serif:true});ops.push({type:'text',text:stamp,x:W-M-210,y:y+8,size:26,color:MUTED});y+=78;rule();
  text('今日饮茶',88,INK,M,600,104,true);text('风味与知识冒险卡',34,ACCENT,M,650,54,true);y+=24;
  text(card.title,39,INK,M,W-M*2,58,true);y+=14;rule();
  label('这一桌，点了什么');
  if(!card.orders.length){text('还没有点心送到桌上',40,INK,M,W-M*2,58);y+=18;}
  else{
   var col=(W-2*M-28)/2;
   for(var i=0;i<card.orders.length;i+=2){var rowHeight=136;
    for(var j=i;j<Math.min(i+2,card.orders.length);j++){
     var x=M+(j%2)*(col+28),o=card.orders[j],rows=lines(o.name,31,col-120,true);rowHeight=Math.max(rowHeight,rows.length*44+50);
     if(photos[j])ops.push({type:'photo',image:photos[j],x:x,y:y+6,size:96});
     rows.forEach(function(t,k){ops.push({type:'text',text:t,x:x+116,y:y+k*44,size:31,color:INK,serif:true});});ops.push({type:'text',text:o.count+' 份',x:x+116,y:y+rows.length*44+4,size:27,color:MUTED});
    }y+=rowHeight;
   }
  }
  label('怎样点单');text(card.methods.join(' · ')||'这一轮尚未完成点单',38,INK,M,W-M*2,57);y+=18;
  if(Object.keys(card.cooking||{}).length){text(Object.keys(card.cooking).map(function(k){return k+' '+card.cooking[k]+'份';}).join('  /  '),29,MUTED,M,W-M*2,46);y+=16;}
  label('这一轮，展开过的知识');text(card.read.map(function(r){return r.name;}).join('、')||'还没有展开物件知识',36,INK,M,W-M*2,54);rule(18);
  label('留一段茶楼小记');text(card.reflection,39,INK,M,W-M*2,62);rule(20);
  if(card.recommendations.length){label('带着这两问，再逛一会儿');card.recommendations.forEach(function(r,i){
   y+=14;text(r.question,38,INK,M,W-M*2,58,true);y+=10;text(r.reason,29,MUTED,M,W-M*2,46);y+=10;
   var source=r.sources[0];if(source){text('知乎来源'+(source.author?' · '+source.author:''),26,ACCENT,M,W-M*2,40);text(source.title,26,MUTED,M,W-M*2,40);text(source.url,24,MUTED,M,W-M*2,36);}
   if(i<card.recommendations.length-1)rule(20);else y+=22;
  });}
  rule(8);text('一盅两件，慢慢发现。',36,INK,M,W-M*2,54,true);y+=12;text(card.generated?'回顾由知乎直答依据本轮记录生成。推荐线索来自茶楼资料库。':'按本轮真实记录整理。推荐线索来自茶楼资料库。',24,MUTED,M,W-M*2,37);y+=58;
  var H=Math.ceil(y),scale=Math.min(2,Math.sqrt(12000000/(W*H))),canvas=document.createElement('canvas');canvas.width=Math.ceil(W*scale);canvas.height=Math.ceil(H*scale);var c=canvas.getContext('2d');c.scale(scale,scale);c.fillStyle=PAPER;c.fillRect(0,0,W,H);c.strokeStyle=LINE;c.lineWidth=1;c.strokeRect(26,26,W-52,H-52);c.strokeRect(34,34,W-68,H-68);c.textBaseline='top';
  ops.forEach(function(o){if(o.type==='text'){c.font=font(o.size,o.serif);c.fillStyle=o.color;c.fillText(o.text,o.x,o.y);maxY=Math.max(maxY,o.y+o.size);}else if(o.type==='line'){c.strokeStyle=LINE;c.lineWidth=1;c.beginPath();c.moveTo(M,o.y);c.lineTo(W-M,o.y);c.stroke();}else{var im=o.image,ratio=Math.min(o.size/im.width,o.size/im.height),w=im.width*ratio,h=im.height*ratio;c.drawImage(im,o.x+(o.size-w)/2,o.y+(o.size-h)/2,w,h);}});
  if(maxY>H-30)throw new Error('Card content exceeds export bounds');
  var blob=await new Promise(function(resolve,reject){canvas.toBlob(function(b){if(b)resolve(b);else reject(new Error('Could not encode PNG'));},'image/png');});
  return {blob:blob,width:canvas.width,height:canvas.height,logicalHeight:H,maxContentY:maxY};
 }
 window.TeaCardPoster={create:create};
})();
