from pathlib import Path
import subprocess,json,concurrent.futures,sys
sys.stdout.reconfigure(encoding='utf-8')
OUT=Path(__file__).resolve().parent/'sources';CLI=r'<USER_HOME>\AppData\Local\ZhihuCLI\current\zhihu-cli.exe'
queries={'window':'什么是满洲窗 小蚂哥园林笔记','gate':'说了那么多年的西关大屋 到底长什么样 趟栊门','scroll':'茶馆或者茶室里为什么一定要挂画 南唐拾茶','fan':'七八十年代以前 广东人如何纳凉 吊扇','tablets':'店门口放的架子叫什么 水牌','plaque':'广州有哪些好 骑楼 茶楼','screen':'做了上千个中式案例 茶楼装修 刘中辉','furniture':'百年影像中的岭南名椅 区氏木作','tile':'水泥型人造石材 1231adk','tea-table':'广东早茶 圆桌 搭台 桌椅'}
def fetch(pair):
 key,q=pair;r=subprocess.run([CLI,'search','zhihu','--query',q,'--count','3'],capture_output=True,encoding='utf-8',timeout=90);(OUT/(key+'.json')).write_text(r.stdout,encoding='utf-8')
 try:
  data=json.loads(r.stdout);items=data.get('Data',{}).get('Items',[])
  return {'id':key,'code':data.get('Code'),'items':[{'title':i.get('Title'),'url':i.get('Url'),'text':i.get('ContentText','')}for i in items]}
 except Exception:return {'id':key,'error':(r.stderr or r.stdout)[:200]}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 results=list(pool.map(fetch,queries.items()))
(OUT/'reading-extracts.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
for r in results:print(r['id'],r.get('code'),[(i['title'],i['url']) for i in r.get('items',[])],flush=True)
