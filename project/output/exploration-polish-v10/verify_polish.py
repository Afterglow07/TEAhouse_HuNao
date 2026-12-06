from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,statistics
sys.stdout.reconfigure(encoding='utf-8');O=Path(__file__).resolve().parent/'qa';report={'checks':[],'errors':[]}
def check(n,v):
 assert v,n
 report['checks'].append(n);print('PASS',n,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:report['errors'].append(str(e)))
 page.goto('http://127.0.0.1:8126/output/exploration-polish-v10/playcanvas-static/index.html',wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaDecorAssets&&TeaVisit.state.ready',timeout=150000)
 check('green placeholder cylinders removed',page.evaluate('!TeaDecorAssets.root.findByName("Cabinet_celadon_jar")'))
 check('all 24 chairs and 6 tables registered',page.evaluate('TeaDecorAssets.items.filter(i=>i.id==="chair").length===24&&TeaDecorAssets.items.filter(i=>i.id==="table").length===6'))
 check('markers do not record unseen objects',page.evaluate('TeaDecorKnowledge.discoveries.length===0'))
 check('furniture spacing radius .80',page.evaluate('TeaDecorAssets.items.filter(i=>i.id==="chair").every(i=>{var t=teahouse.root.findByName("table_set_"+i.node.name.match(/_set_(\d+)$/)[1]).getPosition(),p=i.node.getPosition();return Math.abs(Math.hypot(p.x-t.x,p.z-t.z)-.8)<.001;})'))
 page.locator('[data-station="menu"]').click();page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled');page.mouse.click(550,450);page.wait_for_function('TeaMenuBook.diagnostics.selected===0');page.locator('#book-order').click();page.wait_for_function('TeaExperience.snapshot.menu.length===1')
 check('arrived dish registered with its existing knowledge',page.evaluate('TeaDecorAssets.items.some(i=>i.id==="dish-har-gow")'))
 page.locator('#visit-free').click();page.evaluate('teahouse.teleport(1.82,1.6,0,-12)');page.wait_for_timeout(350)
 check('glowing markers visible in free roam',page.locator('.knowledge-marker:visible').count()>0)
 page.screenshot(path=str(O/'free-glowing-markers.png'))
 # Move the actual camera around each target and click its projected, visible circle.
 for kind in ['chair','table','dish-har-gow','cabinet','window']:
  ok=False
  targets=page.evaluate('(kind)=>TeaDecorAssets.items.filter(i=>i.id===kind).map(i=>{var p=i.node.getPosition();return [p.x,p.z];})',kind)
  for x,z in targets:
   for dx,dz,yaw,pitch in [(0,1.8,0,-22),(1.7,0,90,-22),(-1.7,0,-90,-22),(0,-1.8,180,-22)]:
    page.evaluate('(v)=>teahouse.teleport(...v)',[x+dx,z+dz,yaw,pitch]);page.wait_for_timeout(180)
    buttons=page.locator('.knowledge-marker[data-knowledge="'+kind+'"]:visible')
    if buttons.count():
     buttons.first.click();page.wait_for_timeout(80)
     if page.evaluate('TeaDecorKnowledge.active'):
      check(kind+' circle opens knowledge',True);check(kind+' summary precedes original links',page.locator('#decor-reading-body').evaluate('(e)=>e.querySelectorAll(":scope>p").length>=2&&e.querySelector("p").compareDocumentPosition(e.querySelector("a"))&Node.DOCUMENT_POSITION_FOLLOWING'))
      page.screenshot(path=str(O/('reading-'+kind+'.png')));page.keyboard.press('Escape');ok=True;break
   if ok:break
  check(kind+' has reachable circle',ok)
 check('only five clicked categories recorded',page.evaluate('TeaDecorKnowledge.discoveries.length===5'))
 page.evaluate('TeaDecorKnowledge.open("chair")');page.keyboard.press('Escape');check('repeat chair read deduplicates',page.evaluate('TeaDecorKnowledge.discoveries.length===5'))
 page.evaluate('teahouse.teleport(1.82,1.6,0,-12)');page.locator('#app-canvas').focus();page.keyboard.down('w');page.wait_for_timeout(4000);page.keyboard.up('w');check('central aisle remains passable',page.evaluate('teahouse.camera.getPosition().z<-3.8'))
 report['performance']=page.evaluate('(()=>{var p=teahouse.performance;return {frames:p.movementFrames.slice(-60),drawCalls:p.drawCalls,pixelBudget:p.pixelBudget}})()')
 page.set_viewport_size({'width':390,'height':844});page.evaluate('TeaDecorKnowledge.open("dish-har-gow")');page.screenshot(path=str(O/'mobile-dish-summary.png'));check('mobile summary fits viewport',page.locator('#decor-reading').evaluate('(e)=>e.getBoundingClientRect().right<=innerWidth&&e.getBoundingClientRect().bottom<=innerHeight'));page.keyboard.press('Escape')
 page.reload(wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaDecorAssets&&TeaVisit.state.ready',timeout=150000);check('clicked discoveries persist and no extras',page.evaluate('TeaDecorKnowledge.discoveries.length===5'));check('no script errors',not report['errors'])
 (O/'polish-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');b.close()
