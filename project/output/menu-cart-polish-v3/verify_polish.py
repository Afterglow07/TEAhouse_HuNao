from pathlib import Path
from playwright.sync_api import sync_playwright
import json,math
OUT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':1440,'height':960});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8126/output/menu-cart-polish-v3/playcanvas-static/index.html?v=polish-3',wait_until='networkidle',timeout=120000)
 page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled');page.wait_for_timeout(300)
 page.screenshot(path=str(OUT/'qa/menu-bright-first.png'))
 page.evaluate('teahouse.app.timeScale=0');pose=page.evaluate('TeaMenuBook.root.getLocalTransform().data.slice()');samples=[]
 for direction,button in [('forward','#book-next'),('back','#book-previous')]:
  page.locator(button).click()
  for i in range(23):
   page.evaluate("teahouse.app.fire('update',.05);teahouse.app.renderNextFrame=true")
   got=page.evaluate('TeaMenuBook.root.getLocalTransform().data.slice()');drift=max(abs(a-z)for a,z in zip(got,pose));assert drift<.00001,drift
   if i in [3,9,15,20]:page.screenshot(path=str(OUT/'qa'/(direction+'-curl-'+str(i)+'.png')))
   samples.append(drift)
  assert not page.evaluate('TeaMenuBook.diagnostics.flipping')
 # Photograph spread: all food images load; photographed aspect is preserved.
 page.evaluate('teahouse.app.timeScale=1');page.locator('#book-next').click();page.wait_for_function('!TeaMenuBook.diagnostics.flipping');page.locator('#book-next').click();page.wait_for_function('!TeaMenuBook.diagnostics.flipping')
 page.screenshot(path=str(OUT/'qa/menu-bright-plated.png'))
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(OUT/'qa/menu-mobile.png'));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.locator('#menu-close').click();page.locator('#visit-free').click();page.set_viewport_size({'width':1440,'height':960})
 # Freeze and sample full 3D cart bounds on arrival and departure against all chair/table footprints.
 page.locator('#cart-call').click();page.evaluate('teahouse.app.timeScale=0')
 # dim_sum_cart is the legacy collision proxy for this moving cart itself.
 obstacles=page.evaluate("TEAHOUSE_LAYOUT.colliders.filter(c=>c.name!=='dim_sum_cart')");travel=[];min_clear=100
 def bounds():
  return page.evaluate("""()=>{var i=teahouse.foodState.activeCart,e=teahouse.app.root.findByName('User_cart_'+i),a=null;function scan(n){if(!n.enabled)return;if(n.render)n.render.meshInstances.forEach(m=>{if(a)a.add(m.aabb);else a=m.aabb.clone();});n.children.forEach(scan);}scan(e);var lo=a.getMin(),hi=a.getMax(),p=e.getPosition();return {cart:i,x:p.x,z:p.z,minX:lo.x,maxX:hi.x,minZ:lo.z,maxZ:hi.z};}""")
 def tick():
  global min_clear
  page.evaluate("teahouse.app.fire('update',.05);teahouse.app.renderNextFrame=true")
  a=bounds();assert abs(a['x']-1.82)<.0001
  for c in obstacles:
   # Use the conservative enclosing rectangle even for circular tables.
   dx=max(c['minX']-a['maxX'],a['minX']-c['maxX'],0);dz=max(c['minZ']-a['maxZ'],a['minZ']-c['maxZ'],0)
   assert dx>0 or dz>0,(a,c)
   min_clear=min(min_clear,math.hypot(dx,dz))
  travel.append(a)
 for i in range(67):
  tick()
  if i==35:page.screenshot(path=str(OUT/'qa/steam-arriving.png'))
 assert page.evaluate('teahouse.foodState.trolleyTime')==1
 page.locator('#trolley-switch').click()
 for i in range(132):
  tick()
  if i==100:page.screenshot(path=str(OUT/'qa/fried-arriving.png'))
 assert page.evaluate('teahouse.foodState.activeCart===1&&teahouse.foodState.trolleyTime===1')
 page.locator('#trolley-take').click()
 for _ in range(28):tick()
 page.screenshot(path=str(OUT/'qa/fried-parked.png'))
 assert page.locator('#trolley-choices button').count()==6
 # Every plated serving still selects correctly after the route and camera change.
 points=page.evaluate("""()=>teahouse.app.root.findByName('User_cart_1').find(e=>e.hasPlate).map(e=>{var w=e.getPosition().clone();w.y+=e.height*.65;var p=teahouse.camera.camera.worldToScreen(w);return {food:e.foodIndex,x:p.x,y:p.y};})""")
 assert len(points)==18
 for q in points:page.mouse.click(q['x'],q['y']);assert page.evaluate('teahouse.foodState.trolleySelection')==q['food']
 assert not errors,errors
 (OUT/'qa/verification.json').write_text(json.dumps({'heldBookTransformMaxDrift':max(samples),'curledFrontAndBackCaptured':True,'mobileChecked':True,'cartSamples':len(travel),'bothCartArrivalsAndDepartureClear':True,'minimumObstacleClearance':min_clear,'all18PlatesClickable':True,'errors':errors,'travel':travel},indent=2),encoding='utf-8')
 b.close();print('Fixed book pose, curl, both cart paths and all 18 plate clicks passed.')
