from pathlib import Path
from playwright.sync_api import sync_playwright
import json
O=Path('output/single-window-v17/qa');errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:8126/output/single-window-v17/playcanvas-static/index.html',wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaOpening&&TeaOpening.ready',timeout=150000);page.locator('#opening-enter').click();page.wait_for_function('!TeaOpening.active');page.locator('#visit-free').click();page.evaluate('teahouse.teleport(.35,-1.5,90,-7)');page.wait_for_timeout(200)
 assert page.locator('[data-knowledge="window"]').count()==1
 assert page.locator('[data-knowledge="chair"]').count()==page.locator('[data-knowledge="table"]').count()==1
 assert page.evaluate('TeaDecorAssets.items.filter(i=>i.id==="window").length===6&&TeaDecorKnowledge.discoveries.length===0')
 page.screenshot(path=str(O/'single-window.png'));page.locator('[data-knowledge="window"]').click();assert page.locator('#decor-reading-title').inner_text()=='满洲窗';assert page.locator('#decor-reading-body a').count()>0;assert page.evaluate('TeaDecorKnowledge.discoveries.length===1');assert not errors
 (O/'verification.json').write_text(json.dumps({'windowMarkers':1,'windowModels':6,'chairMarkers':1,'tableMarkers':1,'actualCircleClick':True,'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8');print('Single fixed window marker and actual click verified');b.close()
