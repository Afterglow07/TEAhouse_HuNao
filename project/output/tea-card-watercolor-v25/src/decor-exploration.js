/* Only deliberately opened objects enter this browser's personal discoveries. */
(function(){
 'use strict';
 var KEY='teahouse.decor-discoveries.v1',found=[],active=false,previousFocus=null,restores=[],storageOK=true;
 try{var stored=JSON.parse(localStorage.getItem(KEY)||'[]');if(Array.isArray(stored))found=stored.filter(function(x){return x&&TEA_DECOR_CONTENT[x.id]&&x.id!=='bird';}).map(function(x){var d=TEA_DECOR_CONTENT[x.id];return Object.assign({},x,{intro:(d.summary||[d.intro]).join('\n'),detail:'',scope:'',sources:d.sources});});}catch(e){storageOK=false;}
 function esc(t){return String(t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
 var panel=document.createElement('section');panel.id='decor-reading';panel.hidden=true;panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');panel.setAttribute('aria-labelledby','decor-reading-title');
 panel.innerHTML='<header><h2 id="decor-reading-title"></h2><button id="decor-reading-close">回到茶楼 · Esc</button></header><article id="decor-reading-body"></article><p id="decor-record-status" role="status" aria-live="polite"></p>';
 document.body.appendChild(panel);
 function save(){try{localStorage.setItem(KEY,JSON.stringify(found));}catch(e){storageOK=false;}}
 function open(id){var d=TEA_DECOR_CONTENT[id];if(!d||active)return false;
  previousFocus=document.activeElement;active=true;panel.hidden=false;restores=[];
  ['app-canvas','visit-guide','free-toolbar','walk-controls','menu-panel','hud','explore-panel'].forEach(function(id){var e=document.getElementById(id);if(e){restores.push([e,e.inert]);e.inert=true;}});
  document.getElementById('decor-reading-title').textContent=d.name;
  document.getElementById('decor-reading-body').innerHTML='<h3>'+esc(d.question)+'</h3>'+(d.summary||[d.intro,d.detail]).filter(Boolean).map(function(p){return '<p>'+esc(p)+'</p>';}).join('')+'<h3>阅读完整版</h3>'+window.TeaSourceLabels(d.sources).map(function(s){return '<a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.label)+' ↗</a>';}).join('');
  var ask=document.createElement('button');ask.className='questions-entry';ask.textContent='就这个物件提问';ask.onclick=function(){TeaQuestions.open('',id.indexOf('dish-')===0?id.slice(5):'decor:'+id);};document.getElementById('decor-reading-body').appendChild(ask);
  if(window.TeaQuestions)TeaQuestions.mount(document.getElementById('decor-reading-body'),id.indexOf('dish-')===0?id.slice(5):'decor:'+id);
  if(window.TeaCommunity)TeaCommunity.mount(document.getElementById('decor-reading-body'),id.indexOf('dish-')===0?id.slice(5):'decor:'+id);
  var old=found.findIndex(function(x){return x.id===id;}),record={id:id,name:d.name,question:d.question,intro:(d.summary||[d.intro]).join('\n'),detail:'',scope:d.scope,sources:d.sources,openedAt:old<0?new Date().toISOString():found[old].openedAt};if(old<0)found.push(record);else found[old]=record;save();
  document.getElementById('decor-record-status').textContent=storageOK?'已记入我的发现 · 保存在此浏览器':'已记为本次发现；浏览器无法持久保存，请及时复制记录。';
  document.dispatchEvent(new CustomEvent('teahouse:decor-open',{detail:{id:id}}));panel.querySelector('article').scrollTop=0;document.getElementById('decor-reading-close').focus();return true;
 }
 function close(){if(!active)return;active=false;panel.hidden=true;restores.forEach(function(r){r[0].inert=r[1];});restores=[];document.dispatchEvent(new CustomEvent('teahouse:decor-close'));if(previousFocus&&previousFocus.isConnected&&previousFocus.getClientRects().length)previousFocus.focus();}
 document.getElementById('decor-reading-close').onclick=close;
 document.addEventListener('keydown',function(e){if(!active)return;if(e.key==='Escape'){e.preventDefault();close();}if(e.key==='Tab'){var stops=Array.from(panel.querySelectorAll('button,a[href],input,textarea,select')),a=stops[0],z=stops[stops.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus();}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus();}}e.stopImmediatePropagation();},true);
 document.addEventListener('teahouse:notebook-render',function(e){if(e.detail.tab!=='notebook')return;var host=document.getElementById('explore-copy'),s=document.createElement('section');s.id='decor-discoveries';var h=document.createElement('h4');h.textContent='我发现的店内物件';s.appendChild(h);
  if(!found.length){var p=document.createElement('p');p.textContent='还没有点开过店内物件。自由探索时，点一下你想了解的窗、字画或其他陈设。';s.appendChild(p);}else found.forEach(function(d){var b=document.createElement('button');b.dataset.decorFound=d.id;b.textContent=d.name+'：'+d.question;b.onclick=function(){open(d.id);};s.appendChild(b);});host.prepend(s);
 });
 window.TeaDecorKnowledge={open:open,close:close,get active(){return active;},get discoveries(){return JSON.parse(JSON.stringify(found));},exportText:function(){return '\n\n## 我发现的店内物件\n'+found.map(function(d){return '### '+d.name+'\n'+d.question+'\n'+d.intro+'\n'+d.detail+'\n'+window.TeaSourceLabels(d.sources).map(function(s){return s.label+' '+s.url;}).join('\n');}).join('\n\n');}};
})();
