from pathlib import Path
import requests,json,sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT=Path(r"<PROJECT_ROOT>");OUT=ROOT/"output/two-cart-runtime-v1"
def call(name,args,save=None,timeout=180):
 r=requests.post("http://127.0.0.1:52053",json={"name":name,"arguments":args},timeout=timeout).json()
 if save:(OUT/save).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
 blocks=[json.loads(c["text"]) for c in r.get("content",[]) if c.get("type")=="text"]
 if r.get("isError"):raise RuntimeError(str(blocks))
 return blocks[0] if blocks else r
if __name__=="__main__":
 action=sys.argv[1]
 if action=="upload":
  metas=json.loads((OUT/"models-all.json").read_text(encoding="utf-8"));done={}
  if (OUT/"uploads.json").exists():done=json.loads((OUT/"uploads.json").read_text(encoding="utf-8"))
  for meta in metas:
   if meta["id"] in done:continue
   if meta.get("reused"):continue
   response=call("upload_assets",{"assets":[{"path":str(OUT/meta["file"]),"name":"TwoCart-"+meta["id"]+".glb","type":"scene","preload":True,"tags":["two-carts-v1"],"settings":{"useContainers":True,"useGlb":True,"searchRelatedAssets":False,"overwriteMaterial":False}}]},save="upload-"+meta["id"]+".json")
   assert not response.get("data",{}).get("failed"),response; done[meta["id"]]=response;(OUT/"uploads.json").write_text(json.dumps(done,ensure_ascii=False,indent=2),encoding="utf-8")
   print("UPLOADED",meta["id"],json.dumps(response,ensure_ascii=False)[:700],flush=True)
 elif action=="backup":
  r=call("get_asset_text",{"id":318753035},save="script-backup-response.json")
  print(json.dumps(r,ensure_ascii=False)[:250])
 elif action=="status":print(json.dumps(call("vcs_status",{}),ensure_ascii=False))

