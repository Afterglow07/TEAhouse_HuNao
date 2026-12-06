from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding='utf-8');O=Path('output/tea-pour-demo-v18/qa');errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);pg=b.new_page(viewport={'width':1440,'height':900});pg.on('pageerror',lambda e:(errors.append(str(e)),print('ERROR',str(e),flush=True)));pg.goto('http://127.0.0.1:8126/output/tea-pour-demo-v18/playcanvas-static/index.html',wait_until='networkidle',timeout=120000);pg.wait_for_function('window.TeaPourDemo&&TeaPourDemo.state.started',timeout=150000);pg.wait_for_function('TeaPourDemo.state.time>3.3',timeout=20000);pg.locator('#tea-demo-pause').click();pg.screenshot(path=str(O/'pour-first.png'));print(json.dumps(pg.evaluate('TeaPourDemo.state')),errors,flush=True);b.close()
