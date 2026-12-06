from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding='utf-8');O=Path(__file__).resolve().parent/'qa';r={'checks':[],'errors':[]};URL='http://127.0.0.1:8126/output/cover-motion-v16/playcanvas-static/index.html'
def check(n,v):
 assert v,n
 r['checks'].append(n);print('PASS',n,flush=True)
def ready(page):page.wait_for_function('window.TeaOpening&&TeaOpening.ready',timeout=150000)
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:r['errors'].append(str(e)));page.goto(URL,wait_until='networkidle',timeout=120000);ready(page)
 check('home cover remains until explicitly entered',page.evaluate('TeaOpening.phase==="cover"&&TeaOpening.active'))
 a=page.evaluate('teahouse.camera.getPosition().clone()');page.wait_for_timeout(800);c=page.evaluate('teahouse.camera.getPosition().clone()');check('cover has gentle initial arrival',a!=c and abs(a['z']-c['z'])<.1);check('title has an entrance animation',page.locator('.opening-title span').first.evaluate('(e)=>getComputedStyle(e).animationName')=='opening-title-reveal');page.wait_for_function('TeaOpening.coverElapsed>=3.4',timeout=15000);a=page.evaluate('teahouse.camera.getPosition().clone()');page.wait_for_timeout(400);c=page.evaluate('teahouse.camera.getPosition().clone()');check('cover settles and stops moving',a==c);page.screenshot(path=str(O/'cover.png'))
 # Hold a frame of the real loading animation only for a stable review screenshot.
 page.evaluate('window.realOpeningFrame=TeaOpening.frame;TeaOpening.frame=function(dt,ctx){realOpeningFrame(TeaOpening.elapsed>1.3?0:dt,ctx)}')
 page.locator('#opening-enter').click();page.wait_for_function('TeaOpening.phase==="entering"&&TeaOpening.elapsed>1.3');check('click starts distinct loading animation',page.locator('.opening-loading').is_visible() and not page.locator('#visit-guide').is_visible());page.screenshot(path=str(O/'loading-animation.png'))
 d=page.evaluate('teahouse.camera.getPosition().clone()');check('loading camera actually moves through room',d!=c);check('entry starts slowly instead of rushing',abs(d['z']-c['z'])<.14);check('entry duration increased to 6.8 seconds',page.evaluate('TeaOpening.entryDuration===6.8'))
 check('animation never records discoveries',page.evaluate('TeaDecorKnowledge.discoveries.length===0'))
 page.evaluate('()=>{TeaOpening.frame=realOpeningFrame;}');page.wait_for_function('!TeaOpening.active',timeout=20000);check('animation finishes into normal experience',page.locator('#visit-guide').is_visible())
 page.locator('#visit-free').click();page.locator('#app-canvas').focus();page.keyboard.down('w');page.wait_for_timeout(500);page.keyboard.up('w');check('walking resumes after loading',page.evaluate('teahouse.camera.getPosition().z<.3'))
 page.evaluate('TeaDecorKnowledge.open("window")');page.keyboard.press('Escape');page.reload(wait_until='networkidle',timeout=120000);ready(page);check('history choice waits behind cover',not page.locator('#record-choice').is_visible());page.locator('#opening-enter').click();page.wait_for_function('TeaOpening.phase==="entering"');page.locator('#opening-skip').click();check('skip leads to history choice',page.locator('#records-continue').is_visible());page.locator('#records-continue').click();check('old discovery preserved',page.evaluate('TeaDecorKnowledge.discoveries.length===1'))
 mobile=b.new_page(viewport={'width':390,'height':844});mobile.on('pageerror',lambda e:r['errors'].append(str(e)));mobile.goto(URL,wait_until='networkidle',timeout=120000);ready(mobile);mobile.screenshot(path=str(O/'cover-mobile.png'));mobile.evaluate('window.realOpeningFrame=TeaOpening.frame;TeaOpening.frame=function(dt,ctx){realOpeningFrame(TeaOpening.elapsed>1.3?0:dt,ctx)}');mobile.locator('#opening-enter').click();mobile.wait_for_function('TeaOpening.elapsed>1.3');mobile.screenshot(path=str(O/'loading-mobile.png'));check('mobile loading and skip fit',mobile.locator('#opening-skip').evaluate('(e)=>{var r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight;}'));mobile.locator('#opening-skip').click();check('mobile skip restores main guide',mobile.locator('#visit-guide').is_visible())
 reduced=b.new_page(reduced_motion='reduce');reduced.goto(URL,wait_until='networkidle',timeout=120000);ready(reduced);reduced.locator('#opening-enter').click();check('reduced motion can enter without camera animation',reduced.evaluate('!TeaOpening.active'))
 # Exercise an actual early click while decor requests are delayed.
 early=b.new_page();early.on('pageerror',lambda e:r['errors'].append(str(e)))
 pending=[];released=[False]
 def hold(route):
  if released[0]:route.continue_()
  else:pending.append(route)
 early.route('**/decor-models/*.glb?*',hold)
 early.goto(URL,wait_until='domcontentloaded',timeout=120000);early.wait_for_selector('#opening-enter',timeout=120000);early.locator('#opening-enter').click();check('early click shows loader before assets ready',early.evaluate('TeaOpening.phase==="loading"&&!TeaOpening.ready'));released[0]=True
 for route in pending:route.continue_()
 early.wait_for_function('!TeaOpening.active',timeout=150000);check('early click waits for actual scene then enters',early.evaluate('TeaVisit.state.ready&&TeaDecorAssets.ready'))
 check('no browser script errors',not r['errors']);(O/'verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');b.close()
