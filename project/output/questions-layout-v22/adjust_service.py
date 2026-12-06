from pathlib import Path
O=Path(__file__).resolve().parent;p=O/'question_service.py';s=p.read_text(encoding='utf-8')
s=s.replace('a bounded, server-side Zhihu search bridge','a bounded, server-side Zhihu search bridge').replace('AI_SLOT','SEARCH_SLOT').replace('AI_CACHE','SEARCH_CACHE').replace('AI_TIMES','SEARCH_TIMES').replace('AI检索服务尚未配置','知乎搜索服务尚未配置').replace('AI暂时未返回有效结果','搜索暂时未返回有效结果')
start=s.index('def ai(');end=s.index('def post(',start)
code='''def search(h,d):
 text=d.get('text','')
 if not isinstance(text,str) or not 1<=len(text.strip())<=200:raise ValueError('问题请填写1到200字。')
 text=text.strip();who=client(h);key=hashlib.sha256(text.encode()).hexdigest();now=time.time()
 with LOCK:
  cached=SEARCH_CACHE.get(key)
  if cached and now-cached[0]<300:return reply(h,200,dict(cached[1],cached=True))
  recent=[t for t in SEARCH_TIMES.get(who,[]) if now-t<60]
  if len(recent)>=3:return reply(h,429,{'error':'刚刚查了几次，请稍等一分钟再试；也可以把问题发布给茶客。'})
  if not SEARCH_SLOT.acquire(blocking=False):return reply(h,429,{'error':'正在查另一位茶客的问题，请稍后重试。'})
  SEARCH_TIMES[who]=recent+[now]
 try:
  secret=os.environ.get('ZHIHU_ACCESS_SECRET','').strip()
  if secret:
   from urllib.request import Request,urlopen
   from urllib.parse import urlencode
   url='https://developer.zhihu.com/api/v1/content/zhihu_search?'+urlencode({'Query':text,'Count':5})
   req=Request(url,headers={'Authorization':'Bearer '+secret,'X-Request-Timestamp':str(int(now)),'Content-Type':'application/json'})
   with urlopen(req,timeout=20) as r:raw=json.loads(r.read())
  else:raw=run_cli(['search','zhihu','--query',text,'--count','5'],20)
  if raw.get('Code',0)!=0:raise RuntimeError('知乎搜索暂时不可用。')
  items=[]
  for row in raw.get('Data',{}).get('Items',[])[:5]:
   u=urlsplit(str(row.get('Url','')))
   if u.scheme!='https' or not (u.hostname=='zhihu.com' or (u.hostname or '').endswith('.zhihu.com')):continue
   content=str(row.get('ContentText','')).strip();excerpt=(' '.join(content.split()[:24]) if len(content.split())>1 else content[:48])
   items.append({'title':str(row.get('Title','知乎内容'))[:200],'url':u._replace(query='',fragment='').geturl(),'author':str(row.get('AuthorName',''))[:80],'kind':str(row.get('ContentType','')),'excerpt':excerpt+('…' if len(content)>len(excerpt) else '')})
  data={'items':items,'query':text,'cached':False}
  with LOCK:
   if len(SEARCH_CACHE)>=64:SEARCH_CACHE.pop(next(iter(SEARCH_CACHE)))
   SEARCH_CACHE[key]=(now,data)
  return reply(h,200,data)
 except Exception:return reply(h,503,{'error':'这次没能连接知乎搜索，问题仍保留。可以重试，或发布给其他茶客回答。'})
 finally:SEARCH_SLOT.release()
'''
s=s[:start]+code+s[end:];s=s.replace('/api/teahouse-answer','/api/teahouse-search').replace("ai(h,d)","search(h,d)")
p.write_text(s,encoding='utf-8')
p=O/'community_server.py';s=p.read_text(encoding='utf-8');s=s.replace('class Handler(SimpleHTTPRequestHandler):','import question_service\nquestion_service.init(connect)\n\nclass Handler(SimpleHTTPRequestHandler):');s=s.replace(' def do_GET(self):\n',' def do_GET(self):\n  if question_service.get(self,connect,SCOPES):return\n');s=s.replace(' def do_POST(self):\n',' def do_POST(self):\n  if question_service.post(self,connect,SCOPES,args.min_interval):return\n');p.write_text(s,encoding='utf-8')
print('public Zhihu search adapter and community question service wired')
