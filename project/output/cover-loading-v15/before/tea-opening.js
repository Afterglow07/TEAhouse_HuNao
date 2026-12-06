/* A finite, live-camera prologue. No new models or automatic discoveries. */
(function(){
 'use strict';
 var active=true,ready=false,leaving=false,elapsed=0,entryTime=0,restores=[],previousFocus=document.activeElement;
 var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
 var opening=document.createElement('section');opening.id='tea-opening';opening.setAttribute('aria-labelledby','opening-title');
 opening.innerHTML='<header class="opening-head"><span class="opening-seal" aria-hidden="true">茶</span><p class="opening-world">一盅两件 · 慢慢相见</p></header><div class="opening-copy"><h1 class="opening-title" id="opening-title"><span>胡闹</span><span>茶楼</span></h1><div class="opening-rule" aria-hidden="true"></div><p class="opening-line">换一张桌，换一种点法。</p><button id="opening-enter" disabled><span>正在开门</span><svg viewBox="0 0 30 16" aria-hidden="true"><path d="M1 8h26M21 2l6 6-6 6"/></svg></button><p class="opening-status" id="opening-status" role="status" aria-live="polite">正在备茶，请稍候…</p></div><footer class="opening-foot"><p><em>茶已备好，等你入席。</em></p><p class="opening-caption">翻菜单 · 看推车 · 逛茶楼</p></footer>';
 document.body.appendChild(opening);document.body.classList.add('opening-active');
 ['teahouse-interface','app-canvas','visit-guide','free-toolbar','walk-controls','hud','menu-panel','explore-panel','decor-reading','dish-knowledge'].forEach(function(id){var e=document.getElementById(id);if(e){restores.push([e,e.inert]);e.inert=true;}});
 var button=document.getElementById('opening-enter'),pose={x:1.94,y:1.58,z:1.73,yaw:12,pitch:-7},entryStart=null;
 function setCamera(ctx,p){ctx.camera.setPosition(p.x,p.y,p.z);ctx.camera.setEulerAngles(p.pitch,p.yaw,0);ctx.app.renderNextFrame=true;}
 function finish(){active=false;leaving=false;opening.hidden=true;restores.forEach(function(r){r[0].inert=r[1];});document.body.classList.remove('opening-active');if(window.teahouse)teahouse.teleport(1.82,1.60,0,-12);document.dispatchEvent(new CustomEvent('teahouse:opening-complete'));if(!(window.TeaRecordChoice&&TeaRecordChoice.active)){var next=document.getElementById('visit-free');if(next&&!next.disabled)next.focus();else if(previousFocus&&previousFocus.isConnected)previousFocus.focus();}}
 function enter(){if(!ready||leaving)return;button.disabled=true;leaving=true;entryTime=0;entryStart=Object.assign({},pose);opening.classList.add('leaving');if(reduced)finish();}
 button.onclick=enter;
 window.addEventListener('keydown',function(e){if(!active)return;if(e.key==='Escape'){e.preventDefault();enter();}if(e.key!=='Tab'&&e.key!=='Enter'&&e.key!==' '){e.stopImmediatePropagation();}},true);
 document.addEventListener('teahouse:decor-error',function(){document.getElementById('opening-status').textContent='茶楼暂时未能准备好，请刷新页面重试。';});
 window.TeaOpening={get active(){return active;},get ready(){return ready;},get reducedMotion(){return reduced;},get elapsed(){return elapsed;},frame:function(dt,ctx){
  if(!active)return;
  if(!ready&&ctx.ready){ready=true;opening.classList.add('ready');button.disabled=false;button.querySelector('span').textContent='入席饮茶';document.getElementById('opening-status').textContent='随时入席，慢慢探索。';button.focus();}
  if(leaving){entryTime+=dt;var t=Math.min(1,entryTime/.90),k=t*t*(3-2*t);pose={x:entryStart.x+(1.82-entryStart.x)*k,y:entryStart.y+(1.62-entryStart.y)*k,z:entryStart.z+(1.60-entryStart.z)*k,yaw:entryStart.yaw*(1-k),pitch:entryStart.pitch+(-12-entryStart.pitch)*k};setCamera(ctx,pose);if(t>=1)finish();return;}
  if(ready&&!document.hidden){var old=elapsed;elapsed=reduced?12:Math.min(12,elapsed+dt);var progress=elapsed/12,s=progress*progress*(3-2*progress);pose={x:1.94-.22*s,y:1.58+.045*s,z:1.73-.92*s,yaw:12-5*s,pitch:-7-2*s};if(old!==elapsed||!ctx.ready)setCamera(ctx,pose);}
  else setCamera(ctx,pose);
 }};
})();
