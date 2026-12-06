from pathlib import Path
from playwright.sync_api import sync_playwright
import json,statistics,sys
O=Path(__file__).resolve().parent;report=[];sys.stdout.reconfigure(encoding='utf-8')
def stats(a):
 a=sorted(a);return {'medianMs':round(statistics.median(a),2),'p95Ms':round(a[int(len(a)*.95)],2),'approxMedianFPS':round(1000/statistics.median(a),1)}
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 for size in [{'width':1440,'height':900},{'width':390,'height':844}]:
  for version,port,path in [('v20',8126,'experience-community-v20'),('v21',8132,'tea-props-v21')]:
   ctx=b.new_context(viewport=size,reduced_motion='reduce');a=ctx.new_page();a.goto(f'http://127.0.0.1:{port}/output/{path}/playcanvas-static/index.html?v=benchmark',wait_until='networkidle',timeout=120000);a.wait_for_function('window.TeaOpening&&TeaOpening.ready&&window.TeaDecorAssets&&teahouse.foodState.ready',timeout=150000);a.locator('#opening-enter').click();a.wait_for_function('!TeaOpening.active');a.locator('#visit-free').click()
   a.evaluate('teahouse.teleport(1.82,-.5,0,-12)');a.keyboard.down('ArrowRight');a.wait_for_timeout(1500)
   sample=a.evaluate('''()=>new Promise(resolve=>{let a=[],last=performance.now(),r=teahouse.performance.renderedFrames;function tick(t){a.push(t-last);last=t;if(a.length<170)requestAnimationFrame(tick);else resolve({intervals:a.slice(20),frames:teahouse.performance.renderedFrames-r});}requestAnimationFrame(tick)})''');a.keyboard.up('ArrowRight')
   perf=a.evaluate('teahouse.performance');a.wait_for_timeout(400);start=a.evaluate('teahouse.performance.renderedFrames');a.wait_for_timeout(1000);idle=a.evaluate('teahouse.performance.renderedFrames')-start
   row={'version':version,'viewport':size,**stats(sample['intervals']),'renderedFramesDuringSample':sample['frames'],'idleRenderFramesPerSecond':idle,'resolution':perf['resolution'],'pixelBudget':perf['pixelBudget']};report.append(row);print(json.dumps(row),flush=True);ctx.close()
 b.close()
(O/'qa/performance-comparison.json').write_text(json.dumps({'method':'Sequential headless Edge browser on this machine; same initial view and held ArrowRight, 20 warm-up frames excluded. rAF frame interval includes browser scheduling; viewport is not a physical phone. v20/v21 run sequentially with no Blender job or other test browser.','samples':report},indent=2),encoding='utf-8')
