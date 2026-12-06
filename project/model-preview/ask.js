// 右侧预览面板可能用 file:// 或自带静态服务打开本页，相对路径 /api/ask 到不了后端，
// 所以固定指向本机后端地址。将来部署成在线链接时，再改回相对路径 /api/ask。
const API='http://127.0.0.1:5181/api/ask';

const $=id=>document.getElementById(id);
const form=$('ask-form'),input=$('ask-input'),submit=$('ask-submit');
const statusEl=$('ask-status'),result=$('ask-result');
const answerEl=$('ask-answer'),zhihuEl=$('ask-zhihu'),webEl=$('ask-web');

function sourceList(list,items){
  list.replaceChildren();
  if(!items.length){const li=document.createElement('li');li.className='ask-empty';li.textContent='这次没有找到这一类来源。';list.append(li);return;}
  for(const it of items){
    const li=document.createElement('li');
    const a=document.createElement('a');
    a.href=it.url;a.target='_blank';a.rel='noopener noreferrer';
    a.textContent=it.title+(it.author?' · '+it.author:'');
    const p=document.createElement('p');p.className='ask-excerpt';p.textContent=it.excerpt;
    li.append(a,p);list.append(li);
  }
}

function setStatus(text,isError){
  statusEl.textContent=text;statusEl.hidden=!text;
  statusEl.classList.toggle('ask-error',!!isError);
}

form.addEventListener('submit',async event=>{
  event.preventDefault();
  const query=input.value.trim();
  if(!query){setStatus('先写下一个你想问的问题。',true);input.focus();return;}
  result.hidden=true;
  submit.disabled=true;setStatus('正在去知乎和全网找答案，请稍等几秒…',false);
  try{
    const response=await fetch(API,{
      method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query})
    });
    const data=await response.json();
    if(!response.ok||!data.ok)throw new Error(data.error||'搜索失败，请稍后再试。');
    answerEl.textContent=data.answer||'这次直答没有给出综合答案，下面这些原文可以自己看。';
    sourceList(zhihuEl,data.zhihu);
    sourceList(webEl,data.web);
    result.hidden=false;
    setStatus('',false);
  }catch(err){
    result.hidden=true;setStatus(err.message||'搜索失败，请稍后再试。',true);
  }finally{
    submit.disabled=false;
  }
});
