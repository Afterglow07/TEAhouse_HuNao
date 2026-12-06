from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
O=Path(__file__).resolve().parent;sys.stdout.reconfigure(encoding='utf-8')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);a=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];a.on('pageerror',lambda e:errors.append(str(e)));a.goto('http://127.0.0.1:8133/output/questions-layout-v22/playcanvas-static/index.html?v=22',wait_until='networkidle',timeout=120000);a.wait_for_function('window.TeaOpening&&TeaOpening.ready&&window.TeaDecorAssets&&teahouse.foodState.ready',timeout=150000);a.locator('#opening-enter').click();a.wait_for_function('!TeaOpening.active');a.locator('#visit-free').click()
 for name,pose in [('entry-view',[1.82,-.4,180,-8]),('cabinet-view',[1.8,-4.3,0,-15]),('screen-view',[2.0,.65,140,-10])]:
  a.evaluate('(p)=>teahouse.teleport(...p)',pose);a.wait_for_timeout(300);a.screenshot(path=str(O/'qa'/(name+'.png')))
 a.locator('#free-toolbar .questions-entry').click();a.screenshot(path=str(O/'qa/questions-empty.png'));a.locator('#questions-tab-ask').click();a.locator('#question-text').fill('茶壶揭盖续水是什么习俗？');a.locator('#question-search').click();a.wait_for_function('!document.getElementById("question-search").disabled',timeout=45000);a.screenshot(path=str(O/'qa/zhihu-results.png'));data={'errors':errors,'searchStatus':a.locator('#question-search-status').inner_text(),'resultCount':a.locator('#question-results li').count(),'bodyText':a.locator('#tea-questions').inner_text()[:1500]};(O/'qa/inspection.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(data,ensure_ascii=False));b.close()
