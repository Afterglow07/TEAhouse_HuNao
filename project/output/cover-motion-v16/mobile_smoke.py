from pathlib import Path
from playwright.sync_api import sync_playwright
O=Path('output/cover-motion-v16/qa')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':390,'height':844});page.goto('http://127.0.0.1:8126/output/cover-motion-v16/playcanvas-static/index.html',wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaOpening&&TeaOpening.ready&&TeaOpening.coverElapsed>=3.4',timeout=150000);page.screenshot(path=str(O/'cover-mobile-settled-final.png'));assert page.locator('#opening-enter').is_visible();print('Phone cover checked after reveal');b.close()
