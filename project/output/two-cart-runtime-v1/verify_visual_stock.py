from playwright.sync_api import sync_playwright
from pathlib import Path
import json,sys
sys.stdout.reconfigure(encoding="utf-8")
OUT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel="msedge")
 page=b.new_page(viewport={"width":1440,"height":960});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
 page.goto("http://127.0.0.1:8126/output/two-cart-runtime-v1/playcanvas-static/index.html?cart=1&v=visual-final-3",wait_until="networkidle",timeout=120000)
 page.wait_for_function("window.teahouse&&teahouse.foodState.ready&&teahouse.foodState.trolleyTime===1",timeout=120000)
 page.locator("#trolley-take").click();page.wait_for_timeout(1500)
 baskets=page.evaluate("""()=>teahouse.app.root.find(e=>e.name==='Standard_bamboo_basket').map(e=>({mesh:e.render.meshInstances[0].mesh.id,parent:e.parent.foodIndex,p:[e.getPosition().x,e.getPosition().y,e.getPosition().z]}))""")
 assert len(baskets)==36 and len(set(x["mesh"] for x in baskets))==1
 for i in range(6):
  parts=sorted([x for x in baskets if x["parent"]==i],key=lambda x:x["p"][1])
  assert len(parts)==6
  for a,z in zip(parts,parts[1:]):assert abs(z["p"][1]-a["p"][1]-.094)<.0001
 page.screenshot(path=str(OUT/"qa/final-steamed-native.png"))
 page.locator("#trolley-switch").click();page.wait_for_function("teahouse.foodState.activeCart===1&&teahouse.foodState.trolleyTime===1&&!teahouse.foodState.switching")
 page.locator("#trolley-take").click();page.wait_for_timeout(500)
 plates=page.evaluate("""()=>teahouse.app.root.find(e=>e.name.startsWith('Trolley_stack_')&&e.children.some(c=>c.hasPlate)).map(e=>({count:e.children.filter(c=>c.hasPlate&&c.enabled).length,indices:e.children.map(c=>c.foodIndex)}))""")
 assert len(plates)==6 and all(p["count"]==3 for p in plates)
 page.screenshot(path=str(OUT/"qa/final-fried-native.png"))
 # Exhaust one plated dish while keeping other five stocks and served dishes.
 for turn in range(3):
  if turn:page.locator("#trolley-another").click()
  page.locator('#trolley-choices button[data-food="6"]').click();page.locator("#trolley-take").click();page.wait_for_function("teahouse.foodState.servingTime===1")
 page.locator("#trolley-another").click();assert page.locator('#trolley-choices button[data-food="6"]').is_disabled()
 assert page.evaluate("teahouse.foodState.counts.slice(7).every(n=>n===3)")
 page.locator("#trolley-return").click()
 page.set_viewport_size({"width":390,"height":844})
 page.locator("#cart-call").click();page.wait_for_function("teahouse.foodState.activeCart===0&&teahouse.foodState.trolleyTime===1")
 page.locator("#trolley-take").click();page.wait_for_timeout(1400);page.screenshot(path=str(OUT/"qa/final-mobile-steamed.png"))
 assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
 page.locator("#trolley-switch").click();page.wait_for_function("teahouse.foodState.activeCart===1&&teahouse.foodState.trolleyTime===1&&!teahouse.foodState.switching")
 page.locator("#trolley-take").click();page.wait_for_timeout(500);page.screenshot(path=str(OUT/"qa/final-mobile-fried.png"))
 assert page.locator("#trolley-switch").is_visible()
 assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
 assert not errors,errors
 (OUT/"qa/geometry-stock-mobile.json").write_text(json.dumps({"sameBasketMesh":True,"sixAlignedStacks":True,"visiblePlatesPerKind":3,"exhaustedKindDisabled":True,"otherKindsUnaffected":True,"mobileNoHorizontalOverflow":True,"errors":errors},ensure_ascii=False,indent=2),encoding="utf-8")
 b.close()
 print("Geometry, visible inventory, exhaustion, mobile passed.")

