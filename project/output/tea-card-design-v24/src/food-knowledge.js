/* Dish identity joins the menu selection, completed orders, and reading sources. */
(function(){
 'use strict';
 var active=false,selected=-1,view='table',previousFocus=null,restores=[],lastServed=-1,storageKey='teahouse.dish-reading.v1',read=[];
 try{var stored=JSON.parse(localStorage.getItem(storageKey)||'[]');if(Array.isArray(stored))read=stored.filter(function(id){return !!TEA_DISH_KNOWLEDGE[id];});}catch(e){}
 function esc(v){return String(v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
 function records(){var s=TeaExperience.snapshot,by={};s.menu.concat(s.cart,s.paper||[]).filter(function(o){return !window.TeaVisit||!TeaVisit.state.station||o.station===TeaVisit.state.station;}).forEach(function(o){if(!by[o.index])by[o.index]={index:o.index,menu:0,trolley:0,paper:0};by[o.index][o.mode]++;});return Object.keys(by).map(function(k){return by[k];});}
 function counts(i){return records().find(function(o){return o.index===i;});}
 function photo(i){var u='assets/food-'+TEA_FOODS[i].id+'.png';return (window.TEA_ASSET_URLS||{})[u]||u;}
 var menuButton=document.createElement('button');menuButton.id='book-knowledge';menuButton.textContent='先选一道，看看它的故事';menuButton.disabled=true;
 document.getElementById('game-book-toolbar').insertBefore(menuButton,document.getElementById('book-order'));
 var launch=document.createElement('button');launch.id='dish-notebook';launch.hidden=true;document.body.appendChild(launch);
 var panel=document.createElement('section');panel.id='dish-knowledge';panel.hidden=true;panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');panel.setAttribute('aria-labelledby','dish-knowledge-title');
 panel.innerHTML='<header class="dish-head"><div><h2 id="dish-knowledge-title"></h2><p id="dish-knowledge-context"></p></div><button id="dish-knowledge-close">回到茶楼 · Esc</button></header><div class="dish-layout"><nav id="dish-table-list" aria-label="本轮已点的菜品"></nav><article id="dish-reading"></article></div>';
 document.body.appendChild(panel);
 function renderEntry(target){var n=records().length;if(!n)return;var b=document.createElement('button');b.className='dish-inline-entry';b.textContent='看看这桌点心的故事 · '+n+' 道';b.onclick=function(){open();};target.appendChild(b);}
 function update(){var n=records().length;launch.hidden=!n;launch.textContent='这一桌的点心故事 · '+n+' 道';if(active)render();}
 function render(){
  var table=records(),isTable=view==='table';if(isTable&&!table.some(function(o){return o.index===selected;}))selected=table.length?table[table.length-1].index:-1;
  document.getElementById('dish-knowledge-title').textContent=isTable?'这一桌的点心故事':'菜单里，这一道的故事';
  document.getElementById('dish-knowledge-close').textContent=isTable?'回到茶楼 · Esc':'回到菜单 · Esc';
  document.getElementById('dish-knowledge-context').textContent=isTable?'本轮已上桌 '+table.length+' 道。点了什么，这里就留下什么。':'先了解这道点心，再决定要不要点。';
  var list=document.getElementById('dish-table-list');list.hidden=!isTable;
  list.innerHTML=table.map(function(o){var f=TEA_FOODS[o.index];return '<button data-dish="'+o.index+'" aria-pressed="'+(o.index===selected)+'"><img src="'+photo(o.index)+'" alt=""><span>'+f.short+'<small>'+((o.menu||0)+(o.trolley||0)+(o.paper||0))+' '+f.unit+(read.includes(f.id)?' · 已展开':'')+'</small></span></button>';}).join('');
  var body=document.getElementById('dish-reading');
  if(selected<0){body.innerHTML='<h3>点心上桌后，故事也会来到这里。</h3><p>还没有完成的点单不计入这一桌。</p>';return;}
  var food=TEA_FOODS[selected],data=TEA_DISH_KNOWLEDGE[food.id],order=counts(selected);
  body.innerHTML='<div class="dish-intro"><img src="'+photo(selected)+'" alt="'+food.name+'"><div><p class="dish-name">'+food.name+'</p><h3>'+data.hook+'</h3><p>'+data.lead+'</p></div></div><p class="dish-order-context">'+(order?'这一桌：'+(order.menu?'菜单点了 '+order.menu+' '+food.unit:'')+(order.menu&&order.trolley?'，':'')+(order.trolley?'推车选了 '+order.trolley+' '+food.unit:'')+(order.paper?'点心纸填了 '+order.paper+' '+food.unit:'')+'。':'菜单预览 · 尚未点这道')+'</p><section class="dish-section"><h4>文化背景</h4><p>'+data.culture+'</p></section><section class="dish-section"><h4>'+data.deep+'</h4><p>'+data.knowledge+'</p></section><section class="dish-sources"><h4>去知乎，继续读</h4>'+data.sources.map(function(s){return '<a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer"><span>'+esc(s.title.replace(/ - 知乎$/,''))+' ↗</span><small>'+esc(s.kind)+(s.author?' · '+esc(s.author):'')+(s.note?' · '+esc(s.note):'')+'</small></a>';}).join('')+'</section><button id="dish-save-reading">把这道的阅读线索存进“我的发现”</button><p id="dish-save-status" role="status"></p>';
  if(window.TeaCommunity)TeaCommunity.mount(body,food.id);
  document.dispatchEvent(new CustomEvent('teahouse:dish-read',{detail:{id:food.id}}));
  if(!read.includes(food.id)){read.push(food.id);try{localStorage.setItem(storageKey,JSON.stringify(read));}catch(e){}}
 }
 function open(index){
  if(active)return;view=Number.isInteger(index)?'menu':'table';selected=Number.isInteger(index)?index:lastServed;
  if(selected>=0&&!TEA_FOODS[selected])return;
  previousFocus=document.activeElement;active=true;panel.hidden=false;restores=[];
  ['app-canvas','menu-panel','visit-guide','hud','explore-panel','trolley-experience','order-experience','dish-notebook','visit-resume'].forEach(function(id){var el=document.getElementById(id);if(el){restores.push({el:el,inert:el.inert});el.inert=true;}});
  render();panel.querySelector('.dish-layout').scrollTop=0;document.getElementById('dish-knowledge-close').focus();
 }
 function close(){active=false;panel.hidden=true;restores.forEach(function(r){r.el.inert=r.inert;});restores=[];if(previousFocus&&previousFocus.isConnected&&previousFocus.getClientRects().length)previousFocus.focus();else if(!launch.hidden)launch.focus();}
 document.getElementById('dish-knowledge-close').onclick=close;launch.onclick=function(){open();};menuButton.onclick=function(){var i=TeaMenuBook.diagnostics.selected;if(i>=0)open(i);};
 panel.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.dish!==undefined){selected=Number(b.dataset.dish);render();panel.querySelector('.dish-layout').scrollTop=0;document.querySelector('#dish-table-list [data-dish="'+selected+'"]').focus();}
  if(b.id==='dish-save-reading'){var f=TEA_FOODS[selected],d=TEA_DISH_KNOWLEDGE[f.id];TeaExploration.saveStory({title:f.name+'：'+d.hook,text:(counts(selected)?'本轮已点这道。':'从菜单预览这道。')+d.culture+' '+d.knowledge,scope:d.sources.map(function(s){return s.kind+' '+s.title+' '+s.url;}).join('\n')});document.getElementById('dish-save-status').textContent=TeaExploration.storageOK?'已保存，稍后可以到“我的发现”回看。':'本次已记下；浏览器未能持久保存。';}
 });
 document.addEventListener('teahouse:dish-selected',function(e){var i=e.detail.index;menuButton.disabled=i<0;menuButton.textContent=i>=0?'了解'+TEA_FOODS[i].short+' · 知乎与故事':'先选一道，看看它的故事';});
 document.addEventListener('teahouse:station-changed',function(){update();});
 document.addEventListener('teahouse:dish-served',function(e){lastServed=e.detail.index;update();});
 document.addEventListener('keydown',function(e){if(!active)return;
  if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close();return;}
  if(e.key==='Tab'){var stops=Array.from(panel.querySelectorAll('button:not(:disabled),a[href],summary,input,textarea,select')).filter(function(el){return el.getClientRects().length&&el.tabIndex>=0;});var a=stops[0],z=stops[stops.length-1];if(!panel.contains(document.activeElement)||(!e.shiftKey&&document.activeElement===z)){e.preventDefault();a.focus();}else if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus();}}
  e.stopPropagation();
 },true);
 window.TeaDishKnowledge={open:open,close:close,renderEntry:renderEntry,get active(){return active;},get dishes(){return records();},get selected(){return selected;}};
})();
