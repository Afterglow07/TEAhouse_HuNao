from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding='utf-8');O=Path(__file__).resolve().parent;report={'checks':[],'errors':[]}
def check(n,v):
 assert v,n
 report['checks'].append(n);print('PASS',n,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:report['errors'].append(str(e)))
 page.goto('http://127.0.0.1:8126/output/exploration-polish-v11/playcanvas-static/index.html',wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaDecorAssets&&TeaVisit.state.ready',timeout=150000)
 check('only one chair marker exists',page.locator('[data-knowledge="chair"]').count()==1)
 check('only one table marker exists',page.locator('[data-knowledge="table"]').count()==1)
 check('all furniture remains directly clickable',page.evaluate('TeaDecorAssets.items.filter(i=>i.id==="chair").length===24&&TeaDecorAssets.items.filter(i=>i.id==="table").length===6'))
 page.locator('#visit-free').click();page.evaluate('teahouse.teleport(1.82,1.6,0,-12)');page.wait_for_timeout(250);page.screenshot(path=str(O/'qa/free.png'))
 check('single chair marker visible from aisle',page.locator('[data-knowledge="chair"]').is_visible())
 check('single table marker visible from aisle',page.locator('[data-knowledge="table"]').is_visible())
 check('no discoveries from seeing markers',page.evaluate('TeaDecorKnowledge.discoveries.length===0'))
 # Assert projection matches the just-rendered camera during continuous movement.
 page.evaluate('''window.markerSamples=[];window.sampleMarker=function(){var i=TeaDecorAssets.items.find(i=>i.id==='window'&&i.marker&&!i.marker.hidden);if(!i)return;var box=i.meshes[0].aabb.clone();i.meshes.slice(1).forEach(m=>box.add(m.aabb));var p=teahouse.camera.camera.worldToScreen(box.center);markerSamples.push(Math.hypot(parseFloat(i.marker.style.left)-p.x,parseFloat(i.marker.style.top)-p.y));};TEA_EXISTING_APP.on('postrender',sampleMarker);''')
 page.locator('#app-canvas').focus();page.keyboard.down('w');page.wait_for_timeout(900);page.keyboard.up('w')
 samples=page.evaluate('markerSamples');check('markers match camera in rendered moving frames',len(samples)>10 and max(samples)<.01);report['projectionSamples']=len(samples);report['maxProjectionErrorPx']=max(samples)
 page.evaluate('TEA_EXISTING_APP.off("postrender",sampleMarker)')
 for id in page.evaluate('Object.keys(TEA_DECOR_CONTENT)'):
  page.evaluate('(id)=>TeaDecorKnowledge.open(id)',id)
  check(id+' only knowledge and links',page.locator('#decor-reading-body details').count()==0 and not any(word in page.locator('#decor-reading-body').inner_text() for word in ['搭档','资料说明','本轮','本项目','尚未完整','项目的新设计']))
  check(id+' preserves article link',page.locator('#decor-reading-body a').count()>0)
  check(id+' hides markers during reading',not page.locator('#knowledge-markers').is_visible())
  if id=='gate':page.screenshot(path=str(O/'qa/knowledge.png'))
  page.keyboard.press('Escape')
 # The same chair instance keeps its sole marker after changing viewpoint.
 fixed=page.evaluate('TeaDecorAssets.items.find(i=>i.id==="chair"&&i.marker).node.name')
 for pose in [[1.82,1.5,0,-15],[1.82,-2.5,180,-15]]:
  page.evaluate('(p)=>teahouse.teleport(...p)',pose);page.wait_for_timeout(100);check('fixed chair anchor remains '+str(pose[1]),page.evaluate('TeaDecorAssets.items.find(i=>i.id==="chair"&&i.marker).node.name')==fixed)
 page.set_viewport_size({'width':390,'height':844});page.evaluate('TeaDecorKnowledge.open("gate")');page.screenshot(path=str(O/'qa/mobile.png'));check('mobile knowledge fits',page.locator('#decor-reading').evaluate('(e)=>e.getBoundingClientRect().right<=innerWidth&&e.getBoundingClientRect().bottom<=innerHeight'));page.keyboard.press('Escape')
 page.locator('#free-tables').click();page.wait_for_timeout(100);check('markers hidden outside free roam',not page.locator('#knowledge-markers').is_visible());check('no browser errors',not report['errors'])
 (O/'qa/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');b.close()
