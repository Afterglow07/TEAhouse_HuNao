/* Keep or clear this experience's records; other browser data is untouched. */
(function(){
 'use strict';
 var KEYS=['teahouse.decor-discoveries.v1','teahouse.menu-exploration.v1','teahouse.dish-reading.v1'];
 var VISIT_KEY='teahouse.visited.v1';
 var dialog=document.createElement('dialog'),fromEntry=false,confirming=false,previousFocus=null;
 dialog.id='record-choice';dialog.setAttribute('aria-labelledby','record-choice-title');
 document.body.appendChild(dialog);
 var style=document.createElement('style');style.textContent='#record-choice{box-sizing:border-box;width:min(480px,calc(100% - 32px));max-height:calc(100dvh - 32px);overflow:auto;margin:auto;border:1px solid #a69b7d;border-radius:4px;padding:28px;background:#f3ead5;color:#26362d;box-shadow:0 20px 64px #18271e55;font:16px/1.8 "Microsoft YaHei",sans-serif}#record-choice::backdrop{background:#16251bcc}#record-choice h2{font:27px/1.5 SimSun,serif;margin:0 0 12px}#record-choice p{margin:0 0 20px}#record-choice .record-actions{display:flex;flex-direction:column;gap:10px}#record-choice button,#records-reset{min-height:46px;border:1px solid #66745d;border-radius:3px;padding:10px 14px;background:#f3ead5;color:#244e36;font:inherit;cursor:pointer}#record-choice .record-primary{background:#28573d;color:#fffbee}#record-choice :focus-visible,#records-reset:focus-visible{outline:3px solid #9c632c;outline-offset:3px}#records-error{color:#873d27;margin:14px 0 0!important}body.records-prompt #knowledge-markers{display:none!important}#records-manage{margin-top:24px;padding-top:18px;border-top:1px solid #b3ae96}';document.head.appendChild(style);
 function hasRecords(){try{return KEYS.some(function(k){var d=JSON.parse(localStorage.getItem(k)||'null');if(Array.isArray(d))return d.length>0;return d&&['saved','questions','snapshots'].some(function(f){return Array.isArray(d[f])&&d[f].length>0;});});}catch(e){return false;}}
 // 'experienced' is written automatically on any order and 'read' on merely rendering the
 // explore panel, so neither means the visitor saved anything. Counting them made a
 // first-time visitor who only played once get "welcome back" on the next open.
 function hasVisited(){try{return localStorage.getItem(VISIT_KEY)==='1';}catch(e){return false;}}
 function markVisited(){try{localStorage.setItem(VISIT_KEY,'1');}catch(e){}}
 function render(){
  dialog.innerHTML='<h2 id="record-choice-title">'+(confirming?'清空记录，重新开始？':'欢迎回到胡闹茶楼')+'</h2><p>'+(confirming?'将删除此前保存的发现、点心阅读记录和待查问题。清空后无法恢复；已发布的社区留言仍会保留。':'本机浏览器保存着你上次的发现和阅读记录。选择保留并回看，或直接清空重新开始。')+'</p><div class="record-actions">'+(confirming?'<button id="records-cancel" class="record-primary">取消，保留记录</button><button id="records-confirm">确认清空并开始</button>':'<button id="records-continue" class="record-primary">保留记录，回看上次发现</button><button id="records-new">清空记录，重新开始</button>')+'</div><p id="records-error" role="alert" hidden></p>';
  if(confirming){dialog.querySelector('#records-cancel').onclick=function(){if(fromEntry){confirming=false;render();}else close();};dialog.querySelector('#records-confirm').onclick=clearAndRestart;}
  else{dialog.querySelector('#records-continue').onclick=keepAndReview;dialog.querySelector('#records-new').onclick=function(){confirming=true;render();};}
  dialog.querySelector('.record-primary').focus();
 }
 function open(entry){if(dialog.open)return;previousFocus=document.activeElement;fromEntry=entry;confirming=!entry;render();dialog.showModal();document.body.classList.add('records-prompt');document.dispatchEvent(new CustomEvent('teahouse:records-open'));dialog.querySelector('.record-primary').focus();}
 function close(){dialog.close();document.body.classList.remove('records-prompt');document.dispatchEvent(new CustomEvent('teahouse:records-close'));if(previousFocus&&previousFocus.isConnected)previousFocus.focus();}
 function keepAndReview(){
  close();
  document.dispatchEvent(new CustomEvent('teahouse:explore-open',{detail:{tab:'notebook'}}));
 }
 function clearAndRestart(){
  var backup=[];try{KEYS.forEach(function(k){backup.push([k,localStorage.getItem(k)]);});KEYS.forEach(function(k){localStorage.removeItem(k);});}
  catch(e){backup.forEach(function(p){try{if(p[1]!==null)localStorage.setItem(p[0],p[1]);}catch(ignored){}});var error=dialog.querySelector('#records-error');error.hidden=false;error.textContent='未能清空记录，请检查浏览器的存储设置后再试。';return;}
  var next=new URL(location.href);next.searchParams.set('teaRestart','1');location.replace(next.href);
 }
 dialog.addEventListener('cancel',function(e){e.preventDefault();if(confirming&&fromEntry){confirming=false;render();}else close();});
 window.addEventListener('keydown',function(e){if(!dialog.open)return;if(e.key==='Escape'){e.preventDefault();if(confirming&&fromEntry){confirming=false;render();}else close();}e.stopImmediatePropagation();},true);
 document.addEventListener('teahouse:notebook-render',function(e){if(e.detail.tab!=='notebook')return;var section=document.createElement('section');section.id='records-manage';section.innerHTML='<h4>重新开始体验</h4><p>清空已保存的发现和阅读记录，重新探索茶楼。</p><button id="records-reset">清空记录，重新开始</button>';section.querySelector('button').onclick=function(){open(false);};document.getElementById('explore-copy').appendChild(section);});
 window.TeaRecordChoice={get active(){return dialog.open;},hasRecords:hasRecords};
 // Entry prompt only for a browser that already finished an opening before AND holds
 // something the visitor actually saved or read. A genuine first visit never sees it.
 function entryChoice(){var seen=hasVisited();markVisited();if(seen&&hasRecords())open(true);}
 document.addEventListener('teahouse:opening-complete',entryChoice);
 setTimeout(function(){if(!window.TeaOpening||!TeaOpening.active)entryChoice();},0);
})();
