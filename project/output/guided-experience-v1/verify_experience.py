from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).resolve().parent
URL='http://127.0.0.1:8126/output/guided-experience-v1/playcanvas-static/index.html?v=guided-qa'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':1440,'height':960});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(URL,wait_until='networkidle',timeout=120000);page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 page.screenshot(path=str(OUT/'qa/01-start.png'))
 assert page.locator('#visit-next').is_visible() and not page.locator('#hud').is_visible()
 page.locator('#visit-next').click();page.wait_for_function('Math.abs(TeaMenuBook.root.getLocalPosition().z+1)<.001');page.wait_for_timeout(400)
 assert page.evaluate('TeaVisit.state.step')==1
 page.locator('#app-canvas').screenshot(path=str(OUT/'qa/compare-menu-source.png'),style="""#visit-guide,#hud,#hint,#hotspot,#menu-panel,#order-experience,#trolley-experience,#visit-resume{visibility:hidden!important}""")
 point=page.evaluate("""()=>{var v=TeaMenuBook.root.getWorldTransform().transformPoint(new pc.Vec3(-.29,-.03,.017));var s=teahouse.camera.camera.worldToScreen(v);return {x:s.x,y:s.y};}""")
 page.mouse.click(point['x'],point['y']);page.wait_for_function('TeaMenuBook.diagnostics.selected===0')
 page.locator('#book-order').click();page.wait_for_function('TeaVisit.state.menuDone',timeout=20000)
 assert page.evaluate('teahouse.foodState.tableCount')==1
 page.screenshot(path=str(OUT/'qa/02-menu-result.png'))
 page.locator('#visit-next').click();page.wait_for_function('teahouse.foodState.trolleyTime===1&&teahouse.foodState.trolleyActive')
 page.locator('#trolley-take').click();page.wait_for_timeout(1500);page.locator('#app-canvas').screenshot(path=str(OUT/'qa/compare-trolley-source.png'),style="""#visit-guide,#hud,#hint,#hotspot,#menu-panel,#order-experience,#trolley-experience,#visit-resume{visibility:hidden!important}""");page.locator('#trolley-choices button[data-food="1"]').click();page.locator('#trolley-take').click();page.wait_for_function('TeaVisit.state.cartDone',timeout=20000)
 assert page.evaluate('teahouse.foodState.tableCount')==2
 page.locator('#visit-next').click();page.wait_for_selector('#explore-panel:not([hidden])');assert page.evaluate('TeaVisit.state.step')==3
 assert page.locator('#visit-next').is_disabled()
 page.locator('#explore-slider').fill('68');page.locator('[data-difference="arrival"]').click();assert page.locator('#visit-next').is_enabled()
 page.screenshot(path=str(OUT/'qa/03-compare.png'))
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(OUT/'qa/03-mobile-compare.png'));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.set_viewport_size({'width':1440,'height':960})
 page.locator('#visit-next').click();assert page.evaluate('TeaVisit.state.step')==4
 assert '材料待补' not in page.locator('#explore-copy').inner_text()
 assert page.locator('#explore-copy a').count()==2
 page.screenshot(path=str(OUT/'qa/04-knowledge.png'))
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(OUT/'qa/04-mobile-knowledge.png'));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.set_viewport_size({'width':1440,'height':960})
 page.locator('#visit-next').click();assert page.evaluate('TeaVisit.state.step')==5
 assert page.evaluate("TeaExploration.state.saved.includes('arrival')&&TeaExploration.state.saved.includes('coexist')")
 assert page.evaluate('teahouse.foodState.tableCount')==2
 page.screenshot(path=str(OUT/'qa/05-outcome.png'))
 page.locator('#visit-next').click();assert page.locator('#explore-saved-list li').count()==2
 page.locator('#explore-close').click();page.locator('#visit-resume').click();assert page.evaluate('TeaVisit.state.step')==5
 # Repeat at mobile size, with an existing notebook: first-visit actions must still be real.
 page.set_viewport_size({'width':390,'height':844});page.reload(wait_until='networkidle');page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 assert page.evaluate('TeaVisit.state.step')==0
 page.screenshot(path=str(OUT/'qa/06-mobile-start.png'));assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.locator('#visit-free').click();assert page.locator('#hud').is_visible();page.locator('#visit-resume').click();assert page.locator('#visit-guide').is_visible()
 assert not errors,errors
 (OUT/'qa/flow.json').write_text(json.dumps({'realMenuThenTrolley':True,'comparisonRequiresChoice':True,'knowledgeHasTwoSources':True,'savedConclusion':True,'tableRetained':True,'freeAndResume':True,'priorNotebookDoesNotSkipActions':True,'mobileNoOverflow':True,'errors':errors},indent=2),encoding='utf-8')
 b.close();print('Guided experience completed through actual UI.')
