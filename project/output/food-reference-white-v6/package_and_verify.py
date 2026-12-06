from pathlib import Path
from PIL import Image,ImageStat
import json,shutil,zipfile
p=Path(r"<PROJECT_ROOT>/output/food-reference-white-v6")
src=Path(r"<USER_HOME>/.codex/generated_images/01a22ca1-ab7d-73c3-8c28-f8c9d96ff5c9")
files=json.loads((p/"files.json").read_text(encoding="utf-8"))
report=[]
for name,source in files.items():
 shutil.copy2(src/source,p/name)
 with Image.open(p/name) as im:
  im.load()
  opaque=im.mode=="RGB" or (im.mode=="RGBA" and im.getchannel("A").getextrema()==(255,255))
  rgb=im.convert("RGB")
  patches=[rgb.crop((0,0,40,40)),rgb.crop((rgb.width-40,0,rgb.width,40)),rgb.crop((0,rgb.height-40,40,rgb.height)),rgb.crop((rgb.width-40,rgb.height-40,rgb.width,rgb.height))]
  means=[ImageStat.Stat(c).mean for c in patches]
  assert opaque,(name,im.mode)
  assert min(min(x) for x in means)>248,(name,means)
  report.append({"file":name,"mode":im.mode,"size":im.size,"opaque":opaque,"corner_mean_rgb":means})
(p/"image-verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
shutil.copy2(p.parent/"model-inventory-v1"/"模型盘点总览.jpg",p/"现有模型盘点.jpg")
archive=p.parent/"五款点心-带容器纯白底-v6.zip"
with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
 for f in p.iterdir():
  if f.is_file():z.write(f,f.name)
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print("5 images: opaque and white-corner checks passed; ZIP passed.")

