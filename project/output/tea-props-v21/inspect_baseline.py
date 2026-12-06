from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
O=Path(__file__).resolve().parent;sys.stdout.reconfigure(encoding='utf-8')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);pg=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto('http://127.0.0.1:8126/output/experience-community-v20/playcanvas-static/index.html?v=baseline',wait_until='networkidle',timeout=120000);pg.wait_for_function('window.TeaOpening&&TeaOpening.ready&&window.TeaDecorAssets&&window.teahouse&&teahouse.foodState.ready',timeout=150000)
 pg.locator('#opening-enter').click();pg.wait_for_function('!TeaOpening.active');pg.locator('#visit-free').click();pg.evaluate('teahouse.teleport(1.82,-.5,0,-12)');pg.wait_for_timeout(500)
 data=pg.evaluate('''()=>{let out=[];function walk(e){if(/^(teapot|tea_cup|tea_liquor|tea_tray|plant_|table_set_)/.test(e.name)||e.name.startsWith('Explore_cabinet')){out.push({name:e.name,enabled:e.enabled,pos:e.getPosition().toString(),meshes:e.render&&e.render.meshInstances.map(m=>({min:m.aabb.getMin().toString(),max:m.aabb.getMax().toString(),tri:m.mesh.primitive[0].count/3}))});}e.children.forEach(walk)}walk(teahouse.app.root);return {nodes:out,performance:teahouse.performance,renderer:teahouse.app.graphicsDevice.renderer}}''')
 pg.screenshot(path=str(O/'qa/baseline-scene.png'))
 # Render moving view for a comparable frame-time sample. Excludes warm-up.
 pg.keyboard.down('ArrowRight');pg.wait_for_timeout(900)
 data['frameTimes']=pg.evaluate('''()=>new Promise(resolve=>{let a=[],last=performance.now();function tick(t){a.push(t-last);last=t;if(a.length<150)requestAnimationFrame(tick);else resolve(a.slice(20));}requestAnimationFrame(tick)})''');pg.keyboard.up('ArrowRight');data['after']=pg.evaluate('teahouse.performance');data['errors']=errors
 (O/'qa/baseline.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'performance':data['performance'],'renderer':data['renderer'],'errors':errors},ensure_ascii=False));b.close()
