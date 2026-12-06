from playwright.sync_api import sync_playwright
import sys
sys.stdout.reconfigure(encoding='utf-8')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 pg=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
 pg.on('pageerror',lambda e:print('PAGE ERROR',str(e),flush=True))
 pg.goto('http://127.0.0.1:8126/output/order-stories-v19/playcanvas-static/index.html',wait_until='networkidle',timeout=120000)
 pg.wait_for_function('window.TeaOpening&&TeaOpening.ready',timeout=150000)
 pg.locator('#opening-enter').click();pg.wait_for_function('!TeaOpening.active')
 pg.locator('[data-station="paper"]').click();pg.wait_for_timeout(200)
 pg.screenshot(path='output/order-stories-v19/qa/paper-table-initial.png')
 print('state',pg.evaluate('teahouse.foodState.station'),flush=True)
 pg.locator('#visit-next').click();pg.locator('[data-quantity="0"]').fill('2')
 pg.locator('#paper-submit').click();pg.screenshot(path='output/order-stories-v19/qa/paper-review-initial.png')
 pg.locator('#paper-submit').click();pg.wait_for_function('TeaExperience.snapshot.paper.length===2',timeout=15000)
 print('served',pg.evaluate('teahouse.foodState.tableDishes'),flush=True)
 pg.screenshot(path='output/order-stories-v19/qa/paper-served-initial.png');b.close()
