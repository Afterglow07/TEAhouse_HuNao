/* A source-bounded exploration layer shared by the local shell and native build. */
(function () {
  'use strict';
  var KEY='teahouse.menu-exploration.v1';
  var state={version:1,experienced:[],read:[],saved:[],questions:[],snapshots:[]};
  var storageOK=true, active=false, previousFocus=null, selected='choice', tab='difference';
  var allowed=['overview','choice','arrival','same','carts','repeat','coexist'];
  var labels={overview:'本轮经历',choice:'先看见什么',arrival:'怎样上桌',same:'同菜对照',carts:'两辆车',repeat:'继续加单',coexist:'真实案例'};
  try {
    var stored=JSON.parse(localStorage.getItem(KEY)||'null');
    if(stored&&stored.version===1){
      ['experienced','read','saved'].forEach(function(k){var choices=k==='experienced'?['menu','trolley','paper']:allowed;state[k]=Array.isArray(stored[k])?stored[k].filter(function(v,i,a){return choices.indexOf(v)>=0&&a.indexOf(v)===i;}):[];});
      state.snapshots=Array.isArray(stored.snapshots)?stored.snapshots.filter(function(v){return v&&typeof v.session==='string'&&allowed.includes(v.fact)&&typeof v.title==='string'&&typeof v.text==='string'&&typeof v.scope==='string';}).slice(-40):[];
      state.questions=Array.isArray(stored.questions)?stored.questions.filter(function(v){return typeof v==='string'&&v.trim();}).map(function(v){return v.slice(0,200);}).slice(-20):[];
    }
  } catch(e){storageOK=false;}
  var facts={
    choice:{title:'你先看见了什么？',text:'在这个体验里，翻菜单时，你先看点心的名称和图片，再确认点单；走到推车旁时，你先看见车上的点心，再挑选一份。两种操作把“看”和“选”放在了不同的场景里。',scope:'依据：刚才可亲手尝试的场景操作。菜单图、食品模型和动作均为体验重建，并非历史影像。'},
    arrival:{title:'点心怎样来到桌上？',text:'在这个体验里，菜单点单确认后，一笼点心送到桌上；推车选点则从车上取走选中的整份点心，其余点心继续保留。你可以返回场景再试一次，比较选择和上桌的过程。',scope:'依据：本项目交互规则。取笼动作不作为某家真实茶楼服务流程的证据。'},
    coexist:{title:'两种点法，能在同一家店出现吗？',text:'香港旅发局的美心皇宫介绍同时提到平日的单点菜单，以及周末的推车点心。这提供了两种供餐方式在同一家店、不同时间安排下出现的例子。',scope:'依据：香港旅发局《美心皇宫》，2026年11月30日回查。单店介绍不能证明所有茶楼都一样，也不能据此推出两种点法的起源或先后替代关系。'}
  };
  function snapshot(){return TeaExperience.snapshot;}
  function currentFact(id){return TeaExperience.fact(id)||facts[id];}
  function escape(value){return String(value).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function savedCurrent(){var f=currentFact(selected);return state.snapshots.some(function(v){return v.session===snapshot().id&&v.fact===selected&&v.text===f.text;});}
  function saveFact(id){if(!snapshot().available.includes(id))return;var f=currentFact(id),sid=snapshot().id;
    if(!state.snapshots.some(function(v){return v.session===sid&&v.fact===id&&v.text===f.text;}))state.snapshots.push({session:sid,fact:id,title:f.title,text:f.text,scope:f.scope,orders:snapshot().lines.join(' ')});
    state.snapshots=state.snapshots.slice(-40);persist();
  }
  function renderSession(){var s=snapshot(),labels={menu:'翻页菜单',trolley:'推车取餐',paper:'点心纸'},by={menu:s.menu,trolley:s.cart,paper:s.paper},descs={menu:['名称与图片','选一道，确认后送到桌上'],trolley:['车上的实物点心','当面选择，取走一笼或一碟'],paper:['纸上的菜目和份数格','填写份数、核对后交给伙计']};
    document.getElementById('explore-title').textContent=s.title;panel.querySelector('.explore-head p').textContent=s.missing;
    var visual=panel.querySelector('.explore-visual');visual.innerHTML='<h3>这一轮实际完成的点法</h3><div class="method-comparison"><table><thead><tr><th scope="col">比较什么</th>'+s.methods.map(function(m){return '<th scope="col">'+labels[m]+'</th>';}).join('')+'</tr></thead><tbody>'+['选择时看到','怎样交单或取点','本轮实际上桌'].map(function(row,i){return '<tr><th scope="row">'+row+'</th>'+s.methods.map(function(m){return '<td>'+(i<2?descs[m][i]:by[m].length+' 份 · '+escape(by[m].map(function(o){return TEA_FOODS[o.index].short;}).join('、')))+'</td>';}).join('')+'</tr>';}).join('')+'</tbody></table></div>'+(s.methods.length===3?'<p class="comparison-hint">左右滑动表格，查看三种点法。</p>':'')+'<div id="explore-session" class="explore-session"></div><div class="explore-try"><button data-try="menu">试翻页菜单</button><button data-try="trolley">试推车取餐</button><button data-try="paper">试点心纸</button></div><p id="explore-experienced" class="explore-step-label"></p>';
    if(!s.methods.length)visual.querySelector('.method-comparison').textContent='先体验任意两种点法，再回来对比。';
    var block=document.getElementById('explore-session');s.lines.forEach(function(line){var p=document.createElement('p');p.textContent=line;block.appendChild(p);});
  }
  function add(key,value){if(state[key].indexOf(value)<0)state[key].push(value);}
  function persist(){try{localStorage.setItem(KEY,JSON.stringify(state));storageOK=true;}catch(e){storageOK=false;}updateSummary();}
  var panel=document.createElement('section');panel.id='explore-panel';panel.hidden=true;
  panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');panel.setAttribute('aria-labelledby','explore-title');
  panel.innerHTML='<header class="explore-head"><div><h2 id="explore-title">同一份点心，两种选择</h2><p>亲手试过，再把差异放到一起看。</p></div><button id="explore-close">返回茶楼 · Esc</button></header>'+
    '<div class="explore-body"><div class="explore-visual"><div class="explore-mode-labels"><span>翻菜单，先选再上桌</span><span>看推车，见到再选择</span></div><figure><div class="explore-stage" id="explore-stage"><img src="assets/explore-trolley.png" alt="场景示意：推车上的六摞点心，打开笼盖后可以选择"><img class="explore-image-menu" src="assets/explore-menu.png" alt="场景示意：拿到眼前的菜单，纸页上可以选择点心"><div class="explore-divider" aria-hidden="true"></div><input id="explore-slider" type="range" min="0" max="100" value="50" aria-label="拖动对照菜单与推车" aria-valuetext="菜单显示50%，推车显示50%"></div><figcaption>拖动分界线，查看两种选择方式。画面取自当前3D体验，是交互示意，不是历史照片或同一位置的旧今复原。</figcaption></figure><p class="explore-step-label"><span>看名称与图片 → 确认点单 → 上桌</span><span>开盖看点心 → 选择一笼 → 移到桌上</span></p><div id="explore-session" class="explore-session"></div><div class="explore-try"><button data-try="menu">回场景试菜单点单</button><button data-try="trolley">回场景试推车取点</button></div><p id="explore-experienced" class="explore-step-label"></p></div>'+
    '<div class="explore-reading"><div class="explore-tabs" role="tablist" aria-label="探索内容"><button id="explore-tab-difference" role="tab" aria-controls="explore-copy" data-tab="difference" aria-selected="true">眼前差异</button><button id="explore-tab-background" role="tab" aria-controls="explore-copy" data-tab="background" aria-selected="false" tabindex="-1">解释与案例</button><button id="explore-tab-sources" role="tab" aria-controls="explore-copy" data-tab="sources" aria-selected="false" tabindex="-1">出处</button><button id="explore-tab-notebook" role="tab" aria-controls="explore-copy" data-tab="notebook" aria-selected="false" tabindex="-1">我的发现</button></div><div id="explore-copy" class="explore-copy" role="tabpanel" aria-labelledby="explore-tab-difference"></div></div></div>'+
    '<footer class="explore-foot"><p id="explore-summary" role="status" aria-live="polite"></p><button id="explore-save" class="explore-primary">记下这条发现</button></footer>';
  document.body.appendChild(panel);
  var copy=document.getElementById('explore-copy'),slider=document.getElementById('explore-slider');
  function updateSummary(){
    document.getElementById('explore-summary').textContent=storageOK?'已保存 '+(state.saved.length+state.snapshots.length+(window.TeaDecorKnowledge?TeaDecorKnowledge.discoveries.length:0))+' 条发现、'+state.questions.length+' 个待查问题 · 保存在此浏览器':'浏览器未能保存记录；本次仍可继续探索，关闭页面后可能丢失。';
    var s=snapshot();document.getElementById('explore-experienced').textContent='本轮：'+(s.methods.length?s.methods.map(function(m){return {menu:'翻页菜单',trolley:'推车取餐',paper:'点心纸'}[m];}).join('、')+'已完成':'还没有点心上桌')+' · 重新打开页面会开始新一轮，保存的发现可单独回看。';
    var save=document.getElementById('explore-save');save.hidden=tab!=='difference';save.textContent=savedCurrent()?'已记下这一版发现':'记下这一版发现';save.disabled=savedCurrent()||(selected==='overview'&&!s.menu.length&&!s.cart.length&&!(s.paper&&s.paper.length));
    document.getElementById('explore-notebook').textContent='我的发现'+(state.saved.length+state.snapshots.length?' · '+(state.saved.length+state.snapshots.length):'');
  }
  function questionForm(){return '<div class="explore-questions"><label for="explore-question">你还想知道什么？</label><div class="explore-question-row"><input id="explore-question" maxlength="200" placeholder="例如：推车点心什么时候开始流行？"><button id="explore-find-question">查找知乎回答</button><button id="explore-keep-question">记下问题</button></div><p class="explore-muted">先找找知乎里的相关内容；没有满意的解答，也可以发布给茶客回答。</p><p id="explore-question-status" role="status" aria-live="polite"></p></div>';}
  function render(){
    copy.parentElement.scrollTop=0;
    if(!snapshot().available.includes(selected))selected=snapshot().available.includes(snapshot().version)?snapshot().version:'overview';
    renderSession();
    panel.querySelectorAll('[data-tab]').forEach(function(b){var on=b.dataset.tab===tab;b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1;});
    copy.setAttribute('aria-labelledby','explore-tab-'+tab);
    if(tab==='difference'){
      add('read',selected);
      copy.innerHTML='<div class="explore-differences" aria-label="选择一个差异">'+snapshot().available.map(function(id){return '<button data-difference="'+id+'" aria-pressed="'+(id===selected)+'">'+labels[id]+'</button>';}).join('')+'</div><h3>'+escape(currentFact(selected).title)+'</h3><p>'+escape(currentFact(selected).text)+'</p><p class="explore-muted">'+escape(currentFact(selected).scope)+'</p><button id="explore-source-detail">查看这条发现的依据</button>'+questionForm();
    } else if(tab==='background') {
      copy.innerHTML='<h3>把这次体验接到真实案例</h3><p>'+escape(currentFact('overview').text)+'</p><h4>真实案例：两种点法可以并存</h4><p>香港旅发局介绍美心皇宫时，同时提到平日的单点菜单与周末的推车点心。这说明一家店可以按不同时间安排供餐方式，不能简单理解成一种必然替代另一种。</p><p><a href="https://www.discoverhongkong.com/tc/place-to-go/travel.guide-maxim-s-palace.html" target="_blank" rel="noopener noreferrer">查看香港旅发局的店铺介绍</a> · 2026-12-01回查</p><h4>真实案例：餐车结构也与食物有关</h4><p>2024年名都酒楼的实地报道区分了浅水槽加热的蒸点车，以及带层架、透明围板的煎炸展示车。报道也记录了售点员边推车边介绍点心、茶客当面询问有什么点心的情景。推车既运送食物，也提供了当面看、当面问的机会。</p><p><a href="https://zolimacitymag.com/last-dim-sum-carts-metropol-restaurant/" target="_blank" rel="noopener noreferrer">查看Billy Potts的名都酒楼实访（2024）</a></p><p class="explore-muted">这里解释的是具体店铺的记录，不是所有茶楼的统一流程，也不能据此确定点心车的起源。当前3D动作和画面属于体验重建。</p>';
    } else if(tab==='sources') {
      copy.innerHTML='<h3>这条发现，依据在哪里？</h3><h4>场景中的两种操作</h4><p>菜单翻页、点单上桌、推车开盖及取笼来自本项目的交互重建。对照图是当前场景截图，不能作为历史证据。</p><h4>香港旅发局《美心皇宫》</h4><p>来源摘要：该页面在同一店铺介绍中，分别描述平日的单点菜单与周末的推车点心。</p><p class="explore-muted">范围：香港中环大会堂美心皇宫的店铺介绍。回查日期：2026年11月30日。支持一个并存案例，不支持起源、普及年代或全国性的变化结论。</p><p><a href="https://www.discoverhongkong.com/tc/place-to-go/travel.guide-maxim-s-palace.html" target="_blank" rel="noopener noreferrer">打开香港旅发局原文</a></p><h4>本轮阅读范围</h4><p>这里讨论具体店铺的供餐案例和本项目的操作差异，不能据此确定饮茶起源、所有地区的通用做法或必然的历史替代关系。餐车案例可在“解释与案例”中查看实访原文。</p>';
    } else {
      copy.innerHTML='<h3>带走一点发现</h3><p class="explore-muted">每条新发现保存当时的体验与文字；之后加单不会改写旧记录。旧版发现标为参考内容。桌上点心不随记录恢复。</p><ul class="explore-notes" id="explore-saved-list"></ul><h4>待查问题</h4><ul class="explore-notes" id="explore-question-list"></ul><h4>这一轮已完成</h4><p>你可以回看发现的依据，也可以返回茶楼，自由尝试其他点心。</p><button id="explore-export" aria-expanded="false">查看可复制记录</button><div id="explore-record-text" hidden><label for="explore-record">探索记录文本 · 可全选复制</label><textarea id="explore-record" readonly rows="10"></textarea></div>';
      var list=document.getElementById('explore-saved-list');
      if(!state.saved.length&&!state.snapshots.length)list.textContent='还没有保存发现。去“眼前差异”里，记下一条想带走的内容。';
      state.saved.forEach(function(id){var li=document.createElement('li'),b=document.createElement('button');b.textContent=(facts[id]||{title:labels[id]}).title+'（旧版参考）';b.onclick=function(){selected=id;tab='difference';render();};li.appendChild(b);var small=document.createElement('small');small.textContent='旧版保存内容，不作为本轮操作证据';li.appendChild(small);list.appendChild(li);});
      state.snapshots.forEach(function(v){var li=document.createElement('li'),details=document.createElement('details'),summary=document.createElement('summary');summary.textContent=v.title;details.appendChild(summary);[v.orders,v.text,v.scope].forEach(function(t){var p=document.createElement('p');p.textContent=t;details.appendChild(p);});li.appendChild(details);list.appendChild(li);});
      var questions=document.getElementById('explore-question-list');
      if(!state.questions.length)questions.textContent='还没有记下待查问题。';
      state.questions.forEach(function(q){var li=document.createElement('li');li.textContent=q;questions.appendChild(li);});
    }
    if(tab==='background'||tab==='sources'){var paper=document.createElement('section');paper.innerHTML='<h4>点心纸与点心卡</h4><p>先填写菜目份数，与取点后盖章记账，是不同的使用环节。</p><button data-paper-reading>阅读点心纸的故事与知乎原文</button>';copy.appendChild(paper);}
    persist();
    document.dispatchEvent(new CustomEvent('teahouse:notebook-render',{detail:{tab:tab}}));
  }
  function open(detail){
    previousFocus=document.activeElement;active=true;panel.hidden=false;
    ['hud','app-canvas','menu-panel','hotspot','order-experience','trolley-experience'].forEach(function(id){var el=document.getElementById(id);if(el)el.inert=true;});
    selected=snapshot().available.includes(snapshot().version)?snapshot().version:'overview';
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
    if(b.dataset.try){var mode=b.dataset.try;close();if(mode==='paper'){teahouse.switchStation('paper');TeaPaper.open();}else document.dispatchEvent(new CustomEvent('teahouse:explore-try',{detail:{mode:mode}}));}
    if(b.id==='explore-source-detail'){tab='sources';render();document.getElementById('explore-tab-sources').focus();}
    if(b.id==='explore-save')saveFact(selected);
    if(b.id==='explore-find-question'){TeaQuestions.open(document.getElementById('explore-question').value);}
    if(b.id==='explore-keep-question'){
      var input=document.getElementById('explore-question'),q=input.value.trim(),message=document.getElementById('explore-question-status');
      if(!q){message.textContent='先写下一个你想查的问题。';input.focus();return;}
      if(state.questions.indexOf(q)<0){state.questions.push(q);state.questions=state.questions.slice(-20);}persist();input.value='';message.textContent=storageOK?'已记为待查问题。可到“我的发现”回看。':'本次已记下，但浏览器未能持久保存。';
    }
    if(b.id==='explore-export'){
      var content='# 我的胡闹茶楼探索\n\n'+state.snapshots.map(function(v){return '## '+v.title+'\n'+v.orders+'\n'+v.text+'\n'+v.scope;}).concat(state.saved.map(function(id){var f=facts[id];return f?'## 旧版参考：'+f.title+'\n'+f.text+'\n'+f.scope:'';})).join('\n\n')+'\n\n## 来源\n香港旅发局《美心皇宫》\nhttps://www.discoverhongkong.com/tc/place-to-go/travel.guide-maxim-s-palace.html\n\n## 待查问题\n'+state.questions.map(function(q){return '- '+q;}).join('\n')+'\n\n以上为具体店铺记录与本项目操作的对照；场景画面是交互示意，个人待查问题可继续查找知乎或发布到茶楼问答。\n';
      var record=document.getElementById('explore-record'),container=document.getElementById('explore-record-text');
      container.hidden=!container.hidden;b.setAttribute('aria-expanded',String(!container.hidden));
      if(!container.hidden){record.value=content+(window.TeaDecorKnowledge?TeaDecorKnowledge.exportText():'');record.focus();record.select();}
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
  function keepQuestion(q){q=String(q).trim().slice(0,200);if(!q)return;if(!state.questions.includes(q))state.questions.push(q);state.questions=state.questions.slice(-20);persist();}
  function saveStory(story){var sid=snapshot().id;if(!state.snapshots.some(function(v){return v.session===sid&&v.fact==='overview'&&v.text===story.text;}))state.snapshots.push({session:sid,fact:'overview',title:story.title,text:story.text,scope:story.scope,orders:snapshot().lines.join(' ')});state.snapshots=state.snapshots.slice(-40);persist();}
  window.TeaExploration={saveFact:saveFact,saveStory:saveStory,keepQuestion:keepQuestion,fact:currentFact,get available(){return snapshot().available;},get storageOK(){return storageOK;},get state(){return JSON.parse(JSON.stringify(state));},get active(){return active;}};
  updateSummary();
})();
