"""Public tea questions/replies and a bounded, server-side Zhihu search bridge."""
import json,re,time,secrets,hashlib,subprocess,threading,os
import cloud_store
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from http.cookies import SimpleCookie
from datetime import datetime,timezone

LOCK=threading.Lock();SEARCH_SLOT=threading.BoundedSemaphore(1);SEARCH_CACHE={};SEARCH_TIMES={}
CLI=Path(os.environ.get('LOCALAPPDATA',''))/'ZhihuCLI/current/zhihu-cli.exe'
def init(connect):
 with connect() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS tea_questions(id INTEGER PRIMARY KEY AUTOINCREMENT,scope TEXT NOT NULL,text TEXT NOT NULL,name TEXT NOT NULL,created REAL NOT NULL,client TEXT NOT NULL,ip TEXT NOT NULL,request_id TEXT NOT NULL,UNIQUE(client,request_id));CREATE TABLE IF NOT EXISTS tea_answers(id INTEGER PRIMARY KEY AUTOINCREMENT,question_id INTEGER NOT NULL REFERENCES tea_questions(id),text TEXT NOT NULL,name TEXT NOT NULL,source TEXT NOT NULL,created REAL NOT NULL,client TEXT NOT NULL,ip TEXT NOT NULL,request_id TEXT NOT NULL,UNIQUE(client,request_id));CREATE INDEX IF NOT EXISTS tea_answer_question ON tea_answers(question_id,id);CREATE INDEX IF NOT EXISTS tea_question_created ON tea_questions(id);''')
def client(h):
 try:v=SimpleCookie(h.headers.get('Cookie','')).get('tea_qa_client');v=v.value if v else ''
 except Exception:v=''
 if not re.fullmatch('[a-f0-9]{32}',v):v=secrets.token_hex(16);h.qa_cookie=v
 return v
def reply(h,status,data):
 extra={'Set-Cookie':f'tea_qa_client={h.qa_cookie}; Path=/api/; HttpOnly; SameSite=Strict; Max-Age=31536000'} if getattr(h,'qa_cookie',None) else None
 return h.respond(status,data,extra)
def public(row):
 d={k:row[k] for k in ['id','text','name']};d['createdAt']=datetime.fromtimestamp(row['created'],timezone.utc).isoformat()
 for k in ['scope','source','question_id','answerCount']:
  if k in row.keys():d[k]=row[k]
 return d
def get(h,connect,scopes):
 u=urlsplit(h.path)
 if u.path!='/api/teahouse-questions':return False
 if not h.host_ok():reply(h,403,{'error':'不支持的访问地址。'});return True
 client(h);q=parse_qs(u.query)
 try:
  qid=int(q.get('id',['0'])[0]);before=int(q.get('before',['0'])[0]);assert qid>=0 and before>=0
 except (ValueError,AssertionError):reply(h,400,{'error':'问题页码无效。'});return True
 if cloud_store.enabled():
  cloud_scope=q.get('scope',[''])[0]
  if not qid and cloud_scope and cloud_scope not in scopes:reply(h,400,{'error':'问题分类无效。'});return True
  try:result=cloud_store.questions_list(cloud_scope,before,qid)
  except cloud_store.StoreError:reply(h,503,{'error':'问题暂时无法读取，请稍后再试。'});return True
  if qid:
   if result is None:reply(h,404,{'error':'这个问题不存在或已不可见。'});return True
   rows,answers,nxt=result
   reply(h,200,{'question':public(rows),'answers':[public(r) for r in answers[:30]],'nextCursor':nxt});return True
  items,nxt=result
  reply(h,200,{'items':[public(r) for r in items],'nextCursor':nxt});return True
 with connect() as c:
  if qid:
   row=c.execute('SELECT q.*, (SELECT count(*) FROM tea_answers WHERE question_id=q.id) AS answerCount FROM tea_questions q WHERE id=?',(qid,)).fetchone()
   if row is None:reply(h,404,{'error':'这个问题不存在或已不可见。'});return True
   answers=c.execute('SELECT * FROM tea_answers WHERE question_id=? AND (?=0 OR id>?) ORDER BY id LIMIT 31',(qid,before,before)).fetchall()
   reply(h,200,{'question':public(row),'answers':[public(r) for r in answers[:30]],'nextCursor':answers[29]['id'] if len(answers)>30 else None});return True
  scope=q.get('scope',[''])[0]
  if scope and scope not in scopes:reply(h,400,{'error':'问题分类无效。'});return True
  rows=c.execute('SELECT q.*,(SELECT count(*) FROM tea_answers WHERE question_id=q.id) AS answerCount FROM tea_questions q WHERE (?="" OR scope=?) AND (?=0 OR q.id<?) ORDER BY q.id DESC LIMIT 21',(scope,scope,before,before)).fetchall()
  reply(h,200,{'items':[public(r) for r in rows[:20]],'nextCursor':rows[19]['id'] if len(rows)>20 else None})
 return True
def parse_payload(h):
 if not h.host_ok() or not h.origin_ok():raise ValueError('请在茶楼页面中提交。')
 if h.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError('请使用问题表单。')
 n=int(h.headers.get('Content-Length','0'))
 if not 0<n<=8192:raise ValueError('请求过大。')
 d=json.loads(h.rfile.read(n))
 if not isinstance(d,dict):raise ValueError('问题格式无效。')
 return d
def validate(d,maxlen):
 text=d.get('text','');name=d.get('name','');rid=d.get('requestId','')
 if not all(isinstance(x,str) for x in [text,name,rid]):raise ValueError('请填写有效文字。')
 text=text.strip();name=name.strip()
 if not 1<=len(text)<=maxlen or len(name)>20:raise ValueError(f'内容请填写1到{maxlen}字，称呼最多20字。')
 if re.search('[\x00-\x08\x0b\x0c\x0e-\x1f]',text+name):raise ValueError('内容中包含无效字符。')
 if not re.fullmatch('[A-Za-z0-9_-]{8,100}',rid):raise ValueError('提交标识无效，请重新打开表单。')
 return text,name,rid
def run_cli(arguments,timeout):
 if not CLI.is_file():raise RuntimeError('知乎搜索服务尚未配置，可以先把问题交给其他茶客。')
 p=subprocess.run([str(CLI),*arguments,'--timeout',str(timeout)+'s'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout+3,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 if p.returncode:raise RuntimeError('知乎检索暂时没有响应，请稍后重试，或发布问题等茶客回答。')
 try:d=json.loads(p.stdout)
 except json.JSONDecodeError:raise RuntimeError('搜索暂时未返回有效结果，请重试。')
 return d
def search(h,d):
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
   content=str(row.get('ContentText','')).strip()
   tokens=[text[i:i+2] for i in range(len(text)-1) if text[i:i+2] not in ['什么','为什么','怎么','请问','是什']]
   sentences=[t.strip() for t in re.split('[。！？\n]',content) if t.strip()]
   best=max(sentences,key=lambda sentence:sum(token in sentence for token in tokens),default=content)
   hits=[best.find(t) for t in tokens if t in best];start=max(0,min(hits)-12) if hits else 0;excerpt=best[start:start+48]
   items.append({'title':str(row.get('Title','知乎内容'))[:200],'url':u._replace(query='',fragment='').geturl(),'author':str(row.get('AuthorName',''))[:80],'kind':str(row.get('ContentType','')),'excerpt':excerpt+('…' if len(content)>len(excerpt) else '')})
  data={'items':items,'query':text,'cached':False}
  with LOCK:
   if len(SEARCH_CACHE)>=64:SEARCH_CACHE.pop(next(iter(SEARCH_CACHE)))
   SEARCH_CACHE[key]=(now,data)
  return reply(h,200,data)
 except Exception:return reply(h,503,{'error':'这次没能连接知乎搜索，问题仍保留。可以重试，或发布给其他茶客回答。'})
 finally:SEARCH_SLOT.release()
def post(h,connect,scopes,min_interval):
 path=urlsplit(h.path).path
 if path not in ['/api/teahouse-questions','/api/teahouse-search']:return False
 try:
  d=parse_payload(h)
  if path=='/api/teahouse-search':search(h,d);return True
  is_answer=d.get('kind')=='answer';text,name,rid=validate(d,800 if is_answer else 200);who=client(h);now=time.time();ip=hashlib.sha256(h.client_address[0].encode()).hexdigest();scope=d.get('scope','house');source=d.get('source','');qid=d.get('questionId',0)
  if not isinstance(source,str):raise ValueError('来源格式无效。')
  source=source.strip()
  if source:
   u=urlsplit(source)
   if len(source)>2048 or u.scheme not in ['http','https'] or not u.hostname or u.username or u.password or re.search(r'[\s\x00-\x1f]',source):raise ValueError('来源只接受http或https链接。')
  if is_answer:
   if isinstance(qid,bool) or not isinstance(qid,int) or qid<1:raise ValueError('请选择要回答的问题。')
  elif not isinstance(scope,str) or scope not in scopes:raise ValueError('请选择问题所属的点心或陈设。')
  if cloud_store.enabled():
   try:status,data=cloud_store.questions_add(is_answer,scope,text,name,source,qid,now,who,ip,rid,min_interval)
   except cloud_store.StoreError:reply(h,503,{'error':'这次还没能保存，请保留原文并重试。'});return True
   if status=='notfound':reply(h,404,{'error':'这个问题不存在。'});return True
   if status=='rate':reply(h,429,{'error':'提交有点频繁，请稍等再试。'});return True
   if status=='conflict':reply(h,409,{'error':'内容已经变化，请重新提交。'});return True
   if status=='same':reply(h,200,{'item':public(data),'duplicate':True});return True
   reply(h,201,{'item':public(data),'duplicate':False});return True
  table='tea_answers' if is_answer else 'tea_questions'
  with connect() as c:
   c.execute('BEGIN IMMEDIATE')
   if is_answer and not c.execute('SELECT 1 FROM tea_questions WHERE id=?',(qid,)).fetchone():return reply(h,404,{'error':'这个问题不存在。'}) or True
   old=c.execute('SELECT * FROM '+table+' WHERE client=? AND request_id=?',(who,rid)).fetchone()
   if old:
    same=(old['text'],old['name'])==(text,name) and ((old['question_id'],old['source'])==(qid,source) if is_answer else old['scope']==scope)
    reply(h,200 if same else 409,{'item':public(old),'duplicate':True} if same else {'error':'内容已经变化，请重新提交。'});return True
   times=c.execute('SELECT created FROM tea_questions WHERE client=? AND created>? UNION ALL SELECT created FROM tea_answers WHERE client=? AND created>?',(who,now-60,who,now-60)).fetchall()
   total=c.execute('SELECT count(*) FROM (SELECT created FROM tea_questions WHERE ip=? AND created>? UNION ALL SELECT created FROM tea_answers WHERE ip=? AND created>?)',(ip,now-60,ip,now-60)).fetchone()[0]
   if len(times)>=6 or total>=40 or (times and now-max(t[0] for t in times)<min_interval):reply(h,429,{'error':'提交有点频繁，请稍等再试。'});return True
   if is_answer:cur=c.execute('INSERT INTO tea_answers(question_id,text,name,source,created,client,ip,request_id) VALUES(?,?,?,?,?,?,?,?)',(qid,text,name,source,now,who,ip,rid))
   else:cur=c.execute('INSERT INTO tea_questions(scope,text,name,created,client,ip,request_id) VALUES(?,?,?,?,?,?,?)',(scope,text,name,now,who,ip,rid))
   row=c.execute('SELECT * FROM '+table+' WHERE id=?',(cur.lastrowid,)).fetchone();c.commit();reply(h,201,{'item':public(row),'duplicate':False})
 except (ValueError,TypeError,AttributeError,json.JSONDecodeError):reply(h,400,{'error':'格式无效，请检查问题、称呼和来源后重试。'})
 except Exception:reply(h,503,{'error':'这次还没能保存，请保留原文并重试。'})
 return True
