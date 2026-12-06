from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding='utf-8')
OUT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);pg=b.new_page(viewport={'width':1440,'height':900});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto('http://127.0.0.1:8126/output/decor-exploration-v9/playcanvas-static/index.html?v=decor-9',wait_until='networkidle',timeout=120000)
 pg.wait_for_function('window.TeaDecorAssets && window.TeaVisit && TeaVisit.state.ready',timeout=120000)
 print('READY',pg.evaluate('TeaVisit.state'),flush=True)
 pg.screenshot(path=str(OUT/'qa/entrance.png'))
 pg.locator('#visit-free').click();pg.wait_for_timeout(500);pg.screenshot(path=str(OUT/'qa/free-entrance.png'))
 pg.evaluate('teahouse.teleport(1.82,-.75,0,-18)');pg.wait_for_timeout(500);pg.screenshot(path=str(OUT/'qa/rear-interior.png'))
 print('ERRORS',errors,flush=True)
 print('ITEMS',pg.evaluate('TeaDecorAssets.diagnostics()'),flush=True)
 b.close()
