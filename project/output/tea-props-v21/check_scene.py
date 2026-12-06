from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
O=Path(__file__).resolve().parent;sys.stdout.reconfigure(encoding='utf-8')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);pg=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto('http://127.0.0.1:8132/output/tea-props-v21/playcanvas-static/index.html?v=props-21',wait_until='networkidle',timeout=120000);pg.wait_for_function('window.TeaOpening&&TeaOpening.ready&&window.TeaDecorAssets&&window.teahouse&&teahouse.foodState.ready',timeout=150000)
 pg.locator('#opening-enter').click();pg.wait_for_function('!TeaOpening.active');pg.locator('#visit-free').click();pg.evaluate('teahouse.teleport(1.82,-.5,0,-12)');pg.wait_for_timeout(300);pg.screenshot(path=str(O/'qa/new-room.png'))
 pg.evaluate('teahouse.teleport(.30,1.30,0,-48)');pg.wait_for_timeout(300);pg.screenshot(path=str(O/'qa/new-table.png'))
 pg.evaluate('teahouse.teleport(1.8,-4.7,0,-2)');pg.wait_for_timeout(300);pg.screenshot(path=str(O/'qa/new-cabinet.png'))
 pg.evaluate('teahouse.teleport(3.45,1.35,-90,-18)');pg.wait_for_timeout(300);pg.screenshot(path=str(O/'qa/new-plant.png'))
 data=pg.evaluate('''()=>{let seen=new Set(),g=[],old=[];function walk(e){if(!e.enabled)return;if(e.render&&e.render.meshInstances){e.render.meshInstances.forEach(m=>{if(!seen.has(m.mesh.id)){seen.add(m.mesh.id);g.push({name:e.name,tri:m.mesh.primitive[0].count/3})}});if(/^(teapot_|tea_cup_|tea_liquor_|tea_tray_|plant_)/.test(e.name))old.push(e.name);}e.children.forEach(walk)}walk(teahouse.root);return {items:TeaDecorAssets.diagnostics(),newProps:TeaDecorAssets.newProps.map(i=>({id:i.id,name:i.node.name,box:i.meshes.map(m=>({min:m.aabb.getMin().toString(),max:m.aabb.getMax().toString(),meshId:m.mesh.id,material:m.material.name,texture:!!m.material.diffuseMap}))})),uniqueBaseGeometry:g.sort((a,b)=>b.tri-a.tri).slice(0,15),oldVisible:old,performance:teahouse.performance}}''')
 data['errors']=errors;(O/'qa/scene-inspection.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'errors':errors,'oldVisible':data['oldVisible'],'props':len(data['newProps']),'highest':data['uniqueBaseGeometry']},ensure_ascii=False));b.close()
