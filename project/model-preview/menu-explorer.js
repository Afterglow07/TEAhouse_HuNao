// First interaction slice. All pictured slips are interface sketches, not historical evidence.
export function createMenuExplorer({T,stage,camera,controls}) {
  if(!document.body.hasAttribute('data-explore'))return null;
  const marker=document.createElement('button');
  marker.id='menu-marker';marker.className='menu-marker';marker.textContent='点心单 · 点开看看';stage.append(marker);
  const dialog=document.createElement('dialog');dialog.id='menu-dialog';
  dialog.setAttribute('aria-labelledby','menu-title');
  dialog.innerHTML=`<div class="menu-head"><div><p class="eyebrow">胡闹茶楼 / 菜单</p><h2 id="menu-title">一张单，怎样记下一桌点心？</h2></div><button id="menu-close" autofocus>返回茶楼</button></div>
  <p class="prototype-note">交互小样 · 以下两张单据为示意，正式对照对象和解释待资料核实。</p>
  <div class="menu-columns"><section aria-label="点单方式对照"><div class="compare-labels"><span>示意 A · 纸上记单</span><span>示意 B · 屏上记单</span></div>
  <div class="menu-compare" id="menu-compare">
    <div class="slip paper"><p class="slip-brand">胡闹茶楼</p><h3>点 心 单</h3><p class="slip-caption">桌号 08　茶客 2 位</p><div class="slip-row"><span>虾饺</span><span>一笼</span></div><div class="slip-row"><span>烧卖</span><span>一笼</span></div><button class="difference" id="menu-difference" aria-expanded="false" aria-controls="menu-explanation">印记？</button><p class="slip-foot">纸上留下了什么？点一下印记。</p></div>
    <div class="slip screen"><p class="slip-brand">胡闹茶楼</p><h3>本桌已选</h3><p class="slip-caption">桌号 08　茶客 2 位</p><div class="slip-row"><span>虾饺</span><span>× 1</span></div><div class="slip-row"><span>烧卖</span><span>× 1</span></div><p class="screen-record">已选 2 笼</p><p class="slip-foot">同一桌点心，换了一种记录方式。</p></div>
    <span class="compare-line" aria-hidden="true"></span>
  </div><label class="slider-label" for="menu-slider">左右拖动，比较两张单据 <output id="menu-ratio">50%</output></label><input id="menu-slider" type="range" min="0" max="100" value="50" aria-label="显示纸单的比例"><p class="compare-tip">拖到右边，露出纸单上的印记，再点它。</p></section>
  <section class="menu-reading"><p class="eyebrow">从一个细节开始</p><h3>你注意到那枚印记了吗？</h3><p>移动分界线，看看同一桌点心如何留在两种单据上。</p>
  <div id="menu-explanation" hidden><h3>这枚印记在记录什么？</h3><p>这里将解释印记与点单、计价或结账的关系。实际用途必须对应具体店铺、时期及材料；目前的印记只用来测试点击反馈。</p><details><summary>查看依据与核实状态</summary><p>尚未接入核实后的来源。等待 rwn 提供：对照场景、实物参考、印记用途、原文链接与操作步骤。</p><p>不将纸单和屏单直接解释为所有茶楼共同经历的历史演变。</p></details><button id="menu-complete">记下这个疑问，返回茶楼</button><p id="menu-saved" role="status"></p></div>
  <div class="menu-question"><h3>继续问一句</h3><p>先试试现有的实时问答，答案和来源会在下方显示。</p><form id="menu-ask"><label for="menu-query">想了解什么？</label><input id="menu-query" maxlength="200" value="广东早茶的点心单上为什么有印章？" required><button id="menu-ask-submit">问 AI</button></form><p id="menu-ask-status" role="status"></p><div id="menu-answer"></div></div></section></div>`;
  document.body.append(dialog);
  const $=id=>document.getElementById(id);
  let restoreControls=true,controller=null;
  const anchor=new T.Vector3(-.6,.75,.65),point=new T.Vector3();
  function open(){restoreControls=controls.enabled;controls.enabled=false;dialog.showModal();}
  marker.onclick=open;
  $('open-menu').onclick=open;
  $('menu-close').onclick=()=>dialog.close();
  dialog.addEventListener('close',()=>{controls.enabled=restoreControls;controller?.abort();marker.focus();});
  const slider=$('menu-slider');
  slider.addEventListener('input',()=>{$('menu-compare').style.setProperty('--split',slider.value+'%');$('menu-ratio').value=slider.value+'%';});
  const comparison=$('menu-compare');let dragPointer=null;
  function slideAt(x){const rect=comparison.getBoundingClientRect();slider.value=Math.round(Math.max(0,Math.min(1,(x-rect.left)/rect.width))*100);slider.dispatchEvent(new Event('input'));}
  comparison.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;dragPointer=e.pointerId;comparison.setPointerCapture(e.pointerId);slideAt(e.clientX);});
  comparison.addEventListener('pointermove',e=>{if(e.pointerId===dragPointer)slideAt(e.clientX);});
  comparison.addEventListener('pointerup',()=>{dragPointer=null;});
  comparison.addEventListener('pointercancel',()=>{dragPointer=null;});
  $('menu-difference').onclick=()=>{$('menu-explanation').hidden=false;$('menu-difference').setAttribute('aria-expanded','true');};
  $('menu-complete').onclick=()=>{let saved=false;try{localStorage.setItem('teahouse-menu-question','这枚印记在记录什么？');saved=true;}catch{}$('explore-state').textContent=saved?'已记下：印记在记录什么？':'已发现：印记在记录什么？';dialog.close();};
  try{if(localStorage.getItem('teahouse-menu-question'))$('explore-state').textContent='已记下：印记在记录什么？';}catch{}
  $('menu-ask').onsubmit=async e=>{
    e.preventDefault();controller?.abort();controller=new AbortController();const current=controller;
    const submit=$('menu-ask-submit'),status=$('menu-ask-status'),answer=$('menu-answer');
    submit.disabled=true;status.textContent='正在查找资料，可能需要半分钟…';answer.replaceChildren();
    const timer=setTimeout(()=>current.abort(),35000);
    try{
      const res=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:$('menu-query').value.trim()}),signal:current.signal});
      const data=await res.json();if(!res.ok||!data.ok)throw new Error(data.error||'暂时无法回答');
      const p=document.createElement('p');p.textContent=data.answer||'未取得综合答案，可查看下面的检索来源。';answer.append(p);
      for(const source of [...(data.zhihu||[]),...(data.web||[])]){try{const url=new URL(source.url);if(!['https:','http:'].includes(url.protocol))continue;const a=document.createElement('a');a.href=url.href;a.target='_blank';a.rel='noopener noreferrer';a.textContent=source.title;answer.append(a);}catch{}}
      status.textContent='AI 实时检索结果 · 请核对原文。这不是已审核的物件内容。';
    }catch(err){status.textContent=current.signal.aborted?'查询已结束，可重新尝试。':err.message+'。你仍可拖动对照、查看说明。';}
    finally{clearTimeout(timer);submit.disabled=false;}
  };
  return {update(){point.copy(anchor).project(camera);const shown=point.z>-1&&point.z<1&&Math.abs(point.x)<.92&&Math.abs(point.y)<.85;marker.hidden=!shown;marker.style.left=(point.x+1)*stage.clientWidth/2+'px';marker.style.top=(1-point.y)*stage.clientHeight/2+'px';}};
}
