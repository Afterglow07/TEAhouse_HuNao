from pathlib import Path
import re,json
O=Path(__file__).resolve().parent;S=O/'src'
p=O/'build_native.py';s=p.read_text(encoding='utf-8').replace('"paper-stories.css"]','"paper-stories.css","questions.css"]').replace('"paper-order.js","viewer.js"]','"paper-order.js","questions.js","viewer.js"]');p.write_text(s,encoding='utf-8')
p=S/'index.html';s=p.read_text(encoding='utf-8');s=s.replace('</head>','<link rel="stylesheet" href="questions.css">\n</head>');s=s.replace('<script src="viewer.js','<script src="questions.js"></script>\n<script src="viewer.js');p.write_text(s,encoding='utf-8')
p=S/'menu-exploration.js';s=p.read_text(encoding='utf-8');start=s.index('  function questionForm()');end=s.index('\n',start)
s=s[:start]+'''  function questionForm(){return '<div class="explore-questions"><label for="explore-question">你还想知道什么？</label><div class="explore-question-row"><input id="explore-question" maxlength="200" placeholder="例如：推车点心什么时候开始流行？"><button id="explore-find-question">查找知乎回答</button><button id="explore-keep-question">记下问题</button></div><p class="explore-muted">先找找知乎里的相关内容；没有满意的解答，也可以发布给茶客回答。</p><p id="explore-question-status" role="status" aria-live="polite"></p></div>';}
'''.rstrip()+s[end:]
s=s.replace("    if(b.id==='explore-keep-question'){","    if(b.id==='explore-find-question'){TeaQuestions.open(document.getElementById('explore-question').value);}\n    if(b.id==='explore-keep-question'){")
s=s.replace('问题仅保存为待查。','个人待查问题可继续查找知乎或发布到茶楼问答。');p.write_text(s,encoding='utf-8')
p=S/'decor-exploration.js';s=p.read_text(encoding='utf-8');needle="  if(window.TeaCommunity)TeaCommunity.mount"
s=s.replace(needle,"  var ask=document.createElement('button');ask.className='questions-entry';ask.textContent='就这个物件提问';ask.onclick=function(){TeaQuestions.open('',id.indexOf('dish-')===0?id.slice(5):'decor:'+id);};document.getElementById('decor-reading-body').appendChild(ask);\n"+needle);p.write_text(s,encoding='utf-8')
p=S/'viewer.js';s=p.read_text(encoding='utf-8');tag="  document.addEventListener('teahouse:decor-open'"
pos=s.index(tag);s=s[:pos]+"  document.addEventListener('teahouse:questions-open',function(){keys={};drag=null;exploring=true;requestRender();});\n  document.addEventListener('teahouse:questions-close',function(){keys={};drag=null;exploring=!!((window.TeaExploration&&TeaExploration.active)||(window.TeaDecorKnowledge&&TeaDecorKnowledge.active)||(window.TeaDishKnowledge&&TeaDishKnowledge.active));requestRender();});\n"+s[pos:];p.write_text(s,encoding='utf-8')
p=S/'decor-assets.js';s=p.read_text(encoding='utf-8');s=s.replace("add('gate',1.80,0,2.15,180)","add('gate',-.34,0,2.12,180)");s=s.replace("add('screen',4.22,0,-5.80,0)","add('screen',3.26,0,1.92,0)");s=s.replace("{name:'decor-screen',minX:3.82,maxX:4.62,minZ:-5.95,maxZ:-5.65}","{name:'decor-screen',minX:2.86,maxX:3.66,minZ:1.77,maxZ:2.07}")
s=s.replace("if(item.id==='chair')item.anchor.y", "if(item.id==='cabinet'){item.anchor.set(1.73,.56,-6.00);}if(item.id==='chair')item.anchor.y")
p.write_text(s,encoding='utf-8')
print('question flow, cabinet anchor and new entry placements applied')
