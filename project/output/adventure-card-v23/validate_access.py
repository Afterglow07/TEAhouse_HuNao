"""One minimal official search call; reads a secret from stdin, never persists it."""
import sys,json,time,getpass
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
sys.stdout.reconfigure(encoding='utf-8');print('Ready for credential on stdin.',flush=True)
secret=getpass.getpass('Access Secret (hidden input): ').strip()
if not secret:raise SystemExit('No credential supplied.')
req=Request('https://developer.zhihu.com/api/v1/content/zhihu_search?Query=%E6%97%A9%E8%8C%B6&Count=1',headers={'Authorization':'Bearer '+secret,'X-Request-Timestamp':str(int(time.time())),'Content-Type':'application/json'})
try:
 with urlopen(req,timeout=20) as r:
  data=json.load(r);code=data.get('Code',0);print(json.dumps({'httpStatus':r.status,'apiCode':code,'usable':code==0,'returnedItems':len(data.get('Data',{}).get('Items',[]))},ensure_ascii=True))
except HTTPError as e:print(json.dumps({'httpStatus':e.code,'usable':False,'reason':'Official API rejected the request; credential not printed.'}))
except Exception:print(json.dumps({'usable':False,'reason':'Could not finish official API verification; credential not printed.'}))
finally:secret=None
