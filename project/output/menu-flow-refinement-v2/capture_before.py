from pathlib import Path
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parent/'qa'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');page=b.new_page(viewport={'width':1280,'height':900})
 page.goto('http://127.0.0.1:8126/output/guided-experience-v1/playcanvas-static/index.html?free=1',wait_until='networkidle',timeout=120000)
 page.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 page.evaluate('teahouse.app.timeScale=0');page.locator('#menu-approach').click();page.keyboard.press('E')
 for i in range(15):
  page.evaluate("teahouse.app.fire('update',.1);teahouse.app.renderNextFrame=true")
  if i in [1,4,7,12]:page.screenshot(path=str(OUT/('before-pickup-'+str(i)+'.png')))
 page.locator('#book-next').click()
 for i in range(9):
  page.evaluate("teahouse.app.fire('update',.1);teahouse.app.renderNextFrame=true")
  if i in [1,4,7]:page.screenshot(path=str(OUT/('before-flip-'+str(i)+'.png')))
 b.close();print('Captured pickup and page-turn phases.')
