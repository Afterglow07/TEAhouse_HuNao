"""Loopback-only static preview + persistent anonymous teahouse stories. No seed data."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from datetime import datetime, timezone
import argparse, json, sqlite3, secrets, re, time, hashlib

ROOT=Path(__file__).resolve().parent
P=argparse.ArgumentParser();P.add_argument('--port',type=int,default=8126);P.add_argument('--db',type=Path,default=ROOT/'output/order-stories-v19/data/community.sqlite3');P.add_argument('--min-interval',type=float,default=8);args=P.parse_args()
DB=args.db.resolve();DB.parent.mkdir(parents=True,exist_ok=True)
catalog=(Path(__file__).resolve().parent/'src/food-catalog.js').read_text(encoding='utf-8').split('window.TEA_CARTS')[0]
decor_text=(Path(__file__).resolve().parent/'src/decor-content.js').read_text(encoding='utf-8').split('=',1)[1];decor=json.JSONDecoder().raw_decode(decor_text)[0]
SCOPES={'house','decor:paper-order',*re.findall(r"id:'([^']+)'",catalog),*['decor:'+k for k in decor if not k.startswith('dish-')]}
def connect():
 c=sqlite3.connect(DB,timeout=10);c.row_factory=sqlite3.Row;return c
with connect() as c:
 c.execute('PRAGMA journal_mode=WAL')
 c.executescript('''CREATE TABLE IF NOT EXISTS stories(id INTEGER PRIMARY KEY AUTOINCREMENT,scope TEXT NOT NULL,name TEXT NOT NULL,text TEXT NOT NULL,source TEXT NOT NULL,created REAL NOT NULL,client TEXT NOT NULL,ip TEXT NOT NULL,request_id TEXT NOT NULL,UNIQUE(client,request_id));CREATE INDEX IF NOT EXISTS scope_created ON stories(scope,id);CREATE INDEX IF NOT EXISTS client_created ON stories(client,created);CREATE INDEX IF NOT EXISTS ip_created ON stories(ip,created);''')
def public(row):
 return {'id':row['id'],'scope':row['scope'],'name':row['name'],'text':row['text'],'source':row['source'],'createdAt':datetime.fromtimestamp(row['created'],timezone.utc).isoformat()}
import question_service,public_config,adventure_service,cloud_store
question_service.init(connect)

class Handler(SimpleHTTPRequestHandler):
 protocol_version='HTTP/1.1'
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
 def log_message(self,*a):pass
 def host_ok(self):return self.headers.get('Host','') in public_config.hosts(args.port)
 def origin_ok(self):return self.headers.get('Origin','') in public_config.origins(args.port)
 def client(self):
  try:v=SimpleCookie(self.headers.get('Cookie','')).get('tea_story_client');v=v.value if v else ''
  except Exception:v=''
  if not re.fullmatch('[a-f0-9]{32}',v):v=secrets.token_hex(16);self.new_cookie=v
  return v
 def respond(self,status,data,extra=None):
  if status>=400:self.close_connection=True
  b=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
  if self.close_connection:self.send_header('Connection','close')
  if getattr(self,'new_cookie',None):self.send_header('Set-Cookie',f'tea_story_client={self.new_cookie}; Path=/api/teahouse-stories; HttpOnly; SameSite=Strict; Max-Age=31536000')
  for k,v in (extra or {}).items():self.send_header(k,str(v))
  self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if question_service.get(self,connect,SCOPES):return
  if not self.host_ok():return self.respond(403,{'error':'不支持的访问地址。'})
  u=urlsplit(self.path)
  if u.path=='/api/teahouse-stories':
   self.client();q=parse_qs(u.query);scope=q.get('scope',['house'])[0]
   if scope not in SCOPES:return self.respond(400,{'error':'未知的点心。'})
   try:cursor=int(q.get('before',['0'])[0]);assert cursor>=0
   except (ValueError,AssertionError):return self.respond(400,{'error':'页码无效。'})
   if cloud_store.enabled():
    try:rows,nxt,count=cloud_store.stories_list(scope,cursor)
    except cloud_store.StoreError:return self.respond(503,{'error':'留言暂时无法读取，请稍后再试。'})
    return self.respond(200,{'items':[public(x) for x in rows],'nextCursor':nxt,'count':count})
   with connect() as c:
    rows=c.execute('SELECT * FROM stories WHERE scope=? AND (?=0 OR id<?) ORDER BY id DESC LIMIT 31',(scope,cursor,cursor)).fetchall()
    count=c.execute('SELECT count(*) FROM stories WHERE scope=?',(scope,)).fetchone()[0]
   return self.respond(200,{'items':[public(x) for x in rows[:30]],'nextCursor':rows[29]['id'] if len(rows)>30 else None,'count':count})
  decoded=Path(self.translate_path(u.path)).resolve()
  if public_config.PUBLIC_ORIGIN:
   build=Path(__file__).resolve().parent/'playcanvas-static'
   if u.path=='/':
    self.send_response(302);self.send_header('Location','/output/tea-card-watercolor-v25/playcanvas-static/index.html');self.send_header('Content-Length','0');self.end_headers();return
   if decoded!=build and build not in decoded.parents:return self.respond(404,{'error':'页面不存在。'})
  private=DB.parent
  if private in decoded.parents or decoded==private or any(x in decoded.name.lower() for x in ['.sqlite','.db']) or any(part in {'__pycache__','.git'} for part in decoded.parts):return self.respond(403,{'error':'不可访问。'})
  if u.path.startswith('/api/'):return self.respond(404,{'error':'接口不存在。'})
  return super().do_GET()
 def do_HEAD(self):
  u=urlsplit(self.path);decoded=Path(self.translate_path(u.path)).resolve()
  if public_config.PUBLIC_ORIGIN:
   build=Path(__file__).resolve().parent/'playcanvas-static'
   if decoded!=build and build not in decoded.parents:self.send_error(404);return
  if not self.host_ok() or any(x in decoded.name.lower() for x in ['.sqlite','.db']) or decoded==DB.parent or DB.parent in decoded.parents:self.send_error(403);return
  return super().do_HEAD()
 def do_POST(self):
  if adventure_service.post(self):return
  if question_service.post(self,connect,SCOPES,args.min_interval):return
  if not self.host_ok():return self.respond(403,{'error':'不支持的访问地址。'})
  if urlsplit(self.path).path!='/api/teahouse-stories':return self.respond(404,{'error':'接口不存在。'})
  if not self.origin_ok():return self.respond(403,{'error':'请在茶楼页面中发布留言。'})
  if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.respond(415,{'error':'请使用留言表单。'})
  try:
   length=int(self.headers.get('Content-Length','0'))
   if not 0<length<=8192:raise ValueError('留言请求过大。')
   d=json.loads(self.rfile.read(length));scope=d.get('scope');name=d.get('name','');text=d.get('text','');source=d.get('source','');rid=d.get('requestId','')
   if not all(isinstance(x,str) for x in [scope,name,text,source,rid]):raise ValueError('留言格式无效。')
   name=name.strip();text=text.replace('\r\n','\n').strip();source=source.strip()
   if scope not in SCOPES:raise ValueError('请选择有效的点心或茶楼留言。')
   if not 1<=len(text)<=500:raise ValueError('留言请填写1到500字。')
   if len(name)>20:raise ValueError('称呼最多20字。')
   if re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',name+text):raise ValueError('留言中包含无效字符。')
   if source:
    u=urlsplit(source)
    if len(source)>2048 or u.scheme not in {'http','https'} or not u.hostname or u.username or u.password or re.search(r'[\s\x00-\x1f]',source):raise ValueError('来源只接受有效的http或https链接。')
   if not re.fullmatch(r'[A-Za-z0-9_-]{8,100}',rid):raise ValueError('请刷新留言表单后重试。')
  except (ValueError,TypeError,AttributeError,json.JSONDecodeError) as e:return self.respond(400,{'error':str(e) or '留言格式无效。'})
  client=self.client();now=time.time();ip=hashlib.sha256(self.client_address[0].encode()).hexdigest()
  if cloud_store.enabled():
   try:status,data=cloud_store.stories_add(scope,name,text,source,now,client,ip,rid,args.min_interval)
   except cloud_store.StoreError:return self.respond(503,{'error':'留言暂时未能保存，请稍后重试。'})
   if status=='rate':return self.respond(429,{'error':'留言有点频繁，请稍候再试。','retryAfter':data},{'Retry-After':data})
   if status=='conflict':return self.respond(409,{'error':'内容已变化，请重新提交。'})
   if status=='same':return self.respond(200,{'item':public(data),'duplicate':True})
   return self.respond(201,{'item':public(data),'duplicate':False})
  try:
   with connect() as c:
    c.execute('BEGIN IMMEDIATE')
    old=c.execute('SELECT * FROM stories WHERE client=? AND request_id=?',(client,rid)).fetchone()
    if old:
     if (old['scope'],old['name'],old['text'],old['source'])!=(scope,name,text,source):return self.respond(409,{'error':'内容已变化，请重新提交。'})
     return self.respond(200,{'item':public(old),'duplicate':True})
    last=c.execute('SELECT max(created),count(*) FROM stories WHERE client=? AND created>?',(client,now-60)).fetchone()
    ip_count=c.execute('SELECT count(*) FROM stories WHERE ip=? AND created>?',(ip,now-60)).fetchone()[0]
    interval=args.min_interval-(now-(last[0] or 0));wait=max(1,int(interval+1))
    if interval>0 or last[1]>=6 or ip_count>=40:return self.respond(429,{'error':'留言有点频繁，请稍候再试。','retryAfter':wait if interval>0 else 60},{'Retry-After':wait if interval>0 else 60})
    result=c.execute('INSERT INTO stories(scope,name,text,source,created,client,ip,request_id) VALUES(?,?,?,?,?,?,?,?)',(scope,name,text,source,now,client,ip,rid));row=c.execute('SELECT * FROM stories WHERE id=?',(result.lastrowid,)).fetchone();c.commit()
   return self.respond(201,{'item':public(row),'duplicate':False})
  except sqlite3.Error:return self.respond(503,{'error':'留言暂时未能保存，请稍后重试。'})

if __name__=='__main__':
 print(f'Teahouse local preview on http://127.0.0.1:{args.port}/output/tea-card-watercolor-v25/playcanvas-static/ ; database={DB}',flush=True)
 ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
