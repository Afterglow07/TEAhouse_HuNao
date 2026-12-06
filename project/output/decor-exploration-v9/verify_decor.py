from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,statistics
sys.stdout.reconfigure(encoding='utf-8');OUT=Path(__file__).resolve().parent
report={'checks':[],'errors':[],'clicks':[]}
def check(name,ok):
 assert ok,name
 report['checks'].append(name);print('PASS',name,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);pg=b.new_page(viewport={'width':1440,'height':900});pg.on('pageerror',lambda e:(report['errors'].append(str(e)),print('BROWSER ERROR',str(e),flush=True)))
 pg.goto('http://127.0.0.1:8126/output/decor-exploration-v9/playcanvas-static/index.html?v=decor-9',wait_until='networkidle',timeout=120000);pg.wait_for_function('window.TeaDecorAssets && TeaVisit.state.ready',timeout=120000)
 check('nine model types loaded',pg.evaluate('new Set(TeaDecorAssets.items.filter(i=>i.id!=="tile").map(i=>i.id)).size===9'))
 check('no bird scene or knowledge item',pg.evaluate('!TeaDecorAssets.items.some(i=>/bird|鸟/.test(i.id)) && !Object.keys(TEA_DECOR_CONTENT).some(i=>/bird|鸟/.test(i))'))
 check('unopened objects absent from discoveries',pg.evaluate('TeaDecorKnowledge.discoveries.length===0'))
 pg.locator('#visit-free').click();pg.screenshot(path=str(OUT/'qa/free-final.png'))
 check('free movement controls available',pg.locator('#free-toolbar').is_visible())
 # Use a real camera pose and a projected geometry centre, then a real mouse click.
 poses={'window':[.35,-1.5,90,-7],'cabinet':[1.75,-3.3,0,-8],'plaque':[1.75,-3.3,0,22],'scroll':[2.1,-.85,-90,-3],'relief':[2.1,-3.65,-90,-5],'tablets':[2.1,.68,-90,-4],'screen':[3.4,-3.4,-18,-15],'fan':[1.3,.6,0,36],'gate':[1.8,.5,180,-3],'tile':[4.3,-1.5,-90,-75]}
 for id,pose in poses.items():
  pg.evaluate('(p)=>teahouse.teleport(...p)',pose);pg.wait_for_timeout(150)
  point=pg.evaluate('''(id)=>{var i=TeaDecorAssets.items.find(i=>i.id===id && (id!=='window'||Math.abs(i.node.getPosition().z+1.5)<.1)),mi=i.meshes[0];if(!mi)return null;var v=mi.aabb.center;var s=teahouse.camera.camera.worldToScreen(v);var c=document.getElementById('app-canvas').getBoundingClientRect();return {x:s.x+c.left,y:s.y+c.top};}''',id)
  if id=='tile':point=pg.evaluate('(()=>{var s=teahouse.camera.camera.worldToScreen(new pc.Vec3(4.72,.0205,-1.5));return {x:s.x,y:s.y};})()')
  if not point or not(0<point['x']<1440 and 120<point['y']<900):
   report['clicks'].append({'id':id,'result':'centre outside useful viewport','point':point});continue
  pg.mouse.click(point['x'],point['y']);pg.wait_for_timeout(150)
  opened=pg.evaluate('TeaDecorKnowledge.active');actual=pg.locator('#decor-reading-title').inner_text() if opened else ''
  report['clicks'].append({'id':id,'point':point,'opened':opened,'title':actual});print('CLICK',id,opened,actual,flush=True)
  if opened:
   check(id+' has valid Zhihu links',pg.locator('#decor-reading a').count()>0 and all('zhihu.com/' in h for h in pg.locator('#decor-reading a').evaluate_all('(a)=>a.map(x=>x.href)')))
   pg.screenshot(path=str(OUT/'qa'/('reading-'+id+'.png')))
   pg.keyboard.press('Escape')
 check('at least five distinct actual object hits',pg.evaluate('TeaDecorKnowledge.discoveries.length>=5'))
 # Explicitly ensure duplicates are suppressed and unopened entries are omitted.
 before=pg.evaluate('TeaDecorKnowledge.discoveries.length');pg.evaluate('TeaDecorKnowledge.open(TeaDecorKnowledge.discoveries[0].id)');pg.keyboard.press('Escape')
 check('repeat reading does not duplicate discoveries',pg.evaluate('TeaDecorKnowledge.discoveries.length')==before)
 pg.locator('#free-notes').click();check('notebook includes discovered objects',pg.locator('#decor-discoveries [data-decor-found]').count()==before)
 check('notebook never enumerates unseen objects',pg.locator('#decor-discoveries [data-decor-found]').count()==pg.evaluate('TeaDecorKnowledge.discoveries.length'))
 pg.locator('#explore-export').click();check('export includes personal object discoveries','我发现的店内物件' in pg.locator('#explore-record').input_value());pg.locator('#explore-close').click()
 # A moving camera exercises the real renderer. First frame shader compilation is excluded.
 pg.evaluate('teahouse.teleport(1.82,1.6,0,-12)');pg.mouse.click(1200,750);pg.keyboard.down('w');pg.wait_for_timeout(4000);pg.keyboard.up('w')
 pos=pg.evaluate('(()=>{var p=teahouse.camera.getPosition();return [p.x,p.y,p.z]})()');check('walking advances along clear central aisle',pos[2]<-3.8)
 perf=pg.evaluate('(()=>{var p=teahouse.performance;return {pixelBudget:p.pixelBudget,movementFrames:p.movementFrames,drawCalls:p.drawCalls,triangles:p.triangles,resolution:p.resolution}})()');report['performance']=perf
 if perf['movementFrames']:report['movementMedianMs']=statistics.median(perf['movementFrames'][-60:]);report['movementP95Ms']=sorted(perf['movementFrames'][-60:])[int((len(perf['movementFrames'][-60:])-1)*.95)]
 # Reopen one actual discovered entry on a phone viewport, without unlocking new entries.
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate('TeaDecorKnowledge.open(TeaDecorKnowledge.discoveries[0].id)');pg.screenshot(path=str(OUT/'qa/mobile-reading.png'))
 check('mobile modal fits viewport',pg.locator('#decor-reading').evaluate('(e)=>{var r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight}'));pg.keyboard.press('Escape')
 pg.screenshot(path=str(OUT/'qa/mobile-free.png'))
 pg.reload(wait_until='networkidle',timeout=120000);pg.wait_for_function('window.TeaDecorAssets && TeaVisit.state.ready',timeout=120000)
 check('personal discoveries survive refresh',pg.evaluate('TeaDecorKnowledge.discoveries.length')==before)
 check('orders start fresh after refresh',pg.evaluate('TeaExperience.snapshot.menu.length===0 && TeaExperience.snapshot.cart.length===0'))
 check('no script errors',not report['errors']);(OUT/'qa/decor-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('VERIFIED',len(report['checks']),'median ms',report.get('movementMedianMs'),flush=True)
 b.close()
