/* Session evidence is recorded only when a serving really arrives. */
(function(){
 'use strict';
 var session={id:Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,7),orders:[],carts:[]};
 function food(i){return window.TEA_FOODS[i];}
 function names(orders){return orders.map(function(o){return food(o.index).name;}).join('、');}
 function get(){
  var menu=session.orders.filter(function(o){return o.mode==='menu';}),cart=session.orders.filter(function(o){return o.mode==='trolley';});
  var paper=session.orders.filter(function(o){return o.mode==='paper';});
  var shared=menu.filter(function(o,i,a){return cart.some(function(c){return c.index===o.index;})&&a.findIndex(function(c){return c.index===o.index;})===i;});
  var both=menu.length>0&&cart.length>0,available=['overview'];
  if(both)available.push('choice','arrival');if(shared.length)available.push('same');if(session.carts.length===2)available.push('carts');if(menu.length>=2||cart.length>=2)available.push('repeat');available.push('coexist');
  var version=shared.length?'same':session.carts.length===2?'carts':menu.length>=2||cart.length>=2?'repeat':both?'both':menu.length?'menu':cart.length?'trolley':paper.length?'paper':'start';
  var title=({paper:'这一桌，你用点心纸填写份数',same:'同一道点心，你试了两种点法',carts:'两辆车，不同的点心陈列',repeat:'从第一份，到继续加单',both:'你这次的两种点单经历',menu:'这次，你先从菜单选起',trolley:'这次，你先在推车旁选点',start:'还没有完成点单，先试一份'})[version];
  var lines=[];if(menu.length)lines.push('菜单点单 '+menu.length+' 份：'+names(menu)+'。');if(cart.length)lines.push('推车取点 '+cart.length+' 份：'+names(cart)+'。');
  if(paper.length)lines.push('点心纸点单 '+paper.length+' 份：'+names(paper)+'。');
  if(!lines.length)lines.push('本轮还没有点心实际上桌。浏览菜单或打开推车不算完成点单。');
  var missing=paper.length?'点心纸已交付，可以继续加单，也可以换桌试其他点法。':both?'你可以选择一项观察，再确认它是否符合自己的感受。':menu.length?'还没有从推车取点，暂时不能把两种点法都算作亲身体验。':cart.length?'还没有完成菜单点单，暂时不能把两种点法都算作亲身体验。':'完成一份点单后，这里会根据你的操作更新。';
  return {id:session.id,version:version,title:title,lines:lines,missing:missing,available:available,menu:menu,cart:cart,paper:paper,all:session.orders.slice(),carts:session.carts.slice(),shared:shared,both:both};
 }
 function fact(id){var s=get(),scope='依据：本轮实际完成的场景操作；点心模型、上桌动作均为项目重建。';
  if(id==='overview')return {title:s.title,text:s.lines.join(' ' )+' '+s.missing,scope:scope};
  if(id==='same')return {title:'同一道菜，两种点法有什么不同？',text:'你用菜单和推车都点过'+names(s.shared)+'。这次可以把菜品保持一致，只比较看图点单与面对点心选取的过程。你觉得差别发生在选择前，还是上桌时？',scope:scope};
  if(id==='carts')return {title:'换车之后，你看见了什么变化？',text:'本轮蒸点车和煎炸烘焙车都已到达。前者用蒸笼成摞陈列，后者用三层架承托平放的瓷碟。'+(s.cart.length?'你从车上选了'+names(s.cart)+'。':'你还没有从车上取点。')+'你觉得哪种陈列更容易看清点心？',scope:scope+'这里只比较本项目的陈列，不据此断定所有餐车的结构。'};
  if(id==='repeat')return {title:'继续点单时，你怎样作选择？',text:s.lines.join(' ')+'你在至少一种点法中连续点了不止一份，之前上桌的点心继续保留。你是继续点原来的菜，还是尝试了别的菜？这些记录不能直接说明你更喜欢哪种点法。',scope:scope};
  if(id==='choice')return {title:'你先看见了什么？',text:'你通过菜单点了'+names(s.menu)+'，通过推车选了'+names(s.cart)+'。菜单先给出名称和图片；推车让你面对车上的点心再选择。'+(s.shared.length?'你还对同一道菜试过两种点法。':'本轮两种方式点了不同菜，菜品差异也可能影响你的感受。'),scope:scope};
  if(id==='arrival')return {title:'你的点心怎样来到桌上？',text:'菜单点单 '+s.menu.length+' 份确认后送到桌上；推车取点 '+s.cart.length+' 份从车上的对应位置移到桌上。两种方式都保留了之前的点心。你注意到了等待和取餐动作的差别吗？',scope:scope+'取餐动作不是某家真实茶楼的服务流程证据。'};
 }
 document.addEventListener('teahouse:dish-served',function(e){var d=e.detail;if(!d||!['menu','trolley','paper'].includes(d.mode)||!food(d.index))return;session.orders.push({mode:d.mode,index:d.index,station:d.station||d.mode});});
 document.addEventListener('teahouse:cart-arrived',function(e){var i=e.detail.cart;if((i===0||i===1)&&!session.carts.includes(i))session.carts.push(i);});
 window.TeaExperience={get snapshot(){return JSON.parse(JSON.stringify(get()));},fact:fact};
})();
