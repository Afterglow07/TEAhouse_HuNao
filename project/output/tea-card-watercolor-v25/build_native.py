from pathlib import Path
import json,re,shutil,base64,hashlib,io
from PIL import Image
ROOT=Path(r"<PROJECT_ROOT>");OUT=ROOT/"output/tea-card-watercolor-v25";BASE=OUT/"src";BUILD=OUT/"playcanvas-static"
source=ROOT/"output/menu-exploration-v1/playcanvas-static"
shutil.copytree(source,BUILD,dirs_exist_ok=True)
config_path=BUILD/"config.json";config=json.loads(config_path.read_text(encoding="utf-8"))
mapping=json.loads((ROOT/"output/steamer-runtime-v2/playcanvas-assets.json").read_text(encoding="utf-8"))
meta=json.loads((OUT/"models-all.json").read_text(encoding="utf-8"))
for i,item in enumerate(meta):
 aid=9200000+i;dest=BUILD/"two-cart-models"/item["file"];dest.parent.mkdir(exist_ok=True);shutil.copy2((ROOT/"output/fried-cart-rack-v2" if item["id"]=="cart-fried-rack" else ROOT/"output/two-cart-runtime-v1")/item["file"],dest)
 config["assets"][str(aid)]={"id":aid,"name":"TwoCart-"+item["id"],"type":"container","preload":False,"data":{},"file":{"url":"two-cart-models/"+item["file"],"filename":item["file"],"size":dest.stat().st_size,"hash":hashlib.md5(dest.read_bytes()).hexdigest()}}
 mapping[item["url"]]=aid
# Four optimized user props, embedded PBR textures are decoded by standalone runtime containers.
for i,item in enumerate(json.loads((OUT/"model-inventory.json").read_text(encoding="utf-8"))):
 aid=9400000+i;dest=BUILD/"tea-props"/item["file"];dest.parent.mkdir(exist_ok=True);shutil.copy2(OUT/"models"/item["file"],dest)
 config["assets"][str(aid)]={"id":aid,"name":"TeaProp-"+item["id"],"type":"container","preload":False,"data":{},"file":{"url":"tea-props/"+item["file"],"filename":item["file"],"size":dest.stat().st_size,"hash":hashlib.md5(dest.read_bytes()).hexdigest()}}
 mapping["../output/tea-card-watercolor-v25/models/"+item["file"]]=aid

# Preserve entity names and native material bindings; reduce shared chair/table meshes only.
scene_key=json.loads((BASE/"scene-layout.js").read_text(encoding="utf-8").split("=",1)[1].strip().rstrip(";"))["asset"]
aid=mapping[scene_key];dest=BUILD/"scene-models/teahouse-performance.glb";dest.parent.mkdir(exist_ok=True);shutil.copy2(OUT/"models/teahouse-performance.glb",dest)
config["assets"][str(aid)]["file"].update({"url":"scene-models/teahouse-performance.glb","filename":dest.name,"size":dest.stat().st_size,"hash":hashlib.md5(dest.read_bytes()).hexdigest()})

# Independently decoded new containers preserve their embedded PBR textures.
for i,item in enumerate(json.loads((OUT/"decor-model-inventory.json").read_text(encoding="utf-8"))):
 aid=9300000+i;dest=BUILD/"decor-models"/item["file"];dest.parent.mkdir(exist_ok=True);shutil.copy2(ROOT/"output/decor-exploration-v9/models"/item["file"],dest)
 config["assets"][str(aid)]={"id":aid,"name":"Decor-"+item["id"],"type":"container","preload":False,"data":{},"file":{"url":"decor-models/"+item["file"],"filename":item["file"],"size":dest.stat().st_size,"hash":hashlib.md5(dest.read_bytes()).hexdigest()}}
 mapping["../output/decor-exploration-v9/models/"+item["file"]]=aid
