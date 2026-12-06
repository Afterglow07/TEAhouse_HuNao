from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':1440,'height':960});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8126/output/guided-experience-v1/playcanvas-static/index.html?cart=1&v=all-plates',wait_until='networkidle',timeout=120000)
 page.wait_for_function('window.teahouse&&teahouse.foodState.ready&&teahouse.foodState.trolleyTime===1',timeout=120000)
 page.locator('#trolley-switch').click();page.wait_for_function('teahouse.foodState.activeCart===1&&teahouse.foodState.trolleyTime===1&&!teahouse.foodState.switching');page.locator('#trolley-take').click();page.wait_for_timeout(1600)
 points=page.evaluate("""()=>teahouse.app.root.findByName('User_cart_1').find(e=>e.hasPlate).map(e=>{var w=e.getPosition().clone();w.y+=e.height*.65;var s=teahouse.camera.camera.worldToScreen(w);return {id:e.getGuid(),index:e.foodIndex,slot:e.servingSlot,x:s.x,y:s.y};})""")
 assert len(points)==18;report=[]
 for point in points:
  page.mouse.click(point['x'],point['y']);page.wait_for_timeout(50)
  actual=page.evaluate('teahouse.foodState.trolleySelection');assert actual==point['index'],(point,actual)
  assert page.locator('#trolley-title').inner_text().startswith('已选')
  report.append(point)
 # Take the leftmost plate, rather than silently taking the rightmost of its kind.
 point=next(x for x in points if x['index']==10 and x['slot']==0)
 page.mouse.click(point['x'],point['y']);page.locator('#trolley-take').click();page.wait_for_function('teahouse.foodState.servingTime===1')
 assert page.evaluate('teahouse.foodState.tableDishes.at(-1).id')==point['id']
 assert not errors,errors
 (OUT/'qa/all-plate-clicks.json').write_text(json.dumps({'clicked':report,'clickedPlateActuallyServed':True,'errors':errors},indent=2),encoding='utf-8')
 b.close();print('All 18 plates show dish names; clicked left plate is served.')
