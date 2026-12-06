// 每条追问都对应一条可核对的知乎原文（接口摘要），来源各不相同。
// 用真实回答去接住问题；答主说到哪里就停在哪里，不把个人经历扩成普遍结论。
const rhythm='https://www.zhihu.com/question/54779319/answer/2055340641928975336';
const family='https://www.zhihu.com/question/274578101/answer/413975544';
const earlyRise='https://www.zhihu.com/question/274578101/answer/413318623';
const needTime='https://www.zhihu.com/question/54779319/answer/3151955195';
const nightOrigin='https://www.zhihu.com/question/25362257/answer/3626921893';
const climate='https://www.zhihu.com/question/54779319/answer/3111170829';
const teaTime='https://www.zhihu.com/question/54779319/answer/3150223869';
const preMade='https://www.zhihu.com/question/54779319/answer/3156232994';
const stories={
 morning:{title:'一早陪家人，再陪朋友喝一轮。',text:'有位知乎答主回忆，自己有时六点多起来陪家人饮茶，十点多又转场和朋友喝一轮。同一个上午，饮茶串起了两种相聚。',context:'一位答主对过去饮茶生活的回忆。',excerpt:'以前很多时候是早上6点多起来陪完家里人喝十点多的时候又转场再跟朋友喝一轮的',url:rhythm,questions:[
  {label:'年轻人也会这么早起吗？',title:'也有人说，那是上班日不可能的事。',text:'另一位答主写得直接：年轻人想睡懒觉，不太愿意去，叫家里打包回去；除非约了亲戚长辈、逢年过节或生日，才爬起来陪家人，而且那是休息日，上班日不可能。同样是陪家人，休息日和上班日是两回事。',url:earlyRise},
  {label:'为什么有人天没亮就来？',title:'一天里，茶客其实换了几拨。',text:'一位答主回忆，茶楼一般五六点就开门，到七点左右多是中老年人，先小聚聊家长里短、再去买菜；七点到十一点是一般人来果腹，十一点往后酒楼饭店就开始转午市。看似一早的茶，不同时段装着不同的安排。',url:teaTime}]},
 noon:{title:'早茶吃着吃着，午饭也解决了。',text:'另一位知乎答主写到，自家九、十点才到茶楼，边吃边冲茶、聊天，一直坐到十二点，连午饭一起吃了。',context:'答主对自己家庭饮茶习惯的描述。',excerpt:'9点多10点才到茶楼，洗好碗筷，粥肠粉糯米鸡蒸排骨虾饺必点，边吃边冲茶边聊到12点，把中午饭都吃了再回家！',url:family,questions:[
  {label:'一坐一上午，图什么？',title:'图的是闲，也是一份人情。',text:'一位答主把常去饮茶的人归为两点：一是闲，二是钱。他说喝早茶是休闲不是饱腹，主打人情往来，一坐两三小时走不开；工作日要拿出完整一上午去喝茶，其实是件奢侈的事。',url:needTime},
  {label:'茶点还是以前的味道吗？',title:'有位答主说，很多已经是预制的了。',text:'一位自述广东本地的答主认为，2010年前还有手工现做的点心，现在除了粥、炒粉炒面、肠粉，其余基本是冷冻加热的预制菜。这是他个人的看法，不代表所有茶楼。',url:preMade}]},
 night:{title:'你想开的夜茶，有人还记得。',text:'有位知乎答主回忆，以前的宵夜茶档很热闹，甚至要抢位置；他也提到，自己记忆里的宵夜档后来已经停开多年。',context:'这是一段过去夜茶的回忆，不是当前店铺的营业信息。',excerpt:'宵夜档就精彩了，各种年轻段的都有，还要抢位置 现在基本上全天都是中老年人档，宵夜档已经不开好多年了',url:rhythm,questions:[
  {label:'夜茶是从什么时候有的？',title:'有答主说，它比早茶出现得晚。',text:'一位答主在讨论里特意把夜茶单拎出来，认为它是八十年代后才兴起的新习俗；早茶则被他追溯到广州十三行时期的商贸需要。这是他的一家之言，别处还有不同说法。',url:nightOrigin},
  {label:'为什么广东人从早喝到晚？',title:'有答主把它归因到天气。',text:'一位答主解释，岭南一年大半时间炎热，白天太热，人就挑早晚凉快的时候吃饭，这被他看作广东早茶和宵夜都发达的原因。这是从气候角度给出的一种解释，不是唯一的答案。',url:climate}]}
};
const $=id=>document.getElementById(id);
export function showDiscovery(time){
 const s=stories[time];if(!s)return;
 $('discovery-title').textContent=s.title;$('discovery-text').textContent=s.text;$('source-context').textContent=s.context;$('source-excerpt').textContent=s.excerpt;$('source-link').href=s.url;
 $('source-details').open=false;$('followup-result').hidden=true;
 $('followup-options').replaceChildren(...s.questions.map(q=>{const b=document.createElement('button');b.type='button';b.textContent=q.label;b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls','followup-result');b.onclick=()=>{for(const other of $('followup-options').children)other.setAttribute('aria-expanded',String(other===b));$('followup-title').textContent=q.title;$('followup-text').textContent=q.text;$('followup-link').href=q.url;$('followup-result').hidden=false;};return b;}));
 $('close-followup').onclick=()=>{const active=$('followup-options').querySelector('[aria-expanded="true"]');$('followup-result').hidden=true;active?.setAttribute('aria-expanded','false');active?.focus();};
}
