"""Offline contract test: no real credentials, no external requests."""
import os,json
from unittest.mock import patch
from http.cookies import SimpleCookie
import question_service as s

class Result:
 def __enter__(self):return self
 def __exit__(self,*a):pass
 def read(self):return json.dumps({'Code':0,'Data':{'Items':[{'Title':'测试知乎回答','Url':'https://www.zhihu.com/question/1/answer/2?utm_source=test','AuthorName':'测试作者','ContentType':'Answer','ContentText':'揭开壶盖是续水信号。'*50},{'Title':'unsafe','Url':'javascript:alert(1)','ContentText':'bad'}]}}).encode()
class Handler:
 def __init__(self):self.headers={};self.data=None
 def respond(self,status,data,extra=None):self.data=(status,data,extra)
h=Handler();requests=[]
def opener(req,timeout):
 requests.append(req)
 assert req.full_url.startswith('https://developer.zhihu.com/api/v1/content/zhihu_search?')
 assert req.get_header('Authorization')=='Bearer adapter-test-only'
 assert req.get_header('X-request-timestamp')
 return Result()
with patch.dict(os.environ,{'ZHIHU_ACCESS_SECRET':'adapter-test-only'}),patch('urllib.request.urlopen',opener):
 s.search(h,{'text':'部署适配测试揭盖续水'})
status,data,extra=h.data
assert status==200 and len(data['items'])==1 and len(data['items'][0]['excerpt'])<=49
assert data['items'][0]['url']=='https://www.zhihu.com/question/1/answer/2'
assert 'adapter-test-only' not in json.dumps(data)
print('PASS direct HTTP auth/timestamp, field mapping, short excerpt, unsafe URL rejection, credential isolation')
with patch.dict(os.environ,{'TEAHOUSE_PUBLIC_ORIGIN':'https://teahouse.example'}):
 import importlib,public_config
 importlib.reload(public_config)
 assert 'teahouse.example' in public_config.hosts(8126) and 'https://teahouse.example' in public_config.origins(8126)
print('PASS explicit public HTTPS same-origin configuration')
