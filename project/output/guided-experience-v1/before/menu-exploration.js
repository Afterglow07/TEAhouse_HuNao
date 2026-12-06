/* A source-bounded exploration layer shared by the local shell and native build. */
(function () {
  'use strict';
  var KEY='teahouse.menu-exploration.v1';
  var state={version:1,experienced:[],read:[],saved:[],questions:[]};
  var storageOK=true, active=false, previousFocus=null, selected='choice', tab='difference';
  var allowed=['choice','arrival','coexist'];
  try {
    var stored=JSON.parse(localStorage.getItem(KEY)||'null');
    if(stored&&stored.version===1){
      ['experienced','read','saved'].forEach(function(k){var choices=k==='experienced'?['menu','trolley']:allowed;state[k]=Array.isArray(stored[k])?stored[k].filter(function(v,i,a){return choices.indexOf(v)>=0&&a.indexOf(v)===i;}):[];});
      state.questions=Array.isArray(stored.questions)?stored.questions.filter(function(v){return typeof v==='string'&&v.trim();}).map(function(v){return v.slice(0,200);}).slice(-20):[];
    }
  } catch(e){storageOK=false;}
  var facts={
    choice:{title:'你先看见了什么？',text:'在这个体验里，翻菜单时，你先看点心的名称和图片，再确认点单；走到推车旁时，你先看见笼里的点心，再挑选一笼。两种操作把“看”和“选”放在了不同的场景里。',scope:'依据：刚才可亲手尝试的场景操作。菜单图、食品模型和动作均为体验重建，并非历史影像。'},
    arrival:{title:'点心怎样来到桌上？',text:'在这个体验里，菜单点单确认后，一笼点心送到桌上；推车选点则从车上移走最上面的一笼，下方的蒸笼继续保留。你可以返回场景再试一次，比较选择和上桌的过程。',scope:'依据：本项目交互规则。取笼动作不作为某家真实茶楼服务流程的证据。'},
    coexist:{title:'两种点法，能在同一家店出现吗？',text:'香港旅发局的美心皇宫介绍同时提到平日的单点菜单，以及周末的推车点心。这提供了两种供餐方式在同一家店、不同时间安排下出现的例子。',scope:'依据：香港旅发局《美心皇宫》，2026年11月30日回查。单店介绍不能证明所有茶楼都一样，也不能据此推出两种点法的起源或先后替代关系。'}
  };
  function add(key,value){if(state[key].indexOf(value)<0)state[key].push(value);}
  function persist(){try{localStorage.setItem(KEY,JSON.stringify(state));storageOK=true;}catch(e){storageOK=false;}updateSummary();}
  var panel=document.createElement('section');panel.id='explore-panel';panel.hidden=true;
  panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');panel.setAttribute('aria-labelledby','explore-title');
  panel.innerHTML='<header class="explore-head"><div><h2 id="explore-title">同一笼点心，两种选择</h2><p>亲手试过，再把差异放到一起看。</p></div><button id="explore-close">返回茶楼 · Esc</button></header>'+
    '<div class="explore-body"><div class="explore-visual"><div class="explore-mode-labels"><span>翻菜单，先选再上桌</span><span>看推车，见到再选择</span></div><figure><div class="explore-stage" id="explore-stage"><img src="assets/explore-trolley.png" alt="场景示意：推车上的六摞点心，打开笼盖后可以选择"><img class="explore-image-menu" src="assets/explore-menu.png" alt="场景示意：拿到眼前的菜单，纸页上可以选择点心"><div class="explore-divider" aria-hidden="true"></div><input id="explore-slider" type="range" min="0" max="100" value="50" aria-label="拖动对照菜单与推车" aria-valuetext="菜单显示50%，推车显示50%"></div><figcaption>拖动分界线，查看两种选择方式。画面取自当前3D体验，是交互示意，不是历史照片或同一位置的旧今复原。</figcaption></figure><p class="explore-step-label"><span>看名称与图片 → 确认点单 → 上桌</span><span>开盖看点心 → 选择一笼 → 移到桌上</span></p><div class="explore-try"><button data-try="menu">回场景试菜单点单</button><button data-try="trolley">回场景试推车取点</button></div><p id="explore-experienced" class="explore-step-label"></p></div>'+
    '<div class="explore-reading"><div class="explore-tabs" role="tablist" aria-label="探索内容"><button id="explore-tab-difference" role="tab" aria-controls="explore-copy" data-tab="difference" aria-selected="true">眼前差异</button><button id="explore-tab-background" role="tab" aria-controls="explore-copy" data-tab="background" aria-selected="false" tabindex="-1">历史与文化</button><button id="explore-tab-sources" role="tab" aria-controls="explore-copy" data-tab="sources" aria-selected="false" tabindex="-1">出处</button><button id="explore-tab-notebook" role="tab" aria-controls="explore-copy" data-tab="notebook" aria-selected="false" tabindex="-1">我的发现</button></div><div id="explore-copy" class="explore-copy" role="tabpanel" aria-labelledby="explore-tab-difference"></div></div></div>'+
    '<footer class="explore-foot"><p id="explore-summary" role="status" aria-live="polite"></p><button id="explore-save" class="explore-primary">记下这条发现</button></footer>';
  document.body.appendChild(panel);
  var copy=document.getElementById('explore-copy'),slider=document.getElementById('explore-slider');
  function updateSummary(){
    document.getElementById('explore-summary').textContent=storageOK?'已保存 '+state.saved.length+' 条发现、'+state.questions.length+' 个待查问题 · 保存在此浏览器':'浏览器未能保存记录；本次仍可继续探索，关闭页面后可能丢失。';
    document.getElementById('explore-experienced').textContent='已体验：'+(state.experienced.map(function(v){return v==='menu'?'菜单点单':'推车取点';}).join('、')||'还没有完成点餐；可先返回场景试一试。');
    var save=document.getElementById('explore-save');save.hidden=tab!=='difference';save.textContent=state.saved.indexOf(selected)>=0?'已记下这条发现':'记下这条发现';save.disabled=state.saved.indexOf(selected)>=0;
    document.getElementById('explore-notebook').textContent='我的发现'+(state.saved.length?' · '+state.saved.length:'');
  }
  function questionForm(){return '<div class="explore-questions"><label for="explore-question">你还想知道什么？</label><div class="explore-question-row"><input id="explore-question" maxlength="200" placeholder="例如：推车点心什么时候开始流行？"><button id="explore-keep-question">记下问题</button></div><p class="explore-muted">问题先保存为待查。历史、文化与知乎经历的材料尚未接入，本版不生成AI回答。</p><p id="explore-question-status" role="status" aria-live="polite"></p></div>';}
  function render(){
    copy.parentElement.scrollTop=0;
    panel.querySelectorAll('[data-tab]').forEach(function(b){var on=b.dataset.tab===tab;b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1;});
    copy.setAttribute('aria-labelledby','explore-tab-'+tab);
    if(tab==='difference'){
      add('read',selected);
      copy.innerHTML='<div class="explore-differences" aria-label="选择一个差异">'+allowed.map(function(id){return '<button data-difference="'+id+'" aria-pressed="'+(id===selected)+'">'+({choice:'先看见什么',arrival:'怎样上桌',coexist:'能否并存'})[id]+'</button>';}).join('')+'</div><h3>'+facts[selected].title+'</h3><p>'+facts[selected].text+'</p><p class="explore-muted">'+facts[selected].scope+'</p><button id="explore-source-detail">查看这条发现的依据</button>'+questionForm();
    } else if(tab==='background') {
      copy.innerHTML='<h3>动作背后的茶楼生活</h3><p>这里将从刚才的点法，继续探索它的历史背景、服务方式与茶客经历。</p><h4>历史背景 · 材料待补</h4><p>两种做法在哪些地区、哪些年代出现？经历了什么变化？目前没有足够材料给出起源或演变结论。</p><h4>文化背景 · 材料待补</h4><p>这些做法与茶客、伙计之间的交流和茶楼经营有什么关系？需要具体案例和原文支持。</p><h4>知乎经历 · 材料待补</h4><p>这里将并列展示不同茶客的亲历与观点，并注明各自的地点、年代和出处。</p>'+questionForm();
    } else if(tab==='sources') {
      copy.innerHTML='<h3>这条发现，依据在哪里？</h3><h4>场景中的两种操作</h4><p>菜单翻页、点单上桌、推车开盖及取笼来自本项目的交互重建。对照图是当前场景截图，不能作为历史证据。</p><h4>香港旅发局《美心皇宫》</h4><p>来源摘要：该页面在同一店铺介绍中，分别描述平日的单点菜单与周末的推车点心。</p><p class="explore-muted">范围：香港中环大会堂美心皇宫的店铺介绍。回查日期：2026年11月30日。支持一个并存案例，不支持起源、普及年代或全国性的变化结论。</p><p><a href="https://www.discoverhongkong.com/tc/place-to-go/travel.guide-maxim-s-palace.html" target="_blank" rel="noopener noreferrer">打开香港旅发局原文</a></p><h4>历史、文化与知乎材料</h4><p>尚未接入本组正式内容包。后续会附作者、相关原文、链接和核实状态。</p>';
    } else {
      copy.innerHTML='<h3>带走一点发现</h3><p class="explore-muted">保存的是发现和待查问题。桌上的点心不在这里保存。</p><ul class="explore-notes" id="explore-saved-list"></ul><h4>待查问题</h4><ul class="explore-notes" id="explore-question-list"></ul><h4>下一站：茶具</h4><p>茶具组的文化材料与对照尚待接入。现在可以返回茶楼，继续体验两种点法。</p><button id="explore-export" aria-expanded="false">查看可复制记录</button><div id="explore-record-text" hidden><label for="explore-record">探索记录文本 · 可全选复制</label><textarea id="explore-record" readonly rows="10"></textarea></div>';
      var list=document.getElementById('explore-saved-list');
      if(!state.saved.length)list.textContent='还没有保存发现。去“眼前差异”里，记下一条想带走的内容。';
      state.saved.forEach(function(id){var li=document.createElement('li'),b=document.createElement('button');b.textContent=facts[id].title;b.onclick=function(){selected=id;tab='difference';render();};li.appendChild(b);var small=document.createElement('small');small.textContent=id==='coexist'?'店铺介绍 · 已回查来源':'场景观察 · 交互示意';li.appendChild(small);list.appendChild(li);});
      var questions=document.getElementById('explore-question-list');
      if(!state.questions.length)questions.textContent='还没有记下待查问题。';
      state.questions.forEach(function(q){var li=document.createElement('li');li.textContent=q;questions.appendChild(li);});
    }
    persist();
  }
  function open(detail){
    previousFocus=document.activeElement;active=true;panel.hidden=false;
    ['hud','app-canvas','menu-panel','hotspot','order-experience','trolley-experience'].forEach(function(id){var el=document.getElementById(id);if(el)el.inert=true;});
    tab=detail&&detail.tab==='notebook'?'notebook':'difference';panel.querySelector('.explore-body').scrollTop=0;render();
    document.getElementById('explore-close').focus();
  }
  function close(){
    active=false;panel.hidden=true;
    ['hud','app-canvas','menu-panel','hotspot','order-experience','trolley-experience'].forEach(function(id){var el=document.getElementById(id);if(el)el.inert=false;});
    document.dispatchEvent(new CustomEvent('teahouse:explore-close'));
    var focus=previousFocus&&previousFocus.getClientRects().length?previousFocus:document.getElementById('explore-launch');focus.focus();
  }
  function request(detail){document.dispatchEvent(new CustomEvent('teahouse:explore-request',{detail:detail||{}}));}
  document.getElementById('explore-launch').onclick=function(){request();};
  document.getElementById('explore-notebook').onclick=function(){request({tab:'notebook'});};
  document.getElementById('order-explore').onclick=function(){request();};
  document.getElementById('trolley-explore').onclick=function(){request();};
  document.getElementById('explore-close').onclick=close;
  slider.addEventListener('input',function(){var v=Number(slider.value);document.getElementById('explore-stage').style.setProperty('--split',v+'%');slider.setAttribute('aria-valuetext','菜单显示'+v+'%，推车显示'+(100-v)+'%');});
  panel.addEventListener('click',function(e){
    var b=e.target.closest('button');if(!b)return;
    if(b.dataset.tab){tab=b.dataset.tab;render();document.getElementById('explore-tab-'+tab).focus();}
    if(b.dataset.difference){selected=b.dataset.difference;render();copy.querySelector('[data-difference="'+selected+'"]').focus();}
    if(b.dataset.try){var mode=b.dataset.try;close();document.dispatchEvent(new CustomEvent('teahouse:explore-try',{detail:{mode:mode}}));}
    if(b.id==='explore-source-detail'){tab='sources';render();document.getElementById('explore-tab-sources').focus();}
    if(b.id==='explore-save'){add('saved',selected);persist();}
    if(b.id==='explore-keep-question'){
      var input=document.getElementById('explore-question'),q=input.value.trim(),message=document.getElementById('explore-question-status');
      if(!q){message.textContent='先写下一个你想查的问题。';input.focus();return;}
      if(state.questions.indexOf(q)<0){state.questions.push(q);state.questions=state.questions.slice(-20);}persist();input.value='';message.textContent=storageOK?'已记为待查问题。可到“我的发现”回看。':'本次已记下，但浏览器未能持久保存。';
    }
    if(b.id==='explore-export'){
      var content='# 我的胡闹茶楼探索\n\n'+state.saved.map(function(id){return '## '+facts[id].title+'\n'+facts[id].text+'\n'+facts[id].scope;}).join('\n\n')+'\n\n## 来源\n香港旅发局《美心皇宫》\nhttps://www.discoverhongkong.com/tc/place-to-go/travel.guide-maxim-s-palace.html\n\n## 待查问题\n'+state.questions.map(function(q){return '- '+q;}).join('\n')+'\n\n历史、文化及知乎内容包尚未接入；场景操作为交互示意。\n';
      var record=document.getElementById('explore-record'),container=document.getElementById('explore-record-text');
      container.hidden=!container.hidden;b.setAttribute('aria-expanded',String(!container.hidden));
      if(!container.hidden){record.value=content;record.focus();record.select();}
    }
  });
  panel.querySelector('[role=tablist]').addEventListener('keydown',function(e){
    if(['ArrowLeft','ArrowRight','Home','End'].indexOf(e.key)<0)return;
    var tabs=Array.from(panel.querySelectorAll('[data-tab]')),i=tabs.indexOf(document.activeElement);if(i<0)return;
    e.preventDefault();i=e.key==='Home'?0:e.key==='End'?tabs.length-1:(i+(e.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;
    tab=tabs[i].dataset.tab;render();tabs[i].focus();
  });
  document.addEventListener('keydown',function(e){
    if(!active)return;
    if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close();return;}
    if(e.key==='Tab'){
      var stops=Array.from(panel.querySelectorAll('button:not(:disabled),input,a[href]')).filter(function(el){return el.getClientRects().length&&el.tabIndex>=0;}),first=stops[0],last=stops[stops.length-1];
      if(!panel.contains(document.activeElement)){e.preventDefault();first.focus();}
      else if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
      else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
    }
  },true);
  panel.addEventListener('keydown',function(e){e.stopPropagation();});
  document.addEventListener('teahouse:explore-open',function(e){open(e.detail);});
  document.addEventListener('teahouse:dish-served',function(e){add('experienced',e.detail.mode);persist();});
  document.addEventListener('teahouse:ready',function(){document.getElementById('explore-launch').disabled=false;document.getElementById('explore-notebook').disabled=false;if(new URLSearchParams(location.search).has('explore'))request();});
  window.TeaExploration={get state(){return JSON.parse(JSON.stringify(state));},get active(){return active;}};
  updateSummary();
})();
