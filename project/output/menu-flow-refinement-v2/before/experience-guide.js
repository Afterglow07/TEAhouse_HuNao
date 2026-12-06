/* One complete first visit. Progress follows real interactions, not page visits. */
(function(){
 'use strict';
 var params=new URLSearchParams(location.search),step=0,ready=false,menuDone=false,cartDone=false,observed=null,enabled=!params.has('free')&&!params.has('cart')&&!params.has('explore');
 var names=['菜单点单','推车选点','对比差异','解释与出处','我的收获'];
 var panel=document.createElement('section');panel.id='visit-guide';panel.setAttribute('aria-label','这一轮茶楼体验');
 panel.innerHTML='<nav id="visit-progress" aria-label="体验进度"></nav><h2 id="visit-title"></h2><p id="visit-task"></p><div id="visit-result" role="status" aria-live="polite"></div><div class="visit-actions"><button id="visit-next" disabled>正在准备茶楼…</button><button id="visit-free">自由探索</button></div>';
 document.body.appendChild(panel);
 var title=panel.querySelector('#visit-title'),task=panel.querySelector('#visit-task'),result=panel.querySelector('#visit-result'),next=panel.querySelector('#visit-next');
 function event(name,detail){document.dispatchEvent(new CustomEvent(name,{detail:detail||{}}));}
 function closeReading(){if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();}
 function render(){
  panel.hidden=!enabled;document.body.classList.toggle('guided-visit',enabled);document.body.dataset.visitStep=String(step);
  panel.querySelector('#visit-progress').innerHTML=names.map(function(n,i){var current=step===i+1;return '<span '+(current?'aria-current="step"':'')+' class="'+(step>i+1?'visited':'')+'">'+(i+1)+' '+n+'</span>';}).join('');
  next.disabled=!ready;result.replaceChildren();
  if(step===0){title.textContent='同样吃点心，两种点法有什么不同？';task.textContent='先从菜单点一份，再到推车取一份。把感受放在一起比较，最后带走一条有出处的发现。';next.textContent=ready?'开始：从菜单点一份':'正在准备茶楼…';}
  if(step===1){title.textContent='先从菜单点一份';task.textContent='看名称和图片，选一道点心并确认，等它送到桌上。留意：你在什么时候决定吃什么？';result.textContent=menuDone?'菜单点单完成：点心已经上桌。接下来换一种点法。':'完成条件：一份点心实际送到桌上。';next.textContent=menuDone?'下一步：看推车选一份':'打开菜单，继续点单';}
  if(step===2){title.textContent='再从推车取一份';task.textContent='等车停稳，开盖或查看展示架，选一份端到桌上。留意：这次你先看见了什么？';result.textContent=cartDone?'推车取点完成：两种点法都亲手试过了。':'完成条件：从车上取走一份并放到桌上。';next.textContent=cartDone?'下一步：把两种点法放在一起看':'回到推车，继续选点';}
  if(step===3){title.textContent='你注意到了哪个差异？';task.textContent='拖动图片对照，再在“先看见什么 / 怎样上桌”中选一项，看看它是否符合刚才的感受。';result.textContent=observed?'已选择：'+(observed==='choice'?'先看见什么':'怎样上桌'):'先选一项你注意到的差异。';next.textContent='下一步：看看真实茶楼的例子';next.disabled=!observed;}
  if(step===4){title.textContent='把感受和真实资料接起来';task.textContent='刚才比较的是本项目的操作。下面用具体茶楼的资料解释供餐安排，留意哪些是体验，哪些有外部出处。';next.textContent='保存这一轮发现';}
  if(step===5){title.textContent='这一轮，你带走了什么？';task.textContent='两种点法已体验，差异已比较，解释和出处已看过。';
   var ul=document.createElement('ul');['做过：菜单点单一次、推车取点一次。','发现：'+(observed==='arrival'?'菜单确认后送餐；推车上的同一份点心直接移到桌上。':'菜单先展示名称和图片；推车先展示眼前的点心。'),'理解：具体店铺可以安排不同点法，不能据此推断所有茶楼都经历同一种替代过程。'].forEach(function(t){var li=document.createElement('li');li.textContent=t;ul.appendChild(li);});result.appendChild(ul);
   var saved=document.createElement('p');saved.textContent=window.TeaExploration&&TeaExploration.storageOK?'发现已保存到“我的发现”，刷新后可以回看。':'发现已留在本次体验中；浏览器未能持久保存。';result.appendChild(saved);next.textContent='回看发现与出处';
  }
 }
 function setStep(n){next.onclick=advance;step=n;render();next.focus();event('teahouse:guide-step',{step:step});}
 next.onclick=function(){
  if(step===0){setStep(1);event('teahouse:explore-try',{mode:'menu'});return;}
  if(step===1){if(!menuDone){event('teahouse:explore-try',{mode:'menu'});return;}setStep(2);document.getElementById('order-compare').click();return;}
  if(step===2){if(!cartDone){event('teahouse:trolley');return;}setStep(3);event('teahouse:explore-request',{tab:'difference'});return;}
  if(step===3){if(!TeaExploration.active)event('teahouse:explore-request');document.getElementById('explore-tab-background').click();setStep(4);return;}
  if(step===4){TeaExploration.saveFact(observed||'choice');TeaExploration.saveFact('coexist');closeReading();setStep(5);return;}
  if(step===5){enabled=false;render();resume.hidden=false;event('teahouse:explore-request',{tab:'notebook'});}
 };
 panel.querySelector('#visit-free').onclick=function(){enabled=false;closeReading();render();resume.hidden=false;};
 var resume=document.createElement('button');resume.id='visit-resume';resume.textContent='继续这一轮体验';resume.hidden=enabled;document.body.appendChild(resume);
 resume.onclick=function(){enabled=true;resume.hidden=true;render();if(step===3||step===4){event('teahouse:explore-request');if(step===4)document.getElementById('explore-tab-background').click();}};
 document.addEventListener('teahouse:ready',function(){ready=true;render();});
 document.addEventListener('teahouse:dish-served',function(e){if(step===1&&e.detail.mode==='menu')menuDone=true;if(step===2&&e.detail.mode==='trolley')cartDone=true;if(enabled)render();});
 document.getElementById('explore-panel').addEventListener('click',function(e){var b=e.target.closest('[data-difference]');if(enabled&&step===3&&b&&['choice','arrival'].indexOf(b.dataset.difference)>=0){observed=b.dataset.difference;render();}});
 document.addEventListener('teahouse:explore-close',function(){if(!enabled||step<3||step>4)return;next.disabled=false;next.textContent='继续'+(step===3?'对比':'阅读解释');next.onclick=function(){event('teahouse:explore-request');if(step===4)document.getElementById('explore-tab-background').click();next.onclick=advance;render();};});
 var advance=next.onclick;
 new ResizeObserver(function(){document.documentElement.style.setProperty('--visit-header-end',Math.ceil(panel.getBoundingClientRect().bottom)+'px');}).observe(panel);
 window.TeaVisit={get state(){return {enabled:enabled,step:step,menuDone:menuDone,cartDone:cartDone,observed:observed};}};
 render();
})();
