from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge')
 page=b.new_page(viewport={'width':1440,'height':960});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8126/output/fried-cart-rack-v2/playcanvas-static/index.html?cart=1&v=rack-qa',wait_until='networkidle',timeout=120000)
 page.wait_for_function('window.teahouse&&teahouse.foodState.ready&&teahouse.foodState.trolleyTime===1',timeout=120000)
 page.locator('#trolley-switch').click();page.wait_for_function('teahouse.foodState.activeCart===1&&teahouse.foodState.trolleyTime===1&&!teahouse.foodState.switching')
 page.locator('#trolley-take').click();page.wait_for_timeout(1600)
 geometry=page.evaluate("""()=>{
 const app=teahouse.app,cart=app.root.findByName('User_cart_1');
 const plates=cart.find(e=>e.hasPlate).map(e=>{let p=e.getPosition();let a=null;e.meshes().forEach(m=>{if(a)a.add(m.aabb);else a=m.aabb.clone();});return {id:e.getGuid(),food:e.foodIndex,p:[p.x,p.y,p.z],min:[a.getMin().x,a.getMin().y,a.getMin().z],max:[a.getMax().x,a.getMax().y,a.getMax().z]};});
 const shelves=cart.find(e=>e.name.startsWith('Bearing_shelf_')).map(e=>({name:e.name,top:e.render.meshInstances[0].aabb.getMax().y}));
 return {plates,shelves};}""")
 plates=geometry['plates'];shelves=geometry['shelves'];assert len(plates)==18 and len(shelves)==3
 for food in range(6,12):
  a=[x for x in plates if x['food']==food];assert len(a)==3
  assert max(x['p'][1] for x in a)-min(x['p'][1] for x in a)<.0001
  assert len(set(round(x['p'][0],3) for x in a))==3
 for a in plates:
  assert min(abs(a['min'][1]-s['top']) for s in shelves)<.006,('unsupported',a)
  above=[s['top']-.014 for s in shelves if s['top']>a['p'][1]+.01]
  if above:assert min(above)-a['max'][1]>.10,('headroom',a)
 for i,a in enumerate(plates):
  for z in plates[i+1:]:
   overlap=all(min(a['max'][k],z['max'][k])-max(a['min'][k],z['min'][k])>.001 for k in range(3))
   assert not overlap,('plate collision',a,z)
 page.screenshot(path=str(OUT/'qa/rack-desktop.png'))
 # Actual take/cancel restores the plate to its own horizontal berth.
 before=page.evaluate('teahouse.foodState');pos=before['stacks'][6]['topPosition'];guid=before['stacks'][6]['topId']
 page.locator('#trolley-choices button[data-food="6"]').click();page.locator('#trolley-take').click();page.wait_for_function('teahouse.foodState.servingTime===1')
 page.locator('#trolley-return').click();page.wait_for_timeout(300)
 # Served food stays on the table; the two remaining plates keep their original positions.
 remain=page.evaluate("teahouse.app.root.findByName('Trolley_stack_turnip-cake').children.filter(e=>e.hasPlate).map(e=>[e.getPosition().x,e.getPosition().y,e.getPosition().z])")
 assert len(remain)==2 and all(abs(x[1]-pos[1])<.0001 for x in remain)
 page.set_viewport_size({'width':390,'height':844});page.locator('#cart-call').click();page.wait_for_function('teahouse.foodState.trolleyTime===1')
 page.locator('#trolley-switch').click();page.wait_for_function('teahouse.foodState.activeCart===1&&teahouse.foodState.trolleyTime===1&&!teahouse.foodState.switching')
 page.locator('#trolley-take').click();page.wait_for_timeout(1200);page.screenshot(path=str(OUT/'qa/rack-mobile.png'))
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 (OUT/'qa/rack-geometry.json').write_text(json.dumps({'flatPlates':18,'bearingShelves':3,'noPlateCollision':True,'headroomAboveFood':True,'remainingPlatesKeepBerths':True,'mobileNoOverflow':True,'geometry':geometry,'errors':errors},indent=2),encoding='utf-8')
 b.close();print('Rack support, clearance, collision, serving, mobile passed.')
