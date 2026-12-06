from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,uuid
O=Path(__file__).resolve().parent;Q=O/'qa';URL='http://127.0.0.1:8132/output/tea-props-v21/playcanvas-static/index.html?v=qa21';report={'checks':[],'errors':[]};sys.stdout.reconfigure(encoding='utf-8')
def check(name,val):
 assert val,name
 report['checks'].append(name);print('PASS',name,flush=True)
def enter(pg):
 pg.on('pageerror',lambda e:report['errors'].append(str(e)));pg.goto(URL,wait_until='networkidle',timeout=120000);pg.wait_for_function('window.TeaOpening&&TeaOpening.ready&&window.TeaDecorAssets&&teahouse.foodState.ready',timeout=150000);pg.locator('#opening-enter').click();pg.wait_for_function('!TeaOpening.active')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);ctx=b.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce');a=ctx.new_page();enter(a)
 check('new props do not automatically create discoveries',a.evaluate('TeaDecorKnowledge.discoveries.length===0'))
 check('25 copies share four source mesh/material resources',a.evaluate('''()=>{let groups={};TeaDecorAssets.newProps.forEach(i=>{(groups[i.id]||(groups[i.id]=new Set())).add(i.meshes[0].mesh.id)});return TeaDecorAssets.newProps.length===25&&Object.keys(groups).length===4&&Object.values(groups).every(s=>s.size===1)}'''))
 check('all four retain image textures',a.evaluate('TeaDecorAssets.newProps.every(i=>i.meshes.every(m=>!!m.material.diffuseMap))'))
 check('one hint per new object category',all(a.locator('[data-knowledge='+id+']').count()==1 for id in ['teapot','teacup','canister','bonsai']))
 a.locator('#visit-free').click()
 for id,pose in [('teapot',[.3,1.3,0,-48]),('teacup',[.3,1.3,0,-48]),('canister',[1.8,-4.7,0,-2]),('bonsai',[3.45,1.35,-90,-18])]:
  a.evaluate('(p)=>teahouse.teleport(...p)',pose);a.locator('[data-knowledge='+id+']').click();a.wait_for_selector('#decor-reading:visible');a.wait_for_function('!document.querySelector("#decor-reading button[type=submit]").disabled')
  links=a.locator('#decor-reading-body > a').evaluate_all('(es)=>es.map(e=>e.href)');check(id+' marker opens actual Zhihu sources',bool(links) and all('zhihu.com/' in x for x in links));check(id+' separate persistent community scope',a.locator('#decor-reading .community-section').get_attribute('data-story-scope')=='decor:'+id)
  a.screenshot(path=str(Q/(id+'-knowledge.png')))
  if id=='teapot':
   text='QA21-'+uuid.uuid4().hex[:8]+' 揭盖续水的故事';a.locator('#decor-reading textarea').fill(text);a.locator('#decor-reading button[type=submit]').click();a.wait_for_function('document.querySelector("#decor-reading .community-state").textContent.startsWith("已发布")');report['testStory']=text
  a.keyboard.press('Escape')
 check('only the four clicked categories are recorded',a.evaluate('TeaDecorKnowledge.discoveries.length===4'))
 other=b.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce');c=other.new_page();enter(c);c.locator('#visit-free').click();c.evaluate('teahouse.teleport(.3,1.3,0,-48)');c.locator('[data-knowledge=teapot]').click();c.wait_for_function('!document.querySelector("#decor-reading button[type=submit]").disabled');check('independent browser reads teapot story from server',text in c.locator('#decor-reading .community-list').inner_text());other.close()
 # Click a physical jar without a marker, using the engine's projected world position.
 a.evaluate('teahouse.teleport(1.8,-4.7,0,-2)');a.wait_for_timeout(300);xy=a.evaluate('''()=>{let i=TeaDecorAssets.newProps.filter(i=>i.id==='canister')[4],v=teahouse.camera.camera.worldToScreen(i.meshes[0].aabb.center),r=teahouse.app.graphicsDevice.canvas.getBoundingClientRect();return{x:v.x+r.left,y:v.y+r.top}}''');a.mouse.click(xy['x'],xy['y']);check('unmarked physical jar is also clickable',a.locator('#decor-reading-title').inner_text()=='青花茶叶罐' and a.locator('#decor-reading').is_visible());a.keyboard.press('Escape')
 a.reload(wait_until='networkidle');a.wait_for_function('window.TeaOpening&&TeaOpening.ready');check('refresh preserves clicked discoveries',a.evaluate('TeaDecorKnowledge.discoveries.length===4'));a.locator('#opening-enter').click();a.wait_for_function('!TeaOpening.active');a.locator('#records-continue').click()
 # Exercise all three ordering methods with their real controls.
 a.locator('[data-station=menu]').click();a.locator('#visit-next').click();a.wait_for_function('TeaMenuBook.diagnostics.settled');a.mouse.click(550,450);a.wait_for_function('TeaMenuBook.diagnostics.selected===0');a.locator('#book-order').click();a.wait_for_function('TeaExperience.snapshot.menu.length===1');check('menu order still delivered',a.evaluate('teahouse.foodState.totalTableCount===1'))
 a.locator('[data-station=trolley]').click();a.locator('#visit-next').click();a.wait_for_function('!document.getElementById("trolley-take").disabled');a.locator('#trolley-take').click();a.locator('[data-food="0"]').click();a.locator('#trolley-take').click();a.wait_for_function('TeaExperience.snapshot.cart.length===1');check('cart order delivered and former table kept',a.evaluate('teahouse.foodState.totalTableCount===2'))
 a.locator('[data-station=paper]').click();a.locator('#visit-next').click();a.locator('[data-quantity="1"]').fill('5');a.locator('#paper-submit').click();a.locator('#paper-submit').click();a.wait_for_function('TeaExperience.snapshot.paper.length===5&&!teahouse.foodState.paperPending');check('paper batch fills five slots without removing former dishes',a.evaluate('teahouse.foodState.totalTableCount===7'))
 # AABB safety is stronger than image-only checks for tea/food separation.
 check('new tea props clear all five food slots',a.evaluate('''()=>{let tea=TeaDecorAssets.newProps.filter(i=>['teapot','teacup'].includes(i.id));let foods=TeaDecorAssets.items.filter(i=>i.id.startsWith('dish-'));return foods.every(f=>tea.every(t=>t.meshes.every(a=>f.meshes.every(b=>!a.aabb.intersects(b.aabb)))))}'''))
 a.locator('#table-compare').click();check('three real methods still unlock comparison',a.locator('.method-comparison thead th').count()==4);a.locator('#explore-close').click();a.locator('#visit-free').click();a.evaluate('teahouse.teleport(1.82,.65,0,-10)');a.screenshot(path=str(Q/'final-room.png'))
 # Static reading should not spend frames rendering the 3D world.
 a.evaluate('TeaDecorKnowledge.open("teacup")');a.wait_for_timeout(400);f=a.evaluate('teahouse.performance.renderedFrames');a.wait_for_timeout(1000);check('reading stops repeated 3D rendering',a.evaluate('teahouse.performance.renderedFrames')-f<=1);a.keyboard.press('Escape')
 mctx=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce');m=mctx.new_page();enter(m);m.locator('#visit-free').click();m.evaluate('teahouse.teleport(.3,1.3,0,-48)');m.locator('[data-knowledge=teapot]').click();m.wait_for_function('!document.querySelector("#decor-reading button[type=submit]").disabled');check('mobile knowledge and sources fit width',m.locator('#decor-reading').evaluate('(e)=>e.getBoundingClientRect().right<=innerWidth&&e.scrollWidth<=e.clientWidth+1'));m.screenshot(path=str(Q/'mobile-knowledge.png'));m.keyboard.press('Escape');m.screenshot(path=str(Q/'mobile-scene.png'));mctx.close()
 check('no runtime script errors',not report['errors']);(Q/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');b.close()
