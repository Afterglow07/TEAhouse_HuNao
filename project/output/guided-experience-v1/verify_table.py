from pathlib import Path
from playwright.sync_api import sync_playwright
import json,math
OUT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':1440,'height':960});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8126/output/guided-experience-v1/playcanvas-static/index.html?cart=1&v=table-qa',wait_until='networkidle',timeout=120000)
 page.wait_for_function('window.teahouse&&teahouse.foodState.ready&&teahouse.foodState.trolleyTime===1',timeout=120000)
 def state():return page.evaluate('teahouse.foodState')
 def switch(c):
  page.locator('#trolley-switch').click();page.wait_for_function('(c)=>teahouse.foodState.activeCart===c&&teahouse.foodState.trolleyTime===1&&!teahouse.foodState.switching',arg=c);page.locator('#trolley-take').click();page.wait_for_timeout(1200)
 def take(i):
  page.locator('#trolley-choices button[data-food="'+str(i)+'"]').click();page.locator('#trolley-take').click();page.wait_for_function('teahouse.foodState.servingTime===1')
 assert state()['menuStowed'] and not state()['tableMenuVisible']
 switch(1);take(7);egg=state()['tableDishes'][0]
 switch(0)
 for turn in range(5):
  if turn:page.locator('#trolley-another').click()
  take(0)
 dishes=state()['tableDishes'];assert len(dishes)==6 and dishes[0]==egg
 assert len(set(d['slot'] for d in dishes))==5
 assert all(d['slot']!=egg['slot'] for d in dishes[1:])
 for d in dishes:
  if d['level']>0:assert all(x['container']=='steamer' for x in dishes if x['slot']==d['slot'])
 # Check disjoint circular footprints and all centers remain on the table.
 bases={d['slot']:d for d in dishes};positions=[d['position'] for d in bases.values()]
 for i,a in enumerate(positions):
  assert math.hypot(a[0]-.24,a[2]-.45)+.119<.507
  for z in positions[i+1:]:assert math.hypot(a[0]-z[0],a[2]-z[2])>.25
 switch(1);before=state();page.locator('#trolley-choices button[data-food="6"]').click()
 assert page.locator('#trolley-take').is_disabled();assert '桌面已满' in page.locator('#trolley-text').inner_text()
 assert state()['tableDishes']==before['tableDishes'] and state()['counts']==before['counts']
 page.locator('#trolley-return').click();page.evaluate('teahouse.teleport(.24,1.65,0,-36)');page.wait_for_timeout(800)
 page.screenshot(path=str(OUT/'qa/07-table-mixed.png'))
 assert not state()['tableMenuVisible']
 page.locator('#menu-approach').click();page.wait_for_function('TeaMenuBook.diagnostics.overlayActive');page.locator('#menu-close').click();page.wait_for_timeout(900)
 assert not state()['tableMenuVisible'];assert state()['tableDishes']==before['tableDishes']
 assert not errors,errors
 (OUT/'qa/table.json').write_text(json.dumps({'fiveIndependentPositions':True,'noBasketsOverPlates':True,'basketOnlyStacks':True,'menuStaysOffTable':True,'menuCanBeHeldAgain':True,'capacityDoesNotLoseFoodOrStock':True,'withinTableEdge':True,'separateFootprints':True,'dishes':dishes,'errors':errors},indent=2),encoding='utf-8')
 b.close();print('Mixed table, stowed menu, separate plates, capacity protection passed.')
