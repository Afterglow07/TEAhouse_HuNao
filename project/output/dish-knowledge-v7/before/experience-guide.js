/* Curiosity is personal; observations are based on completed servings. */
(function(){
 'use strict';
 var params=new URLSearchParams(location.search),step=0,ready=false,busy=false,plan=null,feeling='',question=null,saved=false,searchQuestion='';
 var enabled=!params.has('free')&&!params.has('cart')&&!params.has('explore');
 var feelings=['看见实物后，想试点别的','还是更想吃原来那道','说不清，先慢慢吃'];
 var stories={
  people:{title:'菜名都写着，为什么还要问？',lead:'推车带来的，还有一问一答。',text:'在2024年名都酒楼的实访中，茶客会问车上有什么，售点员当面应答；有售点员还记得熟客爱吃什么。点心之外，一问一答也构成了这家店的体验。',scope:'Billy Potts，名都酒楼实访，2024-09-27。该店已于2025年停业；这里回看的是当时的记录。',url:'https://zolimacitymag.com/last-dim-sum-carts-metropol-restaurant/',source:'读这段真实的茶楼见闻',follow:'当面问一句，和看菜单作选择有什么不同？'},
  carts:{title:'为什么有的装笼，有的摆碟？',lead:'同样是推车，照顾食物的方式并不一样。',text:'名都酒楼的实访记录了热水保温的蒸点车，以及带层架、透明围板的展示车。车的结构与食物的保温、陈列有关。你刚才见到的两辆车，是本项目对这些差异的重建。',scope:'Billy Potts，2024年实访。支持这家店的餐车类型，不代表所有茶楼统一采用同样结构。',url:'https://zolimacitymag.com/last-dim-sum-carts-metropol-restaurant/',source:'看看实访里怎样描述餐车',follow:'保温与展示，会怎样影响我们看到和选择点心？'},
  coexist:{title:'有菜单了，推车就该退场吗？',lead:'真实茶楼里，它们也可以各有出场时间。',text:'香港旅发局介绍美心皇宫时，分别写到平日的单点菜单与周末的推车点心。同一家店可以按时间安排不同供餐方式，不能仅凭“菜单、推车”就排出新旧高下。',scope:'香港旅发局《美心皇宫》，2026-12-01回查。这是一个具体店铺的案例。',url:'https://www.discoverhongkong.com/tc/place-to-go/travel.guide-maxim-s-palace.html',source:'看看同一家店的两种安排',follow:'如果两种点法都保留，你会在什么情况下选哪一种？'}
 };
 function emit(name,detail){document.dispatchEvent(new CustomEvent(name,{detail:detail||{}}));}
 function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
 function food(i){return TEA_FOODS[i];}
 function photo(i){var u='assets/food-'+food(i).id+'.png';return '<img src="'+((window.TEA_ASSET_URLS||{})[u]||u)+'" alt="'+food(i).name+'" draggable="false">';}
 function snap(){return TeaExperience.snapshot;}
 function closeReading(){if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();}
 var panel=document.createElement('section');panel.id='visit-guide';panel.setAttribute('aria-label','胡闹茶楼的一顿早茶');
 panel.innerHTML='<div class="visit-wordmark">胡闹茶楼</div><nav id="visit-progress" aria-label="这一顿早茶"></nav><h1 id="visit-title"></h1><p id="visit-task"></p><div id="visit-content"></div><div id="visit-result" role="status" aria-live="polite"></div><div class="visit-actions"><button id="visit-next" disabled>正在备茶…</button><button id="visit-more" hidden>再点一份</button><button id="visit-free">随便逛逛</button></div>';
 document.body.prepend(panel);
 var title=panel.querySelector('#visit-title'),task=panel.querySelector('#visit-task'),content=panel.querySelector('#visit-content'),result=panel.querySelector('#visit-result'),next=panel.querySelector('#visit-next'),more=panel.querySelector('#visit-more');
 var resume=document.createElement('button');resume.id='visit-resume';resume.textContent='回到这顿早茶';resume.hidden=enabled;document.body.appendChild(resume);
 function summary(){var s=snap();return '入座前'+(plan===null?'没有预选':('想吃'+food(plan).short))+'；菜单点了'+(s.menu.map(function(o){return food(o.index).short;}).join('、')||'尚未上桌')+'；推车选了'+(s.cart.map(function(o){return food(o.index).short;}).join('、')||'尚未上桌')+'。';}
 function render(){
  var s=snap(),menuDone=s.menu.length>0,cartDone=s.cart.length>0;
  panel.hidden=!enabled;resume.hidden=enabled;document.body.classList.toggle('guided-visit',enabled);document.body.dataset.visitStep=String(step);
  panel.querySelector('#visit-progress').innerHTML=['入座','点一笼','等推车','看自己','听故事','带走'].map(function(n,i){return '<span '+(step===i?'aria-current="step"':'')+' class="'+(step>i?'visited':'')+'">'+n+'</span>';}).join('');
  next.disabled=!ready;more.hidden=true;more.disabled=busy;content.replaceChildren();result.replaceChildren();
  if(step===0){
   title.innerHTML='你本来只想<br>点一笼。';task.textContent='可推车经过时，你会不会改主意？先挑一道想吃的，进店看看。';
   content.innerHTML='<div class="visit-appetite" aria-label="先选一道想吃的">'+[0,2,7].map(function(i){return '<button data-plan="'+i+'" aria-pressed="'+(plan===i)+'">'+photo(i)+'<span>'+food(i).short+'</span></button>';}).join('')+'</div>';
   result.textContent=plan===null?'凭第一眼的胃口，先选一道。':'先记下：'+food(plan).short+'。等会儿看你实际点了什么。';next.disabled=!ready||plan===null;next.textContent=ready?'入座，看看会发生什么':'正在备茶…';
  }
  if(step===1){
   title.textContent=menuDone?(s.menu.length>1?'又添了一份。':'第一份到了。'):'先点你心里那一道。';
   task.textContent=menuDone?'推车还没来。你可以再加一份，也可以先等等看。':'翻开桌上的菜单，挑你真正想吃的。先前选的'+(plan===null?'点心':food(plan).short)+'只是心愿，点什么都由你。';
   if(menuDone){var last=s.menu[s.menu.length-1].index;content.innerHTML='<div class="visit-served">'+photo(last)+'<p>'+esc(food(last).name)+'<small>已送到你的桌上</small></p></div>';result.textContent='菜单已点 '+s.menu.length+' 份。已经上桌的会留下。';more.hidden=false;more.textContent='再翻翻菜单';}
   next.textContent=menuDone?'让推车过来看看':'翻开菜单';
  }
  if(step===2){
   title.textContent=cartDone?'这一份，也留下。':'这次，先让眼睛点菜。';task.textContent=cartDone?'刚才没打算点的，有没有出现在桌上？还想吃就继续，想聊聊就坐下来。':'等推车停稳，打开看看。可以挑原来的，也可以试另一道；下一辆车还有煎炸和烘焙点心。';
   result.textContent=cartDone?'推车已选 '+s.cart.length+' 份。要不要看看你这次怎么选？':'你入座前选了'+(plan===null?'一道想吃的点心':food(plan).short)+'。看看眼前这一车。';next.textContent=cartDone?'坐下来，看看这一桌':'继续看看车上的点心';more.hidden=!cartDone;more.textContent='还想再选一份';
  }
  if(busy&&(step===1||step===2)){next.disabled=true;next.textContent='点心正在上桌…';result.textContent='等这份送到，再慢慢决定。';}
  if(step===3){
   title.textContent='你改主意了吗？';task.textContent='这一桌记录了你点过什么，至于为什么，只有你知道。';
   content.innerHTML='<div class="visit-receipt"><div><span>入座前想吃</span><strong>'+(plan===null?'没有预选':food(plan).short)+'</strong></div><div><span>翻菜单点了</span><strong>'+esc(s.menu.map(function(o){return food(o.index).short;}).join('、'))+'</strong></div><div><span>推车旁选了</span><strong>'+esc(s.cart.map(function(o){return food(o.index).short;}).join('、'))+'</strong></div></div><div class="visit-feelings" aria-label="你自己的感受">'+feelings.map(function(t,i){return '<button data-feeling="'+i+'" aria-pressed="'+(feeling===t)+'">'+t+'</button>';}).join('')+'</div><button class="visit-text-button" id="visit-compare">想再对照一下两种点法？</button>';
   result.textContent=feeling?'你说：“'+feeling+'”。再看看真实茶楼里，选择之外还发生着什么。':'可以选一句贴近自己的，也可以直接听听茶楼的故事。';next.textContent='推车带来的，只有点心吗？';
  }
  if(step===4){
   title.textContent='推车带来的，只有点心吗？';task.textContent='挑一个刚才没想到的问题。';
   content.innerHTML='<div class="visit-questions" aria-label="选择想知道的问题">'+Object.keys(stories).map(function(id){return '<button data-story="'+id+'" aria-pressed="'+(question===id)+'">'+stories[id].title+'</button>';}).join('')+'</div>';
   if(question){var q=stories[question];content.insertAdjacentHTML('beforeend','<article class="visit-story"><h3>'+q.lead+'</h3><p>'+q.text+'</p><details><summary>这件事从哪里知道的？</summary><p>'+q.scope+'</p><a href="'+q.url+'" target="_blank" rel="noopener noreferrer">'+q.source+' ↗</a></details><p class="visit-follow">下次吃早茶，不妨留意：'+q.follow+'</p><button class="visit-text-button" id="visit-keep-question">把这个问题也记下来</button><p id="visit-question-status" role="status"></p></article>');}
   next.disabled=!question;next.textContent='带走这一桌的故事';
  }
  if(step===5){
   title.textContent='这次，多带走一个问题。';task.textContent=question?stories[question].lead:'一顿早茶，可以从一个小问题继续聊。';
   content.innerHTML='<div class="visit-takeaway"><p>'+esc(summary())+'</p>'+(feeling?'<p>你自己的感受：'+esc(feeling)+'。</p>':'')+(question?'<h3>'+stories[question].title+'</h3><p>'+stories[question].text+'</p>':'')+'</div><label class="visit-own-question" for="visit-question">你还想追问什么？</label><div class="visit-question-row"><input id="visit-question" maxlength="200" placeholder="把刚刚冒出来的问题留下"><button id="visit-save-question">记下</button></div><p id="visit-question-status" role="status"></p><p class="visit-search-note">带着问题去知乎找找真实经历和不同看法。</p><a class="visit-search" href="https://www.zhihu.com/search?type=content&q='+encodeURIComponent(searchQuestion||(question?stories[question].follow:'早茶 推车 点心'))+'" target="_blank" rel="noopener noreferrer">带着这个问题去知乎 ↗</a>';
   result.textContent=saved?(TeaExploration.storageOK?'这一桌的故事已保存在“我的发现”。':'这次已记下；浏览器未能持久保存。'):'';next.textContent='回看我的发现';more.hidden=false;more.textContent='再去茶楼坐坐';
  }
 }
 function setStep(n){step=n;closeReading();render();panel.scrollTop=0;title.tabIndex=-1;title.focus();emit('teahouse:guide-step',{step:step});}
 function saveStory(){var q=stories[question];if(!q)return;TeaExploration.saveStory({title:'这一桌：'+q.title,text:summary()+(feeling?' 我的感受：'+feeling+'。':'')+' '+q.text,scope:q.scope+' '+q.url});saved=true;}
 next.onclick=function(){
  if(busy)return;
  if(step===0){if(plan===null)return;setStep(1);emit('teahouse:explore-try',{mode:'menu'});return;}
  if(step===1){if(!snap().menu.length){emit('teahouse:explore-try',{mode:'menu'});return;}setStep(2);document.getElementById('order-compare').click();return;}
  if(step===2){if(!snap().cart.length){emit('teahouse:trolley');return;}document.getElementById('trolley-return').click();setStep(3);return;}
  if(step===3){setStep(4);return;}
  if(step===4){if(!question)return;saveStory();setStep(5);return;}
  if(step===5){enabled=false;render();emit('teahouse:explore-request',{tab:'notebook'});}
 };
 more.onclick=function(){if(busy)return;if(step===1){document.getElementById('order-more').click();}else if(step===2){if(teahouse.foodState.trolleyActive)document.getElementById('trolley-another').click();else emit('teahouse:trolley');}else if(step===5){enabled=false;render();}};
 panel.querySelector('#visit-free').onclick=function(){enabled=false;closeReading();render();};
 resume.onclick=function(){enabled=true;closeReading();render();};
 panel.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
  if(b.dataset.plan!==undefined){plan=Number(b.dataset.plan);render();panel.querySelector('[data-plan="'+plan+'"]').focus();}
  if(b.dataset.feeling!==undefined){feeling=feelings[Number(b.dataset.feeling)];render();panel.querySelector('[data-feeling="'+b.dataset.feeling+'"]').focus();}
  if(b.dataset.story){question=b.dataset.story;render();panel.querySelector('[data-story="'+question+'"]').focus();}
  if(b.id==='visit-compare'){panel.hidden=true;emit('teahouse:explore-request',{tab:'difference'});}
  if(b.id==='visit-keep-question'||b.id==='visit-save-question'){
   var value=b.id==='visit-keep-question'?stories[question].follow:panel.querySelector('#visit-question').value.trim(),status=panel.querySelector('#visit-question-status');
   if(!value){status.textContent='先写下你想知道的。';panel.querySelector('#visit-question').focus();return;}
   TeaExploration.keepQuestion(value);status.textContent=TeaExploration.storageOK?'记下了，去“我的发现”还能找到。':'本次已记下；浏览器未能持久保存。';if(b.id==='visit-save-question'){searchQuestion=value;panel.querySelector('#visit-question').value='';var search=panel.querySelector('.visit-search');search.href='https://www.zhihu.com/search?type=content&q='+encodeURIComponent(value);search.textContent='去知乎找找：'+value;}
  }
 });
 panel.addEventListener('keydown',function(e){if(e.target.matches('input,textarea,select'))e.stopPropagation();});
 document.addEventListener('teahouse:ready',function(){ready=true;render();if(enabled&&step===0)requestAnimationFrame(function(){if(window.teahouse&&step===0)teahouse.teleport(-.82,1.83,-20,-12);});});
 document.addEventListener('teahouse:dish-served',function(){busy=false;if(enabled)render();});
 document.addEventListener('teahouse:serving-start',function(){busy=true;if(enabled)render();});
 document.addEventListener('teahouse:serving-cancelled',function(){busy=false;if(enabled)render();});
 document.addEventListener('teahouse:explore-close',function(){if(enabled)render();});
 window.TeaVisit={get state(){var s=snap();return {enabled:enabled,step:step,menuCount:s.menu.length,cartCount:s.cart.length,busy:busy,menuDone:!!s.menu.length,cartDone:!!s.cart.length,plan:plan,feeling:feeling,question:question,saved:saved};}};
 render();
})();
