"""Package the tested local experience as a native PlayCanvas script asset."""
import json,re,sys,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'playcanvas-shell';OUT=ROOT/'output/steamer-runtime-v2'
html=(BASE/'index.html').read_text(encoding='utf-8')
markup=re.search(r'<body>(.*?)<script src="vendor/',html,re.S)[1]
markup=re.sub(r'<canvas.*?</canvas>','',markup,flags=re.S)
css=re.search(r'<style>(.*?)</style>',html,re.S)[1]+'\n'+(BASE/'menu-book.css').read_text(encoding='utf-8')+'\n'+(BASE/'menu-game.css').read_text(encoding='utf-8')+'\n'+(BASE/'menu-exploration.css').read_text(encoding='utf-8')
mapping=json.loads((OUT/'playcanvas-assets.json').read_text(encoding='utf-8'))
parts=['scene-layout.js','food-catalog.js','food-models.js','food-model-props.js','menu-book-3d.js','menu-exploration.js','viewer.js']
script="var TeaStackExperience=pc.createScript('teaStackExperience');\nTeaStackExperience.prototype.initialize=function(){\n"
script+="var app=this.app;app.root.children.slice().forEach(function(e){if(e!==this.entity)e.enabled=false;},this);\n"
script+="window.TEA_EXISTING_APP=app;window.TEA_ASSET_IDS="+json.dumps(mapping,ensure_ascii=False)+";window.TEA_ASSET_URLS={};\n"
script+="Object.keys(window.TEA_ASSET_IDS).forEach(function(key){var asset=app.assets.get(window.TEA_ASSET_IDS[key]);if(!asset)throw new Error('Missing teahouse asset: '+key);window.TEA_ASSET_URLS[key]=asset.getFileUrl();});\n"
script+="window.TEA_MATERIAL_BINDINGS="+json.dumps(json.loads((OUT/'material-bindings.json').read_text(encoding='utf-8')),ensure_ascii=False)+";\n"
script+="var canvas=app.graphicsDevice.canvas;canvas.id='app-canvas';var mount=document.createElement('div');mount.id='teahouse-interface';mount.innerHTML="+json.dumps(markup,ensure_ascii=False)+";document.body.appendChild(mount);\n"
script+="var style=document.createElement('style');style.textContent="+json.dumps(css,ensure_ascii=False)+";style.textContent=style.textContent.replaceAll('assets/dim-sum-atlas.png',window.TEA_ASSET_URLS['assets/dim-sum-atlas.png']);document.head.appendChild(style);\n"
for name in parts:script+='\n'+(BASE/name).read_text(encoding='utf-8')+'\n'
script+='\n};\n'
for name in ['explore-menu.png','explore-trolley.png']:
    script=script.replace('assets/'+name,'data:image/png;base64,'+base64.b64encode((BASE/'assets'/name).read_bytes()).decode('ascii'))
destination=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else OUT/'tea-stack-experience.js'
destination.parent.mkdir(parents=True,exist_ok=True);destination.write_text(script,encoding='utf-8')
print(json.dumps({'script':str(destination),'bytes':len(script.encode('utf-8')),'assets':len(mapping)},ensure_ascii=False))
