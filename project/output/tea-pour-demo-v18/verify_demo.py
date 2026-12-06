from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding='utf-8');O=Path(__file__).resolve().parent/'qa';r={'checks':[],'errors':[]};URL='http://127.0.0.1:8126/output/tea-pour-demo-v18/playcanvas-static/index.html'
def check(n,v):
 assert v,n
 r['checks'].append(n);print('PASS',n,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:r['errors'].append(str(e)));page.goto(URL,wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaPourDemo&&TeaPourDemo.state.started',timeout=150000)
 check('independent demo starts with existing room and tea assets',page.evaluate('!!teahouse.app.root.findByName("TeaPourDemoStage")&&!!teahouse.root.findByName("teapot_body_1")'))
 page.wait_for_function('TeaPourDemo.state.time>3.1',timeout=20000);page.locator('#tea-demo-pause').click();t=page.evaluate('TeaPourDemo.state.time');page.wait_for_timeout(400);check('pause freezes the shot',page.evaluate('TeaPourDemo.state.time')==t)
 check('pour has tilted pot and visible liquid stream',page.evaluate('teahouse.app.root.findByName("TeaDemo_TeaStream").enabled&&teahouse.app.root.findByName("TeaDemo_PourPivot").getEulerAngles().z!==0'))
 check('cup liquid level rises',page.evaluate('teahouse.app.root.findByName("TeaDemo_tea_liquor_1_0").getPosition().y>.8105'))
 page.screenshot(path=str(O/'pour-desktop.png'));page.locator('#tea-demo-pause').click();page.wait_for_function('TeaPourDemo.state.time>5.4');page.locator('#tea-demo-pause').click();page.screenshot(path=str(O/'steam-desktop.png'))
 check('steam uses soft transparent billboards',page.evaluate('!!teahouse.app.root.findByName("TeaDemo_Steam_0")'))
 page.locator('#tea-demo-pause').click();page.wait_for_function('TeaPourDemo.state.time>=11',timeout=20000);page.wait_for_timeout(900);page.screenshot(path=str(O/'wide-desktop.png'))
 check('mist transition ends on full room',page.evaluate('TeaPourDemo.state.phase==="wide"&&!TeaPourDemo.state.stageVisible&&parseFloat(document.getElementById("tea-demo-fog").style.opacity)===0'))
 check('end offers replay and entry',page.locator('#tea-demo-replay').is_visible() and page.locator('#tea-demo-enter').is_visible())
 check('film never adds knowledge or orders',page.evaluate('TeaDecorKnowledge.discoveries.length===0&&TeaExperience.snapshot.menu.length===0&&TeaExperience.snapshot.cart.length===0'))
 page.locator('#tea-demo-replay').click();page.wait_for_function('TeaPourDemo.state.time<1');check('replay reuses the demo cleanly',page.evaluate('TeaPourDemo.state.stageVisible'))
 page.locator('#tea-demo-skip').click();check('skip removes staged table and restores experience',page.evaluate('TeaPourDemo.state.closed&&!teahouse.app.root.findByName("TeaPourDemoStage")&&!TeaOpening.active&&teahouse.camera.camera.fov===68') and page.locator('#visit-guide').is_visible())
 page.locator('#visit-free').click();page.locator('#app-canvas').focus();page.keyboard.down('w');page.wait_for_timeout(600);page.keyboard.up('w');check('walking works after demo cleanup',page.evaluate('teahouse.camera.getPosition().z<0'))
 check('single window marker remains',page.locator('[data-knowledge="window"]').count()==1)
 mobile=b.new_page(viewport={'width':390,'height':844});mobile.on('pageerror',lambda e:r['errors'].append(str(e)));mobile.goto(URL,wait_until='networkidle',timeout=120000);mobile.wait_for_function('window.TeaPourDemo&&TeaPourDemo.state.time>3.1',timeout=150000);mobile.locator('#tea-demo-pause').click();mobile.screenshot(path=str(O/'pour-mobile.png'));check('phone controls fit',mobile.locator('.tea-demo-head').evaluate('(e)=>e.getBoundingClientRect().right<=innerWidth'));mobile.locator('#tea-demo-skip').click();check('phone skip returns to scene',mobile.locator('#visit-guide').is_visible())
 reduced=b.new_page(reduced_motion='reduce');reduced.on('pageerror',lambda e:r['errors'].append(str(e)));reduced.goto(URL,wait_until='networkidle',timeout=120000);reduced.wait_for_function('window.TeaPourDemo&&TeaPourDemo.state.started',timeout=150000);check('reduced motion shows still final view',reduced.evaluate('TeaPourDemo.state.time===11&&!TeaPourDemo.state.stageVisible'))
 check('no browser script errors',not r['errors']);(O/'demo-verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');b.close()
