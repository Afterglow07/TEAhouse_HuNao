from pathlib import Path
from playwright.sync_api import sync_playwright
import json

OUT=Path(__file__).parent
URL='http://127.0.0.1:8126/output/curiosity-visit-v6/playcanvas-static/index.html?v=curiosity-6'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge')
 page=b.new_page(viewport={'width':1440,'height':960})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(URL,wait_until='networkidle',timeout=120000)
 page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 def captures(name):
  for width,height,label in [(1440,960,'desktop'),(768,1024,'tablet'),(390,844,'mobile')]:
   page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(350)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),name
   assert page.locator('#visit-guide').evaluate('(e)=>e.scrollWidth<=e.clientWidth'),name
   page.screenshot(path=str(OUT/'qa'/f'{name}-{label}.png'))
  page.set_viewport_size({'width':1440,'height':960})
 assert page.locator('#visit-next').is_disabled()
 captures('entrance')
 page.locator('[data-plan="0"]').click()
 assert page.locator('#visit-next').is_enabled()
 page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled')
 def order(i):
  pt=page.evaluate('''pos=>{var a=[[-.29,-.03,.017],[.29,.19,.017],[.29,-.23,.017]],s=teahouse.camera.camera.worldToScreen(TeaMenuBook.root.getWorldTransform().transformPoint(new pc.Vec3(...a[pos])));return {x:s.x,y:s.y};}''',i)
  page.mouse.click(pt['x'],pt['y']);page.wait_for_function('(i)=>TeaMenuBook.diagnostics.selected===i',arg=i)
  page.locator('#book-order').click();assert page.locator('#visit-next').is_disabled()
  page.wait_for_function('!TeaVisit.state.busy&&teahouse.foodState.orderArrived',timeout=20000)
 order(0);first=page.evaluate('teahouse.foodState.tableDishes[0]')
 assert page.evaluate('TeaVisit.state.step===1&&TeaVisit.state.menuCount===1')
 captures('first-serving')
 page.locator('#visit-more').click();page.wait_for_function('TeaMenuBook.diagnostics.settled');order(1)
 assert page.evaluate('TeaVisit.state.menuCount===2&&teahouse.foodState.tableDishes[0]')==first
 page.locator('#visit-next').click()
 page.wait_for_function('teahouse.foodState.trolleyTime===1&&teahouse.foodState.trolleyActive')
 page.locator('#trolley-take').click();page.wait_for_timeout(1500)
 captures('cart-choice')
 for i in [2,3]:
  page.locator('#trolley-choices button[data-food="'+str(i)+'"]').click();page.locator('#trolley-take').click()
  assert page.locator('#visit-next').is_disabled()
  page.wait_for_function('!TeaVisit.state.busy&&teahouse.foodState.servingTime===1')
  assert page.evaluate('TeaVisit.state.step')==2
  if i==2:page.locator('#visit-more').click()
 assert page.evaluate('teahouse.foodState.tableCount')==4
 page.locator('#visit-next').click();assert page.evaluate('TeaVisit.state.step')==3
 assert '虾饺、烧卖' in page.locator('.visit-receipt').inner_text()
 assert '叉烧包、肠粉' in page.locator('.visit-receipt').inner_text()
 page.locator('[data-feeling="2"]').click();assert '说不清' in page.locator('#visit-result').inner_text()
 captures('personal-reflection')
 page.locator('#visit-compare').click();assert page.locator('#explore-panel').is_visible()
 page.locator('[data-difference="choice"]').click();page.locator('#explore-close').click()
 assert page.locator('#visit-guide').is_visible() and page.evaluate('TeaVisit.state.step')==3
 page.locator('#visit-next').click();assert page.locator('#visit-next').is_disabled()
 for story in ['people','carts','coexist']:
  page.locator('[data-story="'+story+'"]').click();assert page.locator('.visit-story').is_visible()
  assert page.locator('#visit-next').is_enabled()
 page.locator('[data-story="people"]').click();page.locator('.visit-story summary').click()
 assert '2025' in page.locator('.visit-story details').inner_text()
 page.locator('#visit-keep-question').click();assert page.evaluate('TeaExploration.state.questions.length')==1
 captures('story-reveal')
 page.locator('#visit-next').click();assert page.evaluate('TeaVisit.state.step===5&&TeaVisit.state.saved')
 saved=page.evaluate('TeaExploration.state.snapshots.at(-1)')
 assert '说不清' in saved['text'] and '叉烧包' in saved['text']
 page.locator('#visit-question').fill('<img src=x onerror=alert(1)> 为什么想点更多？')
 page.locator('#visit-save-question').click();assert page.evaluate('TeaExploration.state.questions.length')==2
 assert page.locator('.visit-search').get_attribute('href').startswith('https://www.zhihu.com/search?')
 captures('takeaway')
 page.locator('#visit-next').click();assert page.locator('#explore-saved-list').inner_text().find('这一桌')>=0
 assert page.locator('#explore-question-list img').count()==0
 page.locator('#explore-export').click();assert saved['text'] in page.locator('#explore-record').input_value()
 page.locator('#explore-close').click();page.locator('#visit-resume').click()
 assert page.evaluate('TeaVisit.state.step')==5
 page.reload(wait_until='networkidle');page.wait_for_function('window.teahouse&&teahouse.foodState.ready')
 assert page.evaluate('TeaExperience.snapshot.menu.length')==0
 assert page.evaluate('TeaExploration.state.snapshots.at(-1)')==saved
 assert page.evaluate('TeaVisit.state.plan') is None
 page.locator('#visit-free').click();assert page.locator('#hud').is_visible()
 page.locator('#explore-notebook').click();assert '这一桌' in page.locator('#explore-saved-list').inner_text()
 assert not errors,errors
 (OUT/'qa/verification.json').write_text(json.dumps({'realMenuOrders':2,'realCartOrders':2,'previousDishesRetained':True,'manualAdvance':True,'intentAndSelfReportSeparate':True,'threeSourceBoundedStories':True,'optionalComparisonReturns':True,'storyAndQuestionsPersist':True,'escapeAndExportChecked':True,'userTextEscaped':True,'reloadStartsFreshSession':True,'viewports':[1440,768,390],'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
 b.close();print('Real repeated orders, personal reflection, story branches, persistence, export and three viewports passed.')
