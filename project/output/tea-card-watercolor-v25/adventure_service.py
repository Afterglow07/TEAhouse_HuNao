"""AI-written reflection bounded by completed orders and current-round reading IDs."""
from pathlib import Path
import json,re,time,os,threading,hashlib
from urllib.request import Request,urlopen
import question_service as qs
O=Path(__file__).resolve().parent
catalog=(O/'src/food-catalog.js').read_text(encoding='utf-8').split('window.TEA_CARTS')[0]
FOODS={m[0]:m[1] for m in re.findall(r"id:'([^']+)',name:'([^']+)'",catalog)}
def js_object(name):
 s=(O/'src'/name).read_text(encoding='utf-8');return json.JSONDecoder().raw_decode(s[s.index('{'):])[0]
DECOR=js_object('decor-content.js');DISH=js_object('food-knowledge-data.js')
TOPICS=dict(DECOR)
TOPICS['paper-order']={'name':'点心纸','question':'填写份数的纸单，与盖章记账的点心卡有什么不同？','sources':[{'title':'为什么早茶出了粤港就没感觉了？ · 三匠厨房','url':'https://zhuanlan.zhihu.com/p/21399727'},{'title':'关于广东传统早茶与点心卡的亲历回答','url':'https://www.zhihu.com/question/2023420406791422348/answer/2025117917784601662'}]}
for key,d in DISH.items():TOPICS['dish-'+key]={'name':FOODS[key],'question':d['hook'],'sources':d['sources']}
METHODS={'menu':'翻页菜单','trolley':'推车取餐','paper':'点心纸'}
COOK={key:('烘焙点心' if key=='egg-tart' else '香煎点心' if key=='turnip-cake' else '煎炸点心' if key in ['spring-roll','ham-sui-gok','taro-puff','sesame-ball'] else '蒸点') for key in FOODS}
CACHE={};TIMES={};LOCK=threading.Lock();SLOT=threading.BoundedSemaphore(1)
def make_card(d):
 orders=d.get('orders',[]);read=d.get('read',[])
 if not isinstance(orders,list) or len(orders)>60 or not isinstance(read,list) or len(read)>80:raise ValueError()
 counts={};methods=[]
 for o in orders:
  if not isinstance(o,dict) or o.get('id') not in FOODS or o.get('mode') not in METHODS:raise ValueError()
  ident=o['id'];counts[ident]=counts.get(ident,0)+1
  if o['mode'] not in methods:methods.append(o['mode'])
 if any(not isinstance(x,str) or x not in TOPICS for x in read):raise ValueError()
 read=list(dict.fromkeys(read));cooking={}
 for key,count in counts.items():cooking[COOK[key]]=cooking.get(COOK[key],0)+count
 candidates=[]
 for key in counts:
  if 'dish-'+key not in read:candidates.append(('dish-'+key,'这一轮点过'+FOODS[key]+'，还可以看看它背后的故事。'))
 preferred=['teacup','window','gate','tablets'] if 'teapot' in read else ['window','tablets','teapot','teacup','screen']
 architectural=[(key,'这一轮还没展开'+TOPICS[key]['name']+'，可以把视线从点心移到茶楼陈设。') for key in preferred if key not in read and key in TOPICS]
 chosen=(candidates[:1]+architectural[:1]) if candidates else architectural[:2]
 for pair in candidates+architectural+[(k,'还可以沿这件物件的来源继续读。') for k in TOPICS if k not in read]:
  if len(chosen)>=2:break
  if not any(k==pair[0] for k,_ in chosen):chosen.append(pair)
 recommendations=[]
 for key,reason in chosen:
  t=TOPICS[key];sources=[s for s in t.get('sources',[]) if s.get('url','').startswith('https://') and 'zhihu.com/' in s['url']][:2]
  if sources:recommendations.append({'id':key,'name':t['name'],'question':t.get('question','继续读一点茶楼知识'),'reason':reason,'sources':[{'title':x['title'],'url':x['url'],'author':x.get('author','')} for x in sources]})
 return {'title':'这一桌，还有新的发现','orders':[{'id':k,'name':FOODS[k],'count':v,'cooking':COOK[k]} for k,v in counts.items()],'methods':[METHODS[k] for k in methods],'read':[{'id':k,'name':TOPICS[k]['name']} for k in read],'cooking':cooking,'recommendations':recommendations,'reflection':'这张卡只记录这一轮已经上桌的点心和实际展开的知识。可以从下面的两条线索继续探索。','generated':False}
def post(h):
 from urllib.parse import urlsplit
 if urlsplit(h.path).path!='/api/teahouse-adventure':return False
 try:d=qs.parse_payload(h);card=make_card(d)
 except Exception:qs.reply(h,400,{'error':'这一轮的记录格式无效，请重新打开饮茶卡。'});return True
 if not card['orders'] and not card['read']:qs.reply(h,200,dict(card,empty=True));return True
 key=hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False).encode()).hexdigest();now=time.time();who=qs.client(h)
 with LOCK:
  if key in CACHE and now-CACHE[key][0]<600:qs.reply(h,200,CACHE[key][1]);return True
  times=[t for t in TIMES.get(who,[]) if now-t<60]
  if len(times)>=2 or not SLOT.acquire(False):qs.reply(h,200,dict(card,note='AI正在整理别的饮茶卡，先看看这份按记录整理的回顾。'));return True
  TIMES[who]=times+[now]
 try:
  evidence={k:card[k] for k in ['orders','methods','read','cooking']}
  prompt='为胡闹茶楼写一张今日饮茶风味与知识冒险卡。只用以下本轮真实记录，不添加未发生的点单、阅读或数量。不推断性格、年龄、性别、长期偏好或动机，不使用“某某派”人格标签；不把选择推断成已吃完。蛋挞是烘焙，萝卜糕是香煎，不能都说成油炸。不要新增历史知识，不生成链接。写一小段友善、具体、带探索邀请的回顾，80到140汉字。只输出JSON对象：{"title":"18字以内的卡片标题","reflection":"回顾正文"}。记录：'+json.dumps(evidence,ensure_ascii=False)
  secret=os.environ.get('ZHIHU_ACCESS_SECRET','').strip()
  if secret:
   body=json.dumps({'model':'zhida-fast-1p5','messages':[{'role':'user','content':prompt}],'stream':False},ensure_ascii=False).encode()
   req=Request('https://developer.zhihu.com/v1/chat/completions',data=body,headers={'Authorization':'Bearer '+secret,'X-Request-Timestamp':str(int(now)),'Content-Type':'application/json'})
   with urlopen(req,timeout=35) as r:raw=json.load(r)
  else:raw=qs.run_cli(['answer','--query',prompt],35)
  text=str(raw['choices'][0]['message']['content']);start=text.find('{');end=text.rfind('}');parsed=json.loads(text[start:end+1]);title=parsed['title'];reflection=parsed['reflection']
  if not isinstance(title,str) or not isinstance(reflection,str) or not 1<=len(title)<=30 or not 20<=len(reflection)<=350:raise ValueError()
  if re.search('性格|人格|即时满足|冲动型|你是.*派|https?://|<[^>]+>',title+reflection):raise ValueError()
  card.update(title=title,reflection=reflection,generated=True)
  with LOCK:
   if len(CACHE)>63:CACHE.pop(next(iter(CACHE)))
   CACHE[key]=(now,card)
 except Exception:card['note']='AI这次没能完成，先保留这份按本轮记录整理的回顾。'
 finally:SLOT.release()
 qs.reply(h,200,card);return True
