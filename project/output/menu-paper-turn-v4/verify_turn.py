from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).resolve().parent
URL='http://127.0.0.1:8126/output/menu-paper-turn-v4/playcanvas-static/index.html?v=paper-4'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':1280,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(URL,wait_until='networkidle',timeout=120000);page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 page.evaluate('teahouse.app.timeScale=0');page.locator('#visit-next').click()
 assert page.locator('#book-next').is_disabled()
 page.keyboard.press('ArrowRight');assert page.evaluate('TeaMenuBook.diagnostics.spread')==0
 depths=[];screens=[]
 def tick(dt=.1):
  page.evaluate('(dt)=>{teahouse.app.fire("update",dt);teahouse.app.renderNextFrame=true;}',dt)
  depth=page.evaluate("""()=>{var view=new pc.Mat4().copy(teahouse.camera.getWorldTransform()).invert(),max=-Infinity,ndcX=0,ndcY=0,tan=Math.tan(teahouse.camera.camera.fov*Math.PI/360),aspect=innerWidth/innerHeight;function scan(e){if(!e.enabled)return;if(e.render)e.render.meshInstances.forEach(mi=>{var a=mi.mesh.aabb,m=new pc.Mat4().mul2(view,e.getWorldTransform());for(var i=0;i<8;i++){var h=a.halfExtents,c=a.center,q=m.transformPoint(new pc.Vec3(c.x+(i&1?h.x:-h.x),c.y+(i&2?h.y:-h.y),c.z+(i&4?h.z:-h.z)));max=Math.max(max,q.z);ndcX=Math.max(ndcX,Math.abs(q.x)/(-q.z*tan*aspect));ndcY=Math.max(ndcY,Math.abs(q.y)/(-q.z*tan));}});e.children.forEach(scan);}scan(TeaMenuBook.root);return {depth:-max,x:ndcX,y:ndcY};}""")
  depths.append(depth["depth"]);screens.append(depth);assert depth["depth"]>.139,depth;assert depth["x"]<.921 and depth["y"]<.891,depth
 for i in range(15):
  tick()
  if i in [1,4,7,12]:page.screenshot(path=str(OUT/'qa'/('pickup-'+str(i)+'.png')))
 assert page.evaluate('TeaMenuBook.diagnostics.settled')
 for direction,button in [('forward','#book-next'),('back','#book-previous')]:
  page.locator(button).click()
  for i in range(23):
   tick(.05)
   if i in [3,7,10,13,17,21]:page.screenshot(path=str(OUT/'qa'/(direction+'-flip-'+str(i)+'.png')))
  assert not page.evaluate('TeaMenuBook.diagnostics.flipping')
 assert page.evaluate('TeaMenuBook.diagnostics.spread')==0
 # Extreme zoom/tilt and mobile frames must also stay clear of the near plane.
 page.mouse.move(640,460);page.mouse.wheel(0,-1200);page.mouse.move(640,450);page.mouse.down();page.mouse.move(900,650,steps=6);page.mouse.up()
 page.locator('#book-next').click()
 for _ in range(23):tick()
 page.screenshot(path=str(OUT/'qa/zoomed-tilted.png'))
 page.set_viewport_size({'width':390,'height':844});page.locator('#book-previous').click()
 for _ in range(23):tick()
 page.screenshot(path=str(OUT/'qa/mobile-menu.png'))
 # Reopen at the standard pose; use physical page clicks for repeated orders.
 page.locator('#menu-close').click()
 for _ in range(8):tick()
 page.set_viewport_size({'width':1280,'height':900});page.evaluate('teahouse.app.timeScale=1');page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled')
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
 assert '菜单点单 2 份、推车取点 2 份' in page.locator('#visit-result').inner_text()
 page.screenshot(path=str(OUT/'qa/four-serving-outcome.png'))
 assert not errors,errors
 (OUT/'qa/flow-verification.json').write_text(json.dumps({'pickupLocksEarlyFlip':True,'forwardAndBack':True,'minDepth':min(depths),'fitsViewportAllPhases':True,'zoomAndTiltChecked':True,'mobileChecked':True,'twoMenuOrders':True,'twoCartOrders':True,'noAutoAdvance':True,'inFlightAdvanceDisabled':True,'previousDishesRetained':True,'summaryUsesActualCounts':True,'errors':errors},indent=2),encoding='utf-8')
 b.close();print('Pickup/flip phases, camera clearance and repeated guided orders passed.')
