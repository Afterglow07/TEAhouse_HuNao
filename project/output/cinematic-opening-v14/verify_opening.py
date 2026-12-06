from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding='utf-8');O=Path(__file__).resolve().parent/'qa';report={'checks':[],'errors':[]};URL='http://127.0.0.1:8126/output/cinematic-opening-v14/playcanvas-static/index.html'
def check(n,v):
 assert v,n
 report['checks'].append(n);print('PASS',n,flush=True)
def ready(p):p.wait_for_function('window.TeaOpening&&TeaOpening.ready',timeout=150000)
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:report['errors'].append(str(e)))
 page.goto(URL,wait_until='networkidle',timeout=120000);ready(page);page.wait_for_timeout(1500);page.screenshot(path=str(O/'opening-desktop.png'))
 check('live scene and full floor behind opening',page.evaluate('TeaOpening.active&&TeaDecorAssets.items.find(i=>i.id==="tile").node.name==="architecture_floor"'))
 check('game controls hidden during prologue',not page.locator('#visit-guide').is_visible() and not page.locator('.knowledge-marker:visible').count())
 pos=page.evaluate('(()=>{var p=teahouse.camera.getPosition();return [p.x,p.y,p.z];})()');page.wait_for_timeout(1200);pos2=page.evaluate('(()=>{var p=teahouse.camera.getPosition();return [p.x,p.y,p.z];})()');check('cinematic camera actually advances',pos2[2]<pos[2])
 check('opening never records discoveries',page.evaluate('TeaDecorKnowledge.discoveries.length===0&&TeaExperience.snapshot.menu.length===0&&TeaExperience.snapshot.cart.length===0'))
 page.locator('#opening-enter').click();page.wait_for_function('!TeaOpening.active',timeout=10000);check('enter reveals normal table guide',page.locator('#visit-guide').is_visible());check('no forced record prompt without history',not page.locator('#record-choice').is_visible())
 page.locator('#visit-free').click();page.locator('#app-canvas').focus();page.keyboard.down('w');page.wait_for_timeout(800);page.keyboard.up('w');check('walking works after intro',page.evaluate('teahouse.camera.getPosition().z<.8'))
 page.evaluate('TeaDecorKnowledge.open("window")');page.keyboard.press('Escape');page.reload(wait_until='networkidle',timeout=120000);ready(page)
 check('return visit still shows opening first',page.locator('#tea-opening').is_visible() and not page.locator('#record-choice').is_visible())
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200);page.screenshot(path=str(O/'opening-mobile.png'))
 check('mobile title and enter button fit',page.locator('.opening-copy').evaluate('(e)=>{var r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight;}'))
 page.locator('#opening-enter').click();page.wait_for_function('!TeaOpening.active');check('history choice appears after entering',page.locator('#records-continue').is_visible());page.locator('#records-continue').click();check('previous discoveries preserved',page.evaluate('TeaDecorKnowledge.discoveries.length===1'))
 page.locator('[data-station="menu"]').click();page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled');check('original menu remains usable',page.evaluate('TeaMenuBook.diagnostics.settled'))
 # Reduced-motion visitors get a stationary composition and immediate entry.
 reduced=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');reduced.on('pageerror',lambda e:report['errors'].append(str(e)));reduced.goto(URL,wait_until='networkidle',timeout=120000);ready(reduced);a=reduced.evaluate('teahouse.camera.getPosition().clone()');reduced.wait_for_timeout(500);c=reduced.evaluate('teahouse.camera.getPosition().clone()');check('reduced motion holds camera still',a==c and reduced.evaluate('TeaOpening.reducedMotion'))
 reduced.locator('#opening-enter').click();check('reduced motion enters immediately',reduced.evaluate('!TeaOpening.active'));check('no browser script errors',not report['errors'])
 (O/'opening-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');b.close()
