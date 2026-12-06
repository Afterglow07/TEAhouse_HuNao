/* One complete first visit. Progress follows real interactions, not page visits. */
(function(){
 'use strict';
 var params=new URLSearchParams(location.search),step=0,ready=false,busy=false,menuCount=0,cartCount=0,menuDone=false,cartDone=false,observed=null,enabled=!params.has('free')&&!params.has('cart')&&!params.has('explore');
 var names=['菜单点单','推车选点','对比差异','解释与出处','我的收获'];
 var panel=document.createElement('section');panel.id='visit-guide';panel.setAttribute('aria-label','这一轮茶楼体验');
 panel.innerHTML='<nav id="visit-progress" aria-label="体验进度"></nav><h2 id="visit-title"></h2><p id="visit-task"></p><div id="visit-result" role="status" aria-live="polite"></div><div class="visit-actions"><button id="visit-next" disabled>正在准备茶楼…</button><button id="visit-more" hidden>继续点单</button><button id="visit-free">自由探索</button></div>';
 document.body.appendChild(panel);
 var title=panel.querySelector('#visit-title'),task=panel.querySelector('#visit-task'),result=panel.querySelector('#visit-result'),next=panel.querySelector('#visit-next'),more=panel.querySelector('#visit-more');
 function event(name,detail){document.dispatchEvent(new CustomEvent(name,{detail:detail||{}}));}
 function closeReading(){if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();}
 function render(){
  panel.hidden=!enabled;document.body.classList.toggle('guided-visit',enabled);document.body.dataset.visitStep=String(step);
  panel.querySelector('#visit-progress').innerHTML=names.map(function(n,i){var current=step===i+1;return '<span '+(current?'aria-current="step"':'')+' class="'+(step>i+1?'visited':'')+'">'+(i+1)+' '+n+'</span>';}).join('');
  next.disabled=!ready;more.hidden=true;more.disabled=busy;result.replaceChildren();
  if(step===0){title.textContent='同样吃点心，两种点法有什么不同？';task.textContent='先试菜单点单，再试推车选点。每个环节都可以继续点单，准备好后再进入对比，最后带走一条有出处的发现。';next.textContent=ready?'开始：从菜单点一份':'正在准备茶楼…';}
  if(step===1){title.textContent='先试试菜单点单';task.textContent='看名称和图片，选点心并确认。至少上桌一份后，你可以继续点单，也可以换成推车选点。';result.textContent=menuDone?'本环节已上桌 '+menuCount+' 份。由你决定继续点单，还是进入下一步。':'先让至少一份点心实际送到桌上。';next.textContent=menuDone?'进入下一步：推车选点':'打开菜单，开始点单';more.hidden=!menuDone;more.textContent='继续菜单点单';}
  if(step===2){title.textContent='再试试推车选点';task.textContent='等车停稳，看看点心，选一份端到桌上。你可以继续选其他点心或换车，准备好后再进入对比。';result.textContent=cartDone?'本环节已上桌 '+cartCount+' 份。可以继续选点，也可以进入对比。':'先从车上取至少一份点心并放到桌上。';next.textContent=cartDone?'进入下一步：对比两种点法':'回到推车，继续选点';more.hidden=!cartDone;more.textContent='继续从车上选点';}
  if(busy&&(step===1||step===2)){next.disabled=true;next.textContent='正在上菜，请稍等…';result.textContent='这份点心正在送到桌上，送达后再决定继续或进入下一步。';}
  if(step===3){title.textContent='你注意到了哪个差异？';task.textContent='这里根据你本轮的点单记录提供观察角度。选一项，看看它是否符合刚才的感受。';result.textContent=observed?'已选择：'+TeaExploration.fact(observed).title:'先选一项你注意到的差异。';next.textContent='下一步：看看真实茶楼的例子';next.disabled=!observed;}
  if(step===4){title.textContent='把感受和真实资料接起来';task.textContent='刚才比较的是本项目的操作。下面用具体茶楼的资料解释供餐安排，留意哪些是体验，哪些有外部出处。';next.textContent='保存这一轮发现';}
  if(step===5){title.textContent='这一轮，你带走了什么？';task.textContent=TeaExperience.snapshot.title+'。这是按本轮实际点单生成的回顾。';
   var ul=document.createElement('ul');TeaExperience.snapshot.lines.concat(['观察：'+TeaExploration.fact(observed||'overview').text,'可继续想想：'+TeaExperience.snapshot.missing]).forEach(function(t){var li=document.createElement('li');li.textContent=t;ul.appendChild(li);});result.appendChild(ul);
   var saved=document.createElement('p');saved.textContent=window.TeaExploration&&TeaExploration.storageOK?'发现已保存到“我的发现”，刷新后可以回看。':'发现已留在本次体验中；浏览器未能持久保存。';result.appendChild(saved);next.textContent='回看发现与出处';
  }
  if(!busy&&(step===1||step===2||step===5)&&window.TeaDishKnowledge)TeaDishKnowledge.renderEntry(result);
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
 more.onclick=function(){if(busy)return;if(step===1){document.getElementById('order-more').click();if(!document.body.classList.contains('menu-held'))event('teahouse:explore-try',{mode:'menu'});}else if(step===2){if(window.teahouse&&teahouse.foodState.trolleyActive)document.getElementById('trolley-another').click();else event('teahouse:trolley');}};
 panel.querySelector('#visit-free').onclick=function(){enabled=false;closeReading();render();resume.hidden=false;};
 var resume=document.createElement('button');resume.id='visit-resume';resume.textContent='继续这一轮体验';resume.hidden=enabled;document.body.appendChild(resume);
 resume.onclick=function(){enabled=true;resume.hidden=true;render();if(step===3||step===4){event('teahouse:explore-request');if(step===4)document.getElementById('explore-tab-background').click();}};
 document.addEventListener('teahouse:ready',function(){ready=true;render();});
 document.addEventListener('teahouse:dish-served',function(e){busy=false;if(step===1&&e.detail.mode==='menu'){menuDone=true;menuCount++;}if(step===2&&e.detail.mode==='trolley'){cartDone=true;cartCount++;}if(enabled)render();});
 document.addEventListener('teahouse:serving-start',function(){busy=true;if(enabled)render();});
 document.addEventListener('teahouse:serving-cancelled',function(){busy=false;if(enabled)render();});
 document.getElementById('explore-panel').addEventListener('click',function(e){var b=e.target.closest('[data-difference]');if(enabled&&step===3&&b&&TeaExperience.snapshot.available.indexOf(b.dataset.difference)>=0&&b.dataset.difference!=='coexist'){observed=b.dataset.difference;render();}});
 document.addEventListener('teahouse:explore-close',function(){if(!enabled||step<3||step>4)return;next.disabled=false;next.textContent='继续'+(step===3?'对比':'阅读解释');next.onclick=function(){event('teahouse:explore-request');if(step===4)document.getElementById('explore-tab-background').click();next.onclick=advance;render();};});
 var advance=next.onclick;
 new ResizeObserver(function(){document.documentElement.style.setProperty('--visit-header-end',Math.ceil(panel.getBoundingClientRect().bottom)+'px');}).observe(panel);
 window.TeaVisit={get state(){return {enabled:enabled,step:step,menuCount:menuCount,cartCount:cartCount,busy:busy,menuDone:menuDone,cartDone:cartDone,observed:observed};}};
 render();
})();
