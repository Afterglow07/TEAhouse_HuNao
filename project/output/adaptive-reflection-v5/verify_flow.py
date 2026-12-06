from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).resolve().parent
URL='http://127.0.0.1:8126/output/adaptive-reflection-v5/playcanvas-static/index.html?v=reflection-5'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':1280,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(URL,wait_until='networkidle',timeout=120000);page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled')
 def order(i):
  point=page.evaluate("""(pos)=>{var a=[[-.29,-.03,.017],[.29,.19,.017],[.29,-.23,.017]],s=teahouse.camera.camera.worldToScreen(TeaMenuBook.root.getWorldTransform().transformPoint(new pc.Vec3(...a[pos])));return {x:s.x,y:s.y};}""",i)
  page.mouse.click(point['x'],point['y']);page.wait_for_function('(i)=>TeaMenuBook.diagnostics.selected===i',arg=i)
  page.locator('#book-order').click()
  assert page.locator('#visit-next').is_disabled()
  page.wait_for_function('!TeaVisit.state.busy&&teahouse.foodState.orderArrived',timeout=20000)
 order(0);assert page.evaluate('TeaVisit.state.step===1&&TeaVisit.state.menuCount===1')
 assert page.locator('#visit-more').is_visible() and page.locator('#visit-next').is_enabled()
 page.screenshot(path=str(OUT/'qa/menu-continue-or-next.png'))
 first=page.evaluate('teahouse.foodState.tableDishes[0]')
 page.locator('#visit-more').click();page.wait_for_function('TeaMenuBook.diagnostics.settled');order(1)
 assert page.evaluate('TeaVisit.state.menuCount')==2 and page.evaluate('teahouse.foodState.tableDishes[0]')==first
 page.locator('#visit-next').click();page.wait_for_function('teahouse.foodState.trolleyTime===1&&teahouse.foodState.trolleyActive')
 page.locator('#trolley-take').click();page.wait_for_timeout(1500)
 for i in [2,3]:
  page.locator('#trolley-choices button[data-food="'+str(i)+'"]').click();page.locator('#trolley-take').click();assert page.locator('#visit-next').is_disabled()
  page.wait_for_function('!TeaVisit.state.busy&&teahouse.foodState.servingTime===1')
  if i==2:
   assert page.evaluate('TeaVisit.state.step')==2
   page.screenshot(path=str(OUT/'qa/cart-continue-or-next.png'));page.locator('#visit-more').click()
 assert page.evaluate('TeaVisit.state.cartCount')==2 and page.evaluate('teahouse.foodState.tableCount')==4
 page.locator('#visit-next').click();page.locator('[data-difference="choice"]').click();page.locator('#visit-next').click();page.locator('#visit-next').click()
 assert page.evaluate('TeaVisit.state.step')==5
 assert '菜单点单 2 份' in page.locator('#visit-result').inner_text() and '推车取点 2 份' in page.locator('#visit-result').inner_text()
 page.screenshot(path=str(OUT/'qa/four-serving-outcome.png'))
 assert not errors,errors
 (OUT/'qa/flow-verification.json').write_text(json.dumps({'twoMenuOrders':True,'twoCartOrders':True,'noAutoAdvance':True,'inFlightAdvanceDisabled':True,'previousDishesRetained':True,'summaryUsesActualCounts':True,'errors':errors},indent=2),encoding='utf-8')
 b.close();print('Repeated guided orders and adaptive final summary passed.')