tile_key="../output/teahouse-decor-references-v2-20261203/02-花砖材质-无需建模/08-花阶砖-平铺材质.png"
shutil.copy2(ROOT/"output/teahouse-decor-references-v2-20261203/02-花砖材质-无需建模/08-花阶砖-平铺材质.png",BUILD/"decor-models/tile.png")
(OUT/"playcanvas-assets-local.json").write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding="utf-8")
html=(BASE/"index.html").read_text(encoding="utf-8")
markup=re.search(r'<body>(.*?)<script src="vendor/',html,re.S)[1];markup=re.sub(r'<canvas.*?</canvas>','',markup,flags=re.S)
css=re.search(r'<style>(.*?)</style>',html,re.S)[1]+"\n"+"\n".join((BASE/n).read_text(encoding="utf-8") for n in ["menu-book.css","menu-game.css","menu-exploration.css","table-visit.css","food-knowledge.css","decor-exploration.css","tea-opening.css","paper-stories.css","questions.css","adventure-card.css","card-polish.css"])
bindings=json.loads((ROOT/"output/steamer-runtime-v2/material-bindings.json").read_text(encoding="utf-8"))
script="var TeaStackExperience=pc.createScript('teaStackExperience');\nTeaStackExperience.prototype.initialize=function(){\n"
script+="var app=this.app;app.root.children.slice().forEach(function(e){if(e!==this.entity)e.enabled=false;},this);\n"
script+="window.TEA_EXISTING_APP=app;window.TEA_ASSET_IDS="+json.dumps(mapping,ensure_ascii=False)+";window.TEA_ASSET_URLS={};\n"
script+="Object.keys(window.TEA_ASSET_IDS).forEach(function(key){var asset=app.assets.get(window.TEA_ASSET_IDS[key]);if(!asset)throw new Error('Missing asset '+key);window.TEA_ASSET_URLS[key]=asset.getFileUrl();});\n"
script+="window.TEA_ASSET_URLS["+json.dumps(tile_key)+"]="+json.dumps("decor-models/tile.png")+";\nwindow.TEA_MATERIAL_BINDINGS="+json.dumps(bindings,ensure_ascii=False)+";\n"
script+="var canvas=app.graphicsDevice.canvas;canvas.id='app-canvas';var mount=document.createElement('div');mount.id='teahouse-interface';mount.innerHTML="+json.dumps(markup,ensure_ascii=False)+";document.body.appendChild(mount);\n"
script+="var style=document.createElement('style');style.textContent="+json.dumps(css,ensure_ascii=False)+";style.textContent=style.textContent.replaceAll('assets/dim-sum-atlas.png',window.TEA_ASSET_URLS['assets/dim-sum-atlas.png']);document.head.appendChild(style);\n"
for name in ["scene-layout.js","food-catalog.js","food-models.js","food-model-props.js","menu-book-3d.js","experience-record.js","food-knowledge-data.js","community.js","food-knowledge.js","menu-exploration.js","table-visit.js","decor-content.js","ordering-knowledge.js","decor-exploration.js","decor-assets.js","record-choice.js","tea-opening.js","paper-order.js","questions.js","tea-card-watercolor.js","adventure-card.js","viewer.js"]:script+="\n"+(BASE/name).read_text(encoding="utf-8")+"\n"
script+="\n};\n"
images=["explore-menu.png","explore-trolley.png"]+["food-"+m["id"]+".png" for m in meta if m["kind"]!="cart"]
for name in images:
 im=Image.open(BASE/"assets"/name).convert("RGBA");im=Image.alpha_composite(Image.new("RGBA",im.size,(255,250,240,255)),im).convert("RGB");im.thumbnail((900,640));buffer=io.BytesIO();im.save(buffer,format="JPEG",quality=72);script=script.replace("assets/"+name,"data:image/jpeg;base64,"+base64.b64encode(buffer.getvalue()).decode("ascii"))
# Food thumbnails use dynamic construction; use an explicit lookup before applying the URL map.
thumbs={}
for m in meta:
 if m["kind"]=="cart":continue
 im=Image.open(BASE/"assets"/("food-"+m["id"]+".png")).convert("RGBA");im=Image.alpha_composite(Image.new("RGBA",im.size,(255,250,240,255)),im).convert("RGB");im.thumbnail((640,640));buffer=io.BytesIO();im.save(buffer,format="JPEG",quality=88)
 thumbs["assets/food-"+m["id"]+".png"]="data:image/jpeg;base64,"+base64.b64encode(buffer.getvalue()).decode("ascii")

# Set thumbnail lookup BEFORE constructing the book.
script=script.replace("window.TEA_MATERIAL_BINDINGS=", "Object.assign(window.TEA_ASSET_URLS,"+json.dumps(thumbs)+");\nwindow.TEA_MATERIAL_BINDINGS=",1)
(OUT/"tea-two-carts-local.js").write_text(script,encoding="utf-8")
entry=config["assets"]["318753035"]["file"];target=BUILD/entry["url"]
target.write_text(script,encoding="utf-8");entry["hash"]=hashlib.md5(script.encode()).hexdigest();entry["size"]=len(script.encode())
config_path.write_text(json.dumps(config,ensure_ascii=False),encoding="utf-8")
entry_html=BUILD/"index.html"
entry_text=entry_html.read_text(encoding="utf-8")
entry_text=re.sub(r"<title>.*?</title>","<title>胡闹茶楼 · 换张桌子点菜</title>",entry_text)
entry_text=entry_text.replace("<html>",'<html lang="zh-CN">')
entry_html.write_text(entry_text,encoding="utf-8")
print("Built official-engine package.",len(script),"script chars")


shutil.copy2(BASE/"assets/tea-card-watercolor.png",BUILD/"tea-card-watercolor.png")
