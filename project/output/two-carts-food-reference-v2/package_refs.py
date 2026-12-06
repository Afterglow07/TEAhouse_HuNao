from pathlib import Path
from PIL import Image
import json, shutil, zipfile
dest=Path(r"<PROJECT_ROOT>/output/two-carts-food-reference-v2")
src=Path(r"<USER_HOME>/.codex/generated_images/01a22ca1-ab7d-73c3-8c28-f8c9d96ff5c9")
mapping=json.loads((dest/"file-map.json").read_text(encoding="utf-8"))
for key,filename in mapping.items():
 shutil.copy2(src/filename,dest/(key+".png"))
old=Path(r"<PROJECT_ROOT>/output/hi3d-steamer-food-v2")
for name in ["水晶虾饺","干蒸烧卖","蜜汁叉烧包","鲜虾肠粉"]:
 shutil.copy2(old/(name+"-整笼建模参考-v2.png"),dest/(name+"-沿用整笼参考.png"))
report=[]
for file in dest.glob("*.png"):
 with Image.open(file) as im:
  im.load()
  report.append({"file":file.name,"size":im.size,"mode":im.mode,"alpha_extrema":im.getchannel("A").getextrema() if im.mode=="RGBA" else None})
assert len(report)==14
(dest/"image-verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
zpath=dest.parent/"两辆车与十二款点心-建模参考-v2.zip"
with zipfile.ZipFile(zpath,"w",zipfile.ZIP_DEFLATED) as z:
 for f in dest.iterdir():
  if f.is_file(): z.write(f,f.name)
with zipfile.ZipFile(zpath) as z: assert z.testzip() is None
print("Verified",len(report),"PNG; ZIP integrity passed.",zpath)

