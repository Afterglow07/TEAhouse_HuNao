from pathlib import Path
O=Path(__file__).resolve().parent;p=O/'src/questions.js';s=p.read_text(encoding='utf-8')
s=s.replace('<button id="question-search">查找知乎回答</button><button id="question-keep">','<button id="question-search">查找知乎回答</button><button id="question-leave">留给茶客回答</button><button id="question-keep">')
s=s.replace("scope=newScope||'house';boardScope=", "if(newScope&&newScope!==scope)postId=null;scope=newScope||'house';boardScope=")
tag=" dialog.querySelector('#question-keep').onclick="
addition=" dialog.querySelector('#question-leave').onclick=function(){if(!input.value.trim()){dialog.querySelector('#question-publish-status').textContent='先写下你想留下的问题。';input.focus();return;}dialog.querySelector('#question-publish-form').scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});dialog.querySelector('#question-name').focus({preventScroll:true});};\n"
assert tag in s;s=s.replace(tag,addition+tag)
s=s.replace("async function loadList(older){var status=", "async function loadList(older){if(replying)return;var status=")
s=s.replace("async function loadThread(id,older){var status=", "async function loadThread(id,older){if(replying&&id!==selected)return;var status=")
p.write_text(s,encoding='utf-8')
print('leave-question shortcut added beside search')
