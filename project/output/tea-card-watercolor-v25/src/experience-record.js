/* Compare only the methods that actually delivered in this round. */
(function(){
 'use strict';
 var session={id:Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,7),orders:[],carts:[]};
 var labels={menu:'翻页菜单',trolley:'推车取餐',paper:'点心纸'};
 function names(orders){var counts={};orders.forEach(function(o){counts[o.index]=(counts[o.index]||0)+1;});return Object.keys(counts).map(function(i){return TEA_FOODS[i].name+(counts[i]>1?'×'+counts[i]:'');}).join('、');}
 function get(){
  var by={menu:[],trolley:[],paper:[]};session.orders.forEach(function(o){by[o.mode].push(o);});
  var methods=Object.keys(by).filter(function(m){return by[m].length>0;}),both=methods.length>=2,shared=[];
  session.orders.forEach(function(o){var modes=methods.filter(function(m){return by[m].some(function(x){return x.index===o.index;});});if(modes.length>=2&&!shared.some(function(x){return x.index===o.index;}))shared.push(Object.assign({},o,{methods:modes}));});
  var repeated=methods.some(function(m){return new Set(by[m].map(function(o){return o.orderId;})).size>=2;}),available=['overview'];
  if(both)available.push('choice','arrival');if(shared.length)available.push('same');if(session.carts.length===2)available.push('carts');if(repeated)available.push('repeat');available.push('coexist');
  var version=shared.length?'same':repeated?'repeat':both?'multi':methods[0]||'start';
  var title=methods.length===3?'这一轮，你试了三种点法':both?'这一轮，你试了两种点法':methods.length?'这次，你先试了'+labels[methods[0]]:'先让一份点心来到桌上';
  var lines=methods.map(function(m){return labels[m]+' '+by[m].length+' 份：'+names(by[m])+'。';});if(!lines.length)lines.push('本轮还没有点心实际上桌。');
  var missing=both?'可以对比这次实际完成的点法，也可以继续尝试。':methods.length?'再体验另外任意一种点法，就能进行对比。':'任意两种点法都有点心上桌后，就能进行对比。';
  return {id:session.id,version:version,title:title,lines:lines,missing:missing,available:available,menu:by.menu,cart:by.trolley,paper:by.paper,all:session.orders.slice(),methods:methods,carts:session.carts.slice(),shared:shared,both:both};
 }
 function fact(id){var s=get(),scope='根据这一轮实际完成的点单与上桌记录。';
  if(id==='overview')return {title:s.title,text:s.lines.join(' ' )+' '+s.missing,scope:scope};
  if(id==='choice'){var descriptions={menu:'翻页菜单先看名称和图片，再选择一份点心。',trolley:'推车取餐先看车上陈列的点心，再当面选择。',paper:'点心纸先填写菜目份数，可以一起核对，再交给伙计。'};return {title:'选择时，你先看见了什么？',text:s.methods.map(function(m){return descriptions[m];}).join(' ')+' '+s.lines.join(' '),scope:scope};}
  if(id==='arrival'){var descriptions={menu:'翻页菜单确认后，等待所点的一份送到桌上。',trolley:'推车取餐从车上取走选中的一笼或一碟，移到这张桌上。',paper:'点心纸核对交单后，伙计把这一单的点心逐份送到三桌。'};return {title:'这些点心分别怎样来到桌上？',text:s.methods.map(function(m){return descriptions[m];}).join(' '),scope:scope};}
  if(id==='same')return {title:'同一道点心，在不同点法里有什么感受？',text:s.shared.map(function(o){return '你通过'+o.methods.map(function(m){return labels[m];}).join('、')+'都点过'+TEA_FOODS[o.index].name+'。';}).join(' ')+'可以把菜品保持一致，比较选择、交单与上桌的过程。',scope:scope};
  if(id==='repeat')return {title:'继续加单时，你怎样选择？',text:s.lines.join(' ')+'至少一种点法中，你完成了不止一轮点单。原来上桌的点心仍保留。',scope:scope};
  if(id==='carts')return {title:'两辆车的陈列有什么不同？',text:'这一轮蒸点车与煎炸烘焙车都已到达。蒸点用蒸笼成摞陈列，煎炸点用层架承托瓷碟。'+(s.cart.length?'你从车上选了'+names(s.cart)+'。':''),scope:scope};
 }
 document.addEventListener('teahouse:dish-served',function(e){var d=e.detail;if(!d||!labels[d.mode]||!TEA_FOODS[d.index])return;session.orders.push({mode:d.mode,index:d.index,station:d.station||d.mode,orderId:d.orderId||'portion-'+session.orders.length});});
 document.addEventListener('teahouse:cart-arrived',function(e){var i=e.detail.cart;if((i===0||i===1)&&!session.carts.includes(i))session.carts.push(i);});
 window.TeaExperience={get snapshot(){return JSON.parse(JSON.stringify(get()));},fact:fact};
})();
