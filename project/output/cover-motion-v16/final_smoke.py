from pathlib import Path
from playwright.sync_api import sync_playwright
import json
O=Path('output/cover-motion-v16/qa')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900});page.goto('http://127.0.0.1:8126/output/cover-motion-v16/playcanvas-static/index.html?v=arrival-final',wait_until='domcontentloaded',timeout=120000);page.wait_for_selector('#tea-opening',timeout=120000)
 animations=page.evaluate('''()=>{var a=document.querySelector('.opening-title span').getAnimations()[0];return {name:a&&a.animationName,current:a&&a.currentTime,title:getComputedStyle(document.querySelector('.opening-title span')).opacity};}''');assert animations['name']=='opening-title-reveal'
 page.screenshot(path=str(O/'cover-arrival-final.png'));page.wait_for_function('TeaOpening.ready&&TeaOpening.coverElapsed>=3.4',timeout=150000);page.screenshot(path=str(O/'cover-settled-final.png'));page.locator('#opening-enter').click();page.wait_for_function('TeaOpening.elapsed>1.2');page.locator('#opening-skip').click();assert page.locator('#visit-guide').is_visible();(O/'final-smoke.json').write_text(json.dumps({'titleEntrance':animations,'enterAndSkip':True}),encoding='utf-8');print('Final cover arrival and entry checked');b.close()
