/* A finite, live-camera prologue. No new models or automatic discoveries. */
(function(){
 'use strict';
 var active=true,ready=false,phase='cover',elapsed=0,restores=[],previousFocus=document.activeElement,dirty=true,coverElapsed=0,entryStart=null;
 var restartURL=new URL(location.href),directRestart=restartURL.searchParams.get('teaRestart')==='1';if(directRestart){restartURL.searchParams.delete('teaRestart');history.replaceState(null,'',restartURL.href);}
 var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
 var opening=document.createElement('section');opening.id='tea-opening';opening.setAttribute('aria-labelledby','opening-title');
 opening.innerHTML='<header class="opening-head"><span class="opening-seal" aria-hidden="true">茶</span><p class="opening-world">一盅两件 · 慢慢相见</p></header><div class="opening-copy"><h1 class="opening-title" id="opening-title"><span>胡闹</span><span>茶楼</span></h1><div class="opening-rule" aria-hidden="true"></div><p class="opening-line">换一张桌，换一种点法。</p><button id="opening-enter" disabled><span>正在开门</span><svg viewBox="0 0 30 16" aria-hidden="true"><path d="M1 8h26M21 2l6 6-6 6"/></svg></button><p class="opening-status" id="opening-status" role="status" aria-live="polite">正在备茶，请稍候…</p></div><footer class="opening-foot"><p><em>茶已备好，等你入席。</em></p><p class="opening-caption">翻菜单 · 看推车 · 逛茶楼</p></footer>';
 if(directRestart){opening.classList.add('restart-direct');opening.insertAdjacentHTML('beforeend','<p class="restart-status" role="status">正在开始新一轮…</p>');}
 document.body.appendChild(opening);document.body.classList.add('opening-active');
 // 引擎自带的 PLAYCANVAS 启动遮罩由 __loading__.js 在 app 的 start 事件里移除；
 // 若它没被移除（或被重复创建），会一直垫在开场界面下面露出引擎 logo。这里主动清掉，
 // 开场遮罩本身是全屏不透明层（就绪后才变透明露出茶楼），移除不会露出空白画布。
 function clearEngineSplash(){var list=document.querySelectorAll('#application-splash-wrapper');for(var i=0;i<list.length;i++)list[i].remove();}
 clearEngineSplash();
 setInterval(function(){if(document.getElementById('application-splash-wrapper'))clearEngineSplash();},400);
 ['teahouse-interface','app-canvas','visit-guide','free-toolbar','walk-controls','hud','menu-panel','explore-panel','decor-reading','dish-knowledge'].forEach(function(id){var e=document.getElementById(id);if(e){restores.push([e,e.inert]);e.inert=true;}});
 opening.insertAdjacentHTML('beforeend','<div class="opening-loading" hidden><div class="opening-letterbox opening-letterbox-top"></div><div class="opening-letterbox opening-letterbox-bottom"></div><div class="opening-loading-copy"><svg class="opening-steam" viewBox="0 0 80 64" aria-hidden="true"><path d="M23 40c-9-13 10-14 1-28M40 40c-9-13 10-14 1-28M57 40c-9-13 10-14 1-28"/><path class="steam-base" d="M13 52h54"/></svg><p id="opening-loading-title">正在备茶</p><p id="opening-loading-status" role="status" aria-live="polite">正在准备茶楼…</p></div><button id="opening-skip" disabled>跳过动画</button></div>');
 opening.insertAdjacentHTML('afterbegin','<div class="opening-cover-reveal" aria-hidden="true"></div>');
 opening.style.setProperty('--entry-duration','6.8s');
 var button=document.getElementById('opening-enter'),pose={x:2.0,y:1.60,z:1.83,yaw:13,pitch:-6.7};
 var loading=opening.querySelector('.opening-loading'),skip=document.getElementById('opening-skip');
 button.disabled=false;button.querySelector('span').textContent='入席饮茶';document.getElementById('opening-status').textContent='一盅两件，等你入席。';button.focus();
 function setCamera(ctx,p){ctx.camera.setPosition(p.x,p.y,p.z);ctx.camera.setEulerAngles(p.pitch,p.yaw,0);ctx.app.renderNextFrame=true;}
 function finish(){if(!ready)return;active=false;phase='done';opening.hidden=true;restores.forEach(function(r){r[0].inert=r[1];});document.body.classList.remove('opening-active');if(window.teahouse)teahouse.teleport(1.82,.65,0,-12);document.dispatchEvent(new CustomEvent('teahouse:opening-complete'));if(!(window.TeaRecordChoice&&TeaRecordChoice.active)){var next=document.getElementById('visit-free');if(next&&!next.disabled)next.focus();else if(previousFocus&&previousFocus.isConnected)previousFocus.focus();}}
 function enter(){if(phase!=='cover')return;button.disabled=true;entryStart=Object.assign({},pose);phase='loading';elapsed=0;loading.hidden=false;opening.classList.add('is-loading');if(ready&&reduced)finish();}
 button.onclick=enter;
 skip.onclick=finish;
 window.addEventListener('keydown',function(e){if(!active)return;if(e.key==='Escape'&&phase!=='cover'){e.preventDefault();finish();}if(e.key!=='Tab'&&e.key!=='Enter'&&e.key!==' '){e.stopImmediatePropagation();}},true);
 document.addEventListener('teahouse:decor-error',function(){document.getElementById('opening-status').textContent='茶楼暂时未能准备好，请刷新页面重试。';document.getElementById('opening-loading-title').textContent='暂时未能入席';document.getElementById('opening-loading-status').textContent='请重新加载茶楼后再试。';skip.disabled=false;skip.textContent='重新加载';skip.onclick=function(){location.reload();};});
 window.TeaOpening={get active(){return active;},get ready(){return ready;},get phase(){return phase;},get reducedMotion(){return reduced;},get elapsed(){return elapsed;},get coverElapsed(){return coverElapsed;},get entryDuration(){return 6.8;},get directRestart(){return directRestart;},frame:function(dt,ctx){
  if(!active)return;
  if(document.hidden){ctx.app.renderNextFrame=false;return;}
  if(!ready&&ctx.ready){ready=true;dirty=true;opening.classList.add('ready');skip.disabled=false;}
  if(directRestart){if(ready)finish();else ctx.app.renderNextFrame=true;return;}
  if(phase==='cover'){var previous=coverElapsed;if(ready){coverElapsed=reduced?3.4:Math.min(3.4,coverElapsed+dt);var q=coverElapsed/3.4,h=q*q*q*(q*(q*6-15)+10);pose={x:2.0-.06*h,y:1.60-.02*h,z:1.83-.10*h,yaw:13-h,pitch:-6.7-.3*h};}if(dirty||previous!==coverElapsed||!ready){setCamera(ctx,pose);dirty=false;}return;}
  if(!ready){setCamera(ctx,pose);return;}
  if(reduced){finish();return;}
  if(phase==='loading'){phase='entering';opening.classList.add('entering');document.getElementById('opening-loading-title').textContent='推门，入席。';document.getElementById('opening-loading-status').textContent='一席茶楼，慢慢探索。';skip.focus();}
  elapsed+=dt;var t=Math.min(1,elapsed/6.8),k=t*t*t*(t*(t*6-15)+10);pose={x:entryStart.x+(1.82-entryStart.x)*k,y:entryStart.y+(1.62-entryStart.y)*k,z:entryStart.z+(.65-entryStart.z)*k,yaw:entryStart.yaw*(1-k),pitch:entryStart.pitch+(-12-entryStart.pitch)*k};setCamera(ctx,pose);
  if(t>.90)opening.classList.add('loading-out');
  if(t>=1)finish();
 }};
})();
