from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding="utf-8")
OUT=Path(__file__).resolve().parent
report={"trolley":[],"menu":[]}
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,channel="msedge",args=["--enable-webgl","--ignore-gpu-blocklist"])
 page=browser.new_page(viewport={"width":1440,"height":960});errors=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 page.goto(sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8126/playcanvas-shell/index.html?v=two-carts-test",wait_until="networkidle",timeout=120000)
 page.wait_for_function("window.teahouse&&teahouse.foodState.ready",timeout=120000)
 def state():return page.evaluate("teahouse.foodState")
 def stable(before,after):
  assert after["tableDishes"][:len(before["tableDishes"])]==before["tableDishes"],"Previous dishes changed"
 def wait_cart(c):
  page.wait_for_function("(c)=>teahouse.foodState.activeCart===c&&!teahouse.foodState.switching&&teahouse.foodState.trolleyTime===1",arg=c,timeout=25000)
 def open_choices():
  page.locator("#trolley-take").click()
  page.wait_for_function("teahouse.foodState.trolleyOpened")
  page.wait_for_timeout(1400)
 page.locator("#cart-call").click();wait_cart(0);open_choices()
 assert page.locator("#trolley-choices button").count()==6
 initial=state()["counts"]
 for i in range(12):
  if i==6:
   page.locator("#trolley-switch").click();wait_cart(1);open_choices()
   assert page.locator("#trolley-choices button").count()==6
  if i not in [0,6]:page.locator("#trolley-another").click()
  before=state();top=before["stacks"][i]["topId"]
  page.locator('#trolley-choices button[data-food="'+str(i)+'"]').click()
  page.locator("#trolley-take").click()
  page.wait_for_function("teahouse.foodState.servingTime===1",timeout=15000)
  after=state();stable(before,after)
  assert after["tableCount"]==i+1 and after["tableDishes"][-1]["id"]==top
  assert after["counts"][i]==before["counts"][i]-1
  assert all(after["counts"][j]==before["counts"][j] for j in range(12) if j!=i)
  if i==6:assert after["tableDishes"][-1]["container"]=="plate"
  report["trolley"].append({"food":i,"sameGuidMoved":True,"count":after["tableCount"],"otherStockUnchanged":True,"oldDishesStable":True})
  if i in [2,5,6,11]:page.screenshot(path=str(OUT/"qa"/("table-"+str(i+1)+".png")))
 # In-progress cancellation returns the identical serving and inventory.
 page.locator("#trolley-another").click();before=state();page.locator('#trolley-choices button[data-food="6"]').click();page.locator("#trolley-take").click();page.locator("#trolley-return").click()
 after=state();assert after["counts"]==before["counts"] and after["tableDishes"]==before["tableDishes"]
 report["cancelRestoresInventoryAndTable"]=True
 # Both carts preserve stock after leaving and revisiting.
 page.locator("#cart-call").click();wait_cart(0);open_choices()
 assert state()["counts"]==after["counts"]
 page.locator("#trolley-return").click()
 # Test the physical menu across all four spreads and both serving types.
 for i in range(12):
  page.locator("#menu-approach").click();page.keyboard.press("E")
  page.wait_for_function("Math.abs(TeaMenuBook.root.getLocalPosition().z+1)<.001",timeout=15000)
  page.wait_for_timeout(350)
  for _ in range(i//3):
   page.locator("#book-next").click();page.wait_for_function("!TeaMenuBook.diagnostics.flipping")
  position=i%3
  point=page.evaluate("""(pos)=>{var pts=[[-.29,-.03,.017],[.29,.19,.017],[.29,-.23,.017]],v=new pc.Vec3(...pts[pos]);var world=TeaMenuBook.root.getWorldTransform().transformPoint(v);var s=teahouse.camera.camera.worldToScreen(world);return {x:s.x,y:s.y};}""",position)
  page.mouse.click(point["x"],point["y"])
  page.wait_for_function("(i)=>TeaMenuBook.diagnostics.selected===i",arg=i,timeout=5000)
  before=state();page.locator("#book-order").click();page.wait_for_function("teahouse.foodState.orderArrived",timeout=15000)
  after=state();stable(before,after);assert after["tableDishes"][-1]["index"]==i
  report["menu"].append({"food":i,"physicalPageClicked":True,"container":after["tableDishes"][-1]["container"]})
  page.locator("#order-return").click()
 # Exploration remains reachable after the new service.
 page.locator("#explore-launch").click();page.wait_for_selector("#explore-panel:not([hidden])")
 report["explorationStillAccessible"]=True
 report["finalCount"]=state()["tableCount"];report["errors"]=errors
 assert not errors,errors
 (OUT/"qa"/("verification-"+("native" if len(sys.argv)>1 else "local")+".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 browser.close()
 print(json.dumps(report,ensure_ascii=False))

