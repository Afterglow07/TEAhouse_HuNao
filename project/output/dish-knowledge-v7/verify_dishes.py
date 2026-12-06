from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).parent
URL='http://127.0.0.1:8126/output/dish-knowledge-v7/playcanvas-static/index.html?v=dish-7'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':1440,'height':960});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(URL,wait_until='networkidle',timeout=120000);page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 assert '同样吃点心' in page.locator('#visit-title').inner_text();assert page.locator('[data-plan]').count()==0
 assert page.locator('#dish-notebook').is_hidden();page.screenshot(path=str(OUT/'qa/restored-opening.png'))
 page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled')
 def select(position,index):
  pt=page.evaluate('''pos=>{var a=[[-.29,-.03,.017],[.29,.19,.017],[.29,-.23,.017]],s=teahouse.camera.camera.worldToScreen(TeaMenuBook.root.getWorldTransform().transformPoint(new pc.Vec3(...a[pos])));return {x:s.x,y:s.y};}''',position)
  page.mouse.click(pt['x'],pt['y']);page.wait_for_function('(i)=>TeaMenuBook.diagnostics.selected===i',arg=index)
 def capture(name):
  for w,h,label in [(1440,960,'desktop'),(768,1024,'tablet'),(390,844,'mobile')]:
   page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(250)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert page.locator('#dish-knowledge').evaluate('e=>e.scrollWidth<=e.clientWidth')
   page.screenshot(path=str(OUT/'qa'/f'{name}-{label}.png'))
  page.set_viewport_size({'width':1440,'height':960})
 links={}
 for spread in range(4):
  for pos in range(3):
   i=spread*3+pos;select(pos,i);page.locator('#book-knowledge').click()
   assert page.evaluate('TeaDishKnowledge.selected')==i
   assert page.locator('#dish-table-list').is_hidden()
   urls=page.locator('.dish-sources>a').evaluate_all('es=>es.map(e=>e.href)')
   assert urls and all('zhihu.com/' in u and '/search?' not in u for u in urls)
   links[i]=urls
   if i==0:capture('menu-dish-preview')
   page.keyboard.press('Escape');assert page.locator('#dish-knowledge').is_hidden();assert page.evaluate('TeaExperience.snapshot.menu.length')==0
  if spread<3:page.locator('#book-next').click();page.wait_for_function('!TeaMenuBook.diagnostics.flipping')
 for _ in range(3):page.locator('#book-previous').click();page.wait_for_function('!TeaMenuBook.diagnostics.flipping')
 def order_menu():
  select(0,0);page.locator('#book-order').click();assert page.locator('#visit-next').is_disabled();page.wait_for_function('!TeaVisit.state.busy&&teahouse.foodState.orderArrived')
 order_menu();first=page.evaluate('teahouse.foodState.tableDishes[0]')
 page.locator('.dish-inline-entry').click();assert page.locator('#dish-table-list [data-dish]').count()==1
 assert page.locator('#dish-table-list [data-dish="0"]').count()==1;capture('one-ordered-dish')
 page.locator('#dish-save-reading').click();assert '已保存' in page.locator('#dish-save-status').inner_text();saved=page.evaluate('TeaExploration.state.snapshots.at(-1)')
 page.keyboard.press('Escape');page.locator('#visit-more').click();page.wait_for_function('TeaMenuBook.diagnostics.settled');order_menu()
 assert page.evaluate('TeaDishKnowledge.dishes.length')==1
 assert page.evaluate('TeaDishKnowledge.dishes[0].menu')==2
 assert page.evaluate('teahouse.foodState.tableDishes[0]')==first
 page.locator('#visit-next').click();page.wait_for_function('teahouse.foodState.trolleyTime===1');page.locator('#trolley-take').click();page.wait_for_timeout(1500)
 for i in [2,3]:
  page.locator('#trolley-choices button[data-food="'+str(i)+'"]').click();page.locator('#trolley-take').click();assert page.locator('#visit-next').is_disabled();page.wait_for_function('!TeaVisit.state.busy&&teahouse.foodState.servingTime===1')
  if i==2:page.locator('#visit-more').click()
 page.locator('.dish-inline-entry').click();assert page.locator('#dish-table-list [data-dish]').count()==3
 assert page.locator('#dish-table-list [data-dish="7"]').count()==0
 page.locator('[data-dish="2"]').click();assert '叉烧包' in page.locator('.dish-name').inner_text()
 assert '310548588/answer/2107894317939480007' in page.locator('.dish-sources>a').first.get_attribute('href')
 capture('personal-table-knowledge')
 for _ in range(15):page.keyboard.press('Tab');assert page.evaluate('document.getElementById("dish-knowledge").contains(document.activeElement)')
 page.keyboard.press('Escape');assert not page.locator('#trolley-experience').get_attribute('inert')
 page.locator('#visit-next').click();page.locator('[data-difference="choice"]').click();page.locator('#visit-next').click();page.locator('#visit-next').click();assert page.evaluate('TeaVisit.state.step')==5
 page.locator('.dish-inline-entry').click();assert page.locator('#dish-table-list [data-dish]').count()==3;page.keyboard.press('Escape')
 page.reload(wait_until='networkidle');page.wait_for_function('window.teahouse&&teahouse.foodState.ready');assert page.evaluate('TeaDishKnowledge.dishes.length')==0;assert saved in page.evaluate('TeaExploration.state.snapshots')
 page.locator('#visit-free').click();page.locator('#explore-notebook').click();assert '水晶虾饺' in page.locator('#explore-saved-list').inner_text()
 assert not errors,errors
 (OUT/'qa/verification.json').write_text(json.dumps({'restoredOpening':True,'twelveMenuDishesPreviewed':links,'previewNotCountedAsOrder':True,'realMenuOrders':2,'realCartOrders':2,'duplicatesMerged':True,'onlyActualDishesPersonalized':True,'oldDishesRetained':True,'sourceMatchedToDish':True,'keyboardFocusTrapped':True,'originalComparisonFlowPassed':True,'savedNotesSurviveReloadButOrdersDoNot':True,'viewports':[1440,768,390],'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
 b.close();print('12 actual menu previews, personalized 2+2 orders, deduplication, links, comparison and saved notes passed.')
