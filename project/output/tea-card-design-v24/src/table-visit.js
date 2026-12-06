/* Each real table owns one ordering method. Only completed deliveries count. */
(function(){
 'use strict';
 var ready=false,busy=false,station=null,reading=false,free=false,decorReady=false;
 var tables={paper:{title:'拿点心纸，填写想吃的份数',task:'在空白格里填写份数，核对后交给伙计。未交单的选择会保留。',action:'拿点心纸'},menu:{title:'先看菜单，再等点心上桌',task:'翻看名称和图片，选一道点心。确认后，看看它怎样送到你的桌上。',action:'拿起菜单'},trolley:{title:'等车过来，面对点心选一份',task:'等推车停稳，开盖看蒸点，也可以请来另一辆车。选好后，将整笼或整碟端到这张桌上。',action:'请点心车过来'}};
 var panel=document.createElement('section');panel.id='visit-guide';panel.setAttribute('aria-label','选择点单体验');
 panel.innerHTML='<div class="table-heading"><h1>胡闹茶楼</h1><div class="table-links"><button id="table-notes">我的发现</button><button id="house-stories">茶楼留言</button></div></div><nav id="table-navigation" aria-label="选择一张桌子"><button data-station="menu"><span>一桌 · 菜单点单</span><small></small></button><button data-station="trolley"><span>二桌 · 推车选点</span><small></small></button><button data-station="paper"><span>三桌 · 点心纸</span><small></small></button></nav><h2 id="visit-title"></h2><p id="visit-task"></p><p id="visit-result" role="status" aria-live="polite"></p><div class="visit-actions"><button id="visit-next" disabled>正在准备茶楼…</button><button id="table-compare" disabled>两桌都试过，再来对比</button><button id="table-close-reading" hidden>回到桌边</button></div>';
 document.body.appendChild(panel);document.body.classList.add('table-visit');
 var freeButton=document.createElement('button');freeButton.id='visit-free';freeButton.textContent='自由探索店面';panel.querySelector('.visit-actions').appendChild(freeButton);
 var bar=document.createElement('aside');bar.id='free-toolbar';bar.hidden=true;bar.innerHTML='<p>自由探索 · WASD / 方向键走动，拖动环顾；点击发光圆圈，了解陈设、桌椅和已上桌的点心。</p><button id="free-tables">回到点单体验</button><button id="free-notes">我的发现</button><button id="free-stories">茶楼留言</button>';document.body.appendChild(bar);
 document.getElementById('free-stories').onclick=function(){TeaCommunity.open('house');};
 var controls=document.createElement('nav');controls.id='walk-controls';controls.setAttribute('aria-label','移动方向');controls.hidden=true;controls.innerHTML='<button data-walk="KeyW" aria-label="前进">前</button><button data-walk="KeyA" aria-label="向左">左</button><button data-walk="KeyS" aria-label="后退">后</button><button data-walk="KeyD" aria-label="向右">右</button>';document.body.appendChild(controls);
 function setFree(on){if(busy)return;if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();if(window.TeaDishKnowledge&&TeaDishKnowledge.active)TeaDishKnowledge.close();if(on&&station)emit('teahouse:station-request',{station:station});free=on;document.body.classList.toggle('free-roam',on);render();}
 freeButton.onclick=function(){setFree(true);};document.getElementById('free-tables').onclick=function(){setFree(false);};document.getElementById('free-notes').onclick=function(){emit('teahouse:explore-request',{tab:'notebook'});};
 controls.querySelectorAll('button').forEach(function(b){function signal(on){emit('teahouse:walk',{code:b.dataset.walk,down:on});}b.onpointerdown=function(e){b.setPointerCapture(e.pointerId);signal(true);};b.onpointerup=b.onpointercancel=b.onlostpointercapture=function(){signal(false);};});
 document.addEventListener('teahouse:decor-ready',function(){decorReady=true;render();});
 document.addEventListener('teahouse:decor-error',function(){freeButton.textContent='陈设加载失败，请刷新重试';});

 var next=panel.querySelector('#visit-next'),compare=panel.querySelector('#table-compare');
 function emit(name,detail){document.dispatchEvent(new CustomEvent(name,{detail:detail||{}}));}
 function orders(mode){var s=window.TeaExperience&&TeaExperience.snapshot;return s?s[mode==='menu'?'menu':mode==='paper'?'paper':'cart']:[];}
 function render(){
  panel.hidden=free;bar.hidden=!free||reading;controls.hidden=!free||reading;freeButton.disabled=!ready||!decorReady||busy;
  document.body.dataset.tableStation=station||'entry';document.body.classList.toggle('table-reading',reading);
  panel.querySelectorAll('[data-station]').forEach(function(b){var mode=b.dataset.station,n=orders(mode).length;b.disabled=!ready||busy;b.setAttribute('aria-current',station===mode?'location':'false');b.querySelector('small').textContent=n?'已上桌 '+n+' 份':'尚未点单';});
  var t=tables[station],n=t?orders(station).length:0;
  document.getElementById('visit-title').textContent=t?t.title:'找张桌子，换一种点法';
  document.getElementById('visit-task').textContent=t?t.task:'一桌翻菜单，二桌看推车，三桌拿点心纸。选一张桌子开始，点过的食物会留在各自桌上；随时可以换桌。';
  document.getElementById('visit-result').textContent=busy?'正在上菜，送达后可以继续或换桌。':t?(n?'这张桌已上桌 '+n+' 份。可以继续加点，也可以换桌体验。':'先让一份点心真正来到这张桌上。'):ready?'三种方式可任选先后。':'正在准备场景与点心…';
  next.hidden=!station||reading;next.disabled=!ready||busy;next.textContent=busy?'正在上菜…':t?(n?'继续'+(station==='menu'?'菜单点单':station==='paper'?'填写点心纸':'从车上选点'):t.action):'先选一张桌子';
  var methods=['menu','trolley','paper'].filter(function(m){return orders(m).length>0;}),both=methods.length>=2;compare.disabled=!both||busy||!ready;compare.hidden=reading;compare.textContent=both?(methods.length===3?'对比这三种点法':'对比这两种点法'):'任意两种上桌后再来对比';
  document.getElementById('table-close-reading').hidden=!reading;document.getElementById('table-notes').disabled=!ready||busy;
  var old=panel.querySelector('.dish-inline-entry');if(old)old.remove();
  if(t&&!busy&&!reading&&window.TeaDishKnowledge)TeaDishKnowledge.renderEntry(panel);
 }
 function select(mode){if(!ready||busy||!tables[mode])return false;if(window.TeaDishKnowledge&&TeaDishKnowledge.active)TeaDishKnowledge.close();if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();emit('teahouse:station-request',{station:mode});return station===mode;}
 panel.querySelectorAll('[data-station]').forEach(function(b){b.onclick=function(){select(b.dataset.station);};});
 next.onclick=function(){if(station&&!busy)emit('teahouse:station-play',{station:station});};
 compare.onclick=function(){if(!compare.disabled)emit('teahouse:explore-request',{tab:'difference'});};
 document.getElementById('house-stories').onclick=function(){TeaCommunity.open('house');};
 document.getElementById('table-notes').onclick=function(){emit('teahouse:explore-request',{tab:'notebook'});};
 document.getElementById('table-close-reading').onclick=function(){document.getElementById('explore-close').click();};
 document.addEventListener('teahouse:ready',function(){ready=true;render();});
 document.addEventListener('teahouse:station-changed',function(e){station=e.detail.station;render();});
 document.addEventListener('teahouse:serving-start',function(){busy=true;render();});
 document.addEventListener('teahouse:serving-cancelled',function(){busy=false;render();});
 document.addEventListener('teahouse:dish-served',function(e){busy=!!e.detail.pending;render();});
 document.addEventListener('teahouse:explore-open',function(){reading=true;render();});
 document.addEventListener('teahouse:explore-close',function(){reading=false;render();});
 new ResizeObserver(function(){document.documentElement.style.setProperty('--visit-header-end',Math.ceil(panel.getBoundingClientRect().bottom)+'px');}).observe(panel);
 window.TeaVisit={select:select,get state(){return{free:free,decorReady:decorReady,ready:ready,busy:busy,station:station,menuCount:orders('menu').length,cartCount:orders('trolley').length,paperCount:orders('paper').length};}};
 render();
})();
