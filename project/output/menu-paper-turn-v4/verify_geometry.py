from pathlib import Path
from playwright.sync_api import sync_playwright
import json,math
out=Path('output/menu-paper-turn-v4/qa').resolve()
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');c=b.new_context(viewport={'width':1280,'height':900});pg=c.new_page()
 pg.goto('http://127.0.0.1:8126/output/menu-paper-turn-v4/playcanvas-static/index.html?v=paper-4',wait_until='networkidle');pg.wait_for_function('window.teahouse&&teahouse.foodState.ready');pg.locator('#visit-next').click();pg.wait_for_function('TeaMenuBook.diagnostics.settled');pg.evaluate('teahouse.app.timeScale=0')
 pose=pg.evaluate('Array.from(TeaMenuBook.root.getLocalTransform().data)');maxdrift=0;lengths=[];angles=[]
 for button in ['#book-next','#book-previous']:
  pg.locator(button).click()
  for i in range(23):
   pg.evaluate("teahouse.app.fire('update',.05);teahouse.app.renderNextFrame=true")
   data=pg.evaluate("""()=>{var v=[];TeaMenuBook.root.findByName('Flexible_turning_leaf').render.meshInstances[0].mesh.getPositions(v);return {v:v,pose:Array.from(TeaMenuBook.root.getLocalTransform().data)};}""")
   maxdrift=max(maxdrift,max(abs(x-y)for x,y in zip(pose,data['pose'])));v=data['v'];row=[v[(4*33+j)*3:(4*33+j)*3+3]for j in range(33)];directions=[];length=0
   for a,z in zip(row,row[1:]):
    d=[z[k]-a[k] for k in range(3)];l=math.sqrt(sum(x*x for x in d));length+=l;directions.append([x/l for x in d])
   lengths.append(length)
   for a,z in zip(directions,directions[1:]):angles.append(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,z))))))
 assert maxdrift<1e-5,maxdrift
 assert max(abs(x-.59)for x in lengths)<.001,lengths
 assert max(angles)<.04,max(angles)
 (out/'paper-geometry.json').write_text(json.dumps({'maxBookDrift':maxdrift,'paperWidth':.59,'measuredArcLengthMin':min(lengths),'measuredArcLengthMax':max(lengths),'maxAdjacentSegmentAngleDegrees':max(angles)*180/math.pi,'samples':len(lengths)},indent=2),encoding='utf-8')
 c.close()
 c=b.new_context(viewport={'width':1280,'height':900},record_video_dir=str(out/'video'),record_video_size={'width':1280,'height':900});pg=c.new_page();pg.goto('http://127.0.0.1:8126/output/menu-paper-turn-v4/playcanvas-static/index.html?v=paper-4',wait_until='networkidle');pg.wait_for_function('window.teahouse&&teahouse.foodState.ready');pg.locator('#visit-next').click();pg.wait_for_function('TeaMenuBook.diagnostics.settled');pg.wait_for_timeout(200)
 for button in ['#book-next','#book-previous','#book-next']:
  pg.locator(button).click();pg.wait_for_function('!TeaMenuBook.diagnostics.flipping');pg.wait_for_timeout(250)
 video=pg.video;c.close();video.save_as(str(out/'natural-paper-turn.webm'));b.close();print('Arc length, continuous curvature, fixed book pose, and real-time video passed.')
