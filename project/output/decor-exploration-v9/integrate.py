from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'playcanvas-shell';OUT=Path(__file__).resolve().parent
def mod(name,old,new,count=1):
 p=BASE/name;s=p.read_text(encoding='utf-8');assert old in s,(name,old[:70]);p.write_text(s.replace(old,new,count),encoding='utf-8')
mod('index.html','<script src="viewer.js','<script src="decor-content.js"></script>\n<script src="decor-exploration.js"></script>\n<script src="decor-assets.js"></script>\n<script src="viewer.js')
mod('index.html','</head>','<link rel="stylesheet" href="decor-exploration.css">\n</head>')
mod('index.html','tables-8','decor-9',100)
mod('viewer.js','var exploring = false;','var exploring = false;\n  var movementFrames=[];')
mod('viewer.js','dt = Math.min(dt, 0.1);',"if(keys.KeyW||keys.KeyS||keys.KeyA||keys.KeyD){movementFrames.push(dt*1000);if(movementFrames.length>300)movementFrames.shift();}\n    dt = Math.min(dt, 0.1);")
mod('viewer.js',"if(!clicked||!ready||open||orderActive||exploring)return;", "if(!clicked||!ready||open||orderActive||exploring)return;\n    if(document.body.classList.contains('free-roam')&&!trolleyActive&&window.TeaDecorAssets&&TeaDecorAssets.pick(e.clientX,e.clientY))return;")
mod('viewer.js',"if (exploring) return;", "if (exploring||e.target.closest('input,textarea,button,a,select')) return;")
mod('viewer.js',"  function setOpen(v) {", "  document.addEventListener('teahouse:decor-open',function(){keys={};drag=null;exploring=true;requestRender();});\n  document.addEventListener('teahouse:decor-close',function(){keys={};drag=null;exploring=!!(window.TeaExploration&&TeaExploration.active);requestRender();});\n  document.addEventListener('teahouse:walk',function(e){if(!exploring&&!open&&!orderActive&&!trolleyActive){keys[e.detail.code]=!!e.detail.down;requestRender();}});\n  window.addEventListener('blur',function(){keys={};drag=null;});\n  function setOpen(v) {")
mod('viewer.js','    makeFoodProps();',"    makeFoodProps();\n    window.createTeaDecor({app:app,root:root,camera:camera}).catch(function(e){console.error(e);document.dispatchEvent(new CustomEvent('teahouse:decor-error'));});")
mod('viewer.js','foodGeometry:foodFactory&&foodFactory.geometryStats()',"movementFrames:movementFrames.slice(),drawCalls:app.stats.drawCalls.total,triangles:app.stats.frame.triangles,foodGeometry:foodFactory&&foodFactory.geometryStats()")
mod('table-visit.js',"var ready=false,busy=false,station=null,reading=false;","var ready=false,busy=false,station=null,reading=false,free=false,decorReady=false;")
mod('table-visit.js',"document.body.appendChild(panel);document.body.classList.add('table-visit');", """document.body.appendChild(panel);document.body.classList.add('table-visit');
 var freeButton=document.createElement('button');freeButton.id='visit-free';freeButton.textContent='自由探索店面';panel.querySelector('.visit-actions').appendChild(freeButton);
 var bar=document.createElement('aside');bar.id='free-toolbar';bar.hidden=true;bar.innerHTML='<p>自由探索 · WASD / 方向键走动，拖动环顾；点击陈设看知识。</p><button id="free-tables">回到点单体验</button><button id="free-notes">我的发现</button>';document.body.appendChild(bar);
 var controls=document.createElement('nav');controls.id='walk-controls';controls.setAttribute('aria-label','移动方向');controls.hidden=true;controls.innerHTML='<button data-walk="KeyW" aria-label="前进">前</button><button data-walk="KeyA" aria-label="向左">左</button><button data-walk="KeyS" aria-label="后退">后</button><button data-walk="KeyD" aria-label="向右">右</button>';document.body.appendChild(controls);
 function setFree(on){if(busy)return;if(window.TeaExploration&&TeaExploration.active)document.getElementById('explore-close').click();if(window.TeaDishKnowledge&&TeaDishKnowledge.active)TeaDishKnowledge.close();if(on&&station)emit('teahouse:station-request',{station:station});free=on;document.body.classList.toggle('free-roam',on);render();}
 freeButton.onclick=function(){setFree(true);};document.getElementById('free-tables').onclick=function(){setFree(false);};document.getElementById('free-notes').onclick=function(){emit('teahouse:explore-request',{tab:'notebook'});};
 controls.querySelectorAll('button').forEach(function(b){function signal(on){emit('teahouse:walk',{code:b.dataset.walk,down:on});}b.onpointerdown=function(e){b.setPointerCapture(e.pointerId);signal(true);};b.onpointerup=b.onpointercancel=b.onlostpointercapture=function(){signal(false);};});
 document.addEventListener('teahouse:decor-ready',function(){decorReady=true;render();});
 document.addEventListener('teahouse:decor-error',function(){freeButton.textContent='陈设加载失败，请刷新重试';});
""")
mod('table-visit.js',"function render(){", "function render(){\n  panel.hidden=free;bar.hidden=!free||reading;controls.hidden=!free||reading;freeButton.disabled=!ready||!decorReady||busy;")
mod('table-visit.js',"get state(){return{ready:ready,busy:busy", "get state(){return{free:free,decorReady:decorReady,ready:ready,busy:busy")
mod('menu-exploration.js','    persist();\n  }\n  function open',"    persist();\n    document.dispatchEvent(new CustomEvent('teahouse:notebook-render',{detail:{tab:tab}}));\n  }\n  function open")
mod('menu-exploration.js','record.value=content;',"record.value=content+(window.TeaDecorKnowledge?TeaDecorKnowledge.exportText():'');")
mod('menu-exploration.js',"(state.saved.length+state.snapshots.length)+' 条发现", "(state.saved.length+state.snapshots.length+(window.TeaDecorKnowledge?TeaDecorKnowledge.discoveries.length:0))+' 条发现")
mod('table-visit.css','#visit-guide [hidden]{display:none!important}', '#visit-guide[hidden],#visit-guide [hidden]{display:none!important}')
shutil.copy2(ROOT/'output/table-experiences-v8/models-all.json',OUT/'models-all.json')
script=(ROOT/'output/table-experiences-v8/build_native.py').read_text(encoding='utf-8').replace('output/table-experiences-v8','output/decor-exploration-v9').replace('"food-knowledge.css"]','"food-knowledge.css","decor-exploration.css"]').replace('"table-visit.js","viewer.js"','"table-visit.js","decor-content.js","decor-exploration.js","decor-assets.js","viewer.js"')
anchor='(OUT/"playcanvas-assets-local.json").write_text'
insert='''# Independently decoded new containers preserve their embedded PBR textures.
for i,item in enumerate(json.loads((OUT/"model-inventory.json").read_text(encoding="utf-8"))):
 aid=9300000+i;dest=BUILD/"decor-models"/item["file"];dest.parent.mkdir(exist_ok=True);shutil.copy2(OUT/"models"/item["file"],dest)
 config["assets"][str(aid)]={"id":aid,"name":"Decor-"+item["id"],"type":"container","preload":False,"data":{},"file":{"url":"decor-models/"+item["file"],"filename":item["file"],"size":dest.stat().st_size,"hash":hashlib.md5(dest.read_bytes()).hexdigest()}}
 mapping["../output/decor-exploration-v9/models/"+item["file"]]=aid
tile_key="../output/teahouse-decor-references-v2-20261203/02-花砖材质-无需建模/08-花阶砖-平铺材质.png"
shutil.copy2(ROOT/"output/teahouse-decor-references-v2-20261203/02-花砖材质-无需建模/08-花阶砖-平铺材质.png",BUILD/"decor-models/tile.png")
'''
assert anchor in script;script=script.replace(anchor,insert+anchor,1)
script=script.replace('window.TEA_MATERIAL_BINDINGS="+json.dumps', 'window.TEA_ASSET_URLS["+json.dumps(tile_key)+"]="+json.dumps("decor-models/tile.png")+";\\nwindow.TEA_MATERIAL_BINDINGS="+json.dumps')
(OUT/'build_native.py').write_text(script,encoding='utf-8')
print('Integrated asset loading, free exploration and personal discoveries.')
