from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8126/output/curiosity-visit-v6/playcanvas-static/index.html?v=curiosity-6',wait_until='networkidle',timeout=120000);page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 page.locator('[data-plan="7"]').click();page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled')
 pt=page.evaluate('''()=>{var s=teahouse.camera.camera.worldToScreen(TeaMenuBook.root.getWorldTransform().transformPoint(new pc.Vec3(-.29,-.03,.017)));return {x:s.x,y:s.y};}''');page.mouse.click(pt['x'],pt['y']);page.wait_for_function('TeaMenuBook.diagnostics.selected===0');page.locator('#book-order').click();page.wait_for_function('!TeaVisit.state.busy&&teahouse.foodState.orderArrived')
 page.locator('#visit-next').click();page.wait_for_function('teahouse.foodState.trolleyTime===1');page.locator('#trolley-take').click();page.wait_for_timeout(1500);page.locator('#trolley-choices button[data-food="2"]').click();page.locator('#trolley-take').click();page.wait_for_function('!TeaVisit.state.busy&&teahouse.foodState.servingTime===1');page.locator('#visit-next').click();page.locator('[data-feeling="0"]').click();page.locator('#visit-next').click();page.locator('[data-story="carts"]').click();page.locator('#visit-next').click()
 before=page.evaluate('teahouse.camera.getPosition().toArray()');page.locator('#visit-question').press_sequentially('wasd');page.locator('#visit-save-question').click();assert 'q=wasd' in page.locator('.visit-search').get_attribute('href');assert page.evaluate('teahouse.camera.getPosition().toArray()')==before
 page.locator('#visit-question').fill('为什么推车要开盖？');page.locator('#visit-save-question').click();assert '为什么推车要开盖' in page.locator('.visit-search').inner_text()
 page.locator('#visit-next').click();page.locator('#explore-close').click();page.locator('#visit-resume').click();assert 'wasd' not in page.locator('.visit-search').get_attribute('href')
 assert page.evaluate('TeaVisit.state.menuCount===1&&TeaVisit.state.cartCount===1');assert not errors,errors
 page.screenshot(path=str(OUT/'qa/mobile-completed.png'))
 page.goto('http://127.0.0.1:8126/playcanvas-shell/index.html?v=curiosity-6',wait_until='networkidle',timeout=120000);page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000);assert page.locator('[data-plan="0"]').is_visible();assert page.locator('#visit-title').inner_text()=='你本来只想\n点一笼。';page.screenshot(path=str(OUT/'qa/source-entry-mobile.png'))
 (OUT/'qa/mobile-verification.json').write_text(json.dumps({'mobileRealMenuAndCart':True,'questionTypingDoesNotMoveCamera':True,'searchUsesSavedPersonalQuestion':True,'sourceEntryLoaded':True,'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
 b.close();print('Mobile real order path, personal search, keyboard isolation and source entry passed.')
