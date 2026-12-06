from pathlib import Path
import requests,json,sys,concurrent.futures
sys.stdout.reconfigure(encoding="utf-8")
OUT=Path(__file__).resolve().parent
metas=json.loads((OUT/"models-all.json").read_text(encoding="utf-8"))
def invoke(name,args):
 return requests.post("http://127.0.0.1:52053",json={"name":name,"arguments":args},timeout=150).json()
def upload(meta):
 result=invoke("upload_assets",{"assets":[{"path":str(OUT/meta["file"]),"name":"TwoCart-"+meta["id"]+".glb","type":"scene","preload":False,"tags":["two-carts-v1"],"settings":{"useContainers":True,"useGlb":True,"searchRelatedAssets":False,"overwriteMaterial":False}}]})
 (OUT/("upload-"+meta["id"]+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
 print("SUBMITTED",meta["id"],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 list(ex.map(upload,[m for m in metas if not m.get("reused") and m["id"] not in ["lo-mai-gai","turnip-cake"]]))
print("UPLOAD_REQUESTS_RETURNED",flush=True)

