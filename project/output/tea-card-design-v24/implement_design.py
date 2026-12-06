from pathlib import Path
O=Path(__file__).resolve().parent;S=O/'src'
p=O/'build_native.py';s=p.read_text(encoding='utf-8').replace('"questions.js","adventure-card.js"','"questions.js","tea-card-poster.js","adventure-card.js"');p.write_text(s,encoding='utf-8')
p=S/'index.html';s=p.read_text(encoding='utf-8').replace('<script src="adventure-card.js','<script src="tea-card-poster.js"></script>\n<script src="adventure-card.js');p.write_text(s,encoding='utf-8')
p=S/'adventure-card.js';s=p.read_text(encoding='utf-8');s=s.replace("renderedKey='',savedKey='';","renderedKey='',savedKey='',poster=null,posterURL='',posterKey='',posterJob=0,stamp='';")
start=s.index("dialog.innerHTML='");end=s.index("';document.body.appendChild(dialog);",start)
markup='''<header><div><h2 id="adventure-title">今日饮茶卡</h2><p>把这一桌的风味与发现，留成一张卡。</p></div><button id="adventure-close">回到茶楼</button></header><div class="adventure-body"><p id="adventure-status" role="status" aria-live="polite"></p><div class="adventure-actions"><button id="adventure-download" hidden disabled>下载图片 · PNG</button><button id="adventure-save" hidden>保存到我的发现</button><button id="adventure-generate">生成我的饮茶卡</button></div><figure id="adventure-poster" hidden><img id="adventure-poster-image" alt="今日饮茶纪念卡，文字版与来源位于下方"><figcaption>预览与下载为同一张高清图片，长内容会完整保留。</figcaption></figure><details id="adventure-reading"><summary>文字版、知乎来源与继续探索</summary><article id="adventure-content"></article><button id="adventure-copy" hidden>查看可复制的卡片</button></details><textarea id="adventure-export" readonly rows="9" hidden aria-label="饮茶卡文字"></textarea><p id="adventure-save-status" role="status" aria-live="polite"></p></div>'''
s=s[:start]+"dialog.innerHTML='"+markup+s[end:]
tag=' function render(){'
helper=''' async function refreshPoster(){
  var button=dialog.querySelector('#adventure-download'),figure=dialog.querySelector('#adventure-poster');
  if(!card||(!card.orders.length&&!card.read.length)){button.hidden=true;figure.hidden=true;dialog.querySelector('#adventure-reading').open=true;return;}
  button.hidden=false;var key=JSON.stringify(card)+stamp;
  if(poster&&key===posterKey){figure.hidden=false;button.disabled=busy;return;}
  var job=++posterJob;button.disabled=true;
  try{var result=await TeaCardPoster.create(card,stamp);if(job!==posterJob)return;if(posterURL)URL.revokeObjectURL(posterURL);poster=result;posterKey=key;posterURL=URL.createObjectURL(result.blob);dialog.querySelector('#adventure-poster-image').src=posterURL;figure.hidden=false;button.disabled=busy;}catch(e){if(job===posterJob){dialog.querySelector('#adventure-save-status').textContent='图片暂时没能生成，文字仍可查看。请重新生成后再试。';button.disabled=true;}}
 }
'''
assert tag in s;s=s.replace(tag,helper+tag)
s=s.replace("dialog.querySelector('#adventure-copy').hidden=false;}","dialog.querySelector('#adventure-copy').hidden=false;refreshPoster();}")
s=s.replace("var p=payload(),key=JSON.stringify(p),status=", "stamp=new Intl.DateTimeFormat('zh-CN',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());var p=payload(),key=JSON.stringify(p),status=")
s=s.replace("new Date().toLocaleDateString('zh-CN')", "stamp")
s=s.replace("dialog.querySelector('#adventure-save').disabled=true;button.disabled=true;", "dialog.querySelector('#adventure-save').disabled=true;dialog.querySelector('#adventure-download').disabled=true;button.disabled=true;")
s=s.replace("dialog.querySelector('#adventure-save').disabled=false;button.disabled=false;", "dialog.querySelector('#adventure-save').disabled=false;dialog.querySelector('#adventure-download').disabled=!poster||posterKey!==JSON.stringify(card)+stamp;button.disabled=false;")
s=s.replace(" dialog.querySelector('#adventure-close').onclick=", " dialog.querySelector('#adventure-download').onclick=function(){if(!poster||busy)return;var a=document.createElement('a');a.href=posterURL;a.download='胡闹茶楼-饮茶卡-'+stamp.replaceAll('/','-')+'.png';document.body.appendChild(a);a.click();a.remove();dialog.querySelector('#adventure-save-status').textContent='已发起PNG下载。手机上也可以长按卡片预览保存。';};\n dialog.querySelector('#adventure-close').onclick=")
s=s.replace("get card(){return card;}", "get card(){return card;},get poster(){return poster?{width:poster.width,height:poster.height,logicalHeight:poster.logicalHeight,maxContentY:poster.maxContentY,bytes:poster.blob.size}:null;}")
p.write_text(s,encoding='utf-8')
print('PNG poster preview and download integrated')
