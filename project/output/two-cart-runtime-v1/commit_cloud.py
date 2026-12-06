from pathlib import Path
import requests,json,sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT=Path(r"<PROJECT_ROOT>");OUT=ROOT/"output/two-cart-runtime-v1"
BASEURL="http://127.0.0.1:52053"
def call(name,args,save=None,timeout=130):
 r=requests.post(BASEURL,json={"name":name,"arguments":args},timeout=timeout).json()
 if save:(OUT/save).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
 content=r.get("content",[])
 parsed=json.loads(next(c["text"] for c in content if c.get("type")=="text"))
 if r.get("isError") or parsed.get("meta",{}).get("status")=="error":raise RuntimeError(str(parsed))
 return parsed
allassets=call("list_assets",{"name":"TwoCart","limit":100},"cloud-assets-final.json")["data"]
mapping=json.loads((ROOT/"output/steamer-runtime-v2/playcanvas-assets.json").read_text(encoding="utf-8"))
legacy={"har-gow":318752491,"siu-mai":318752504,"char-siu-bao":318752536,"cheung-fun":318752546}
for m in json.loads((OUT/"models-all.json").read_text(encoding="utf-8")):
 match=next((a for a in allassets if a["name"]=="TwoCart-"+m["id"]+".glb" and a["type"]=="container"),None)
 if match:mapping[m["url"]]=match["id"]
 elif m["id"] in legacy:mapping[m["url"]]=legacy[m["id"]]
 else:print("DISCOVER_AT_LAUNCH",m["id"],flush=True)
(OUT/"playcanvas-assets-cloud.json").write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding="utf-8")
old=json.loads((OUT/"playcanvas-assets-local.json").read_text(encoding="utf-8"))
text=(OUT/"tea-two-carts-local.js").read_text(encoding="utf-8").replace("window.TEA_ASSET_IDS="+json.dumps(old,ensure_ascii=False),"window.TEA_ASSET_IDS="+json.dumps(mapping,ensure_ascii=False),1)
(OUT/"tea-two-carts-cloud.js").write_text(text,encoding="utf-8")
r=call("set_script_text",{"assetId":318753035,"text":text},"cloud-script-write.json")
print("SCRIPT_WRITTEN",str(r)[:250],flush=True)
print("PARSED",call("script_parse",{"assetId":318753035},"cloud-script-parse.json"),flush=True)

