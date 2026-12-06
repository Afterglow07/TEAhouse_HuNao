from pathlib import Path
from playwright.sync_api import sync_playwright
import json
OUT=Path(__file__).resolve().parent;ROOT=OUT.parent.parent;URL='http://127.0.0.1:8126/output/adaptive-reflection-v5/playcanvas-static/index.html?v=reflection-5&free=1'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='msedge');unit=b.new_page();cases={
 'start':([],[],['overview','coexist']),
 'menu':([('menu',0)],[],['overview','coexist']),
 'trolley':([('trolley',7)],[1],['overview','coexist']),
 'both':([('menu',0),('trolley',1)],[0],['overview','choice','arrival','coexist']),
 'same':([('menu',0),('trolley',0)],[0],['overview','choice','arrival','same','coexist']),
 'carts':([('trolley',0)],[0,1],['overview','carts','coexist']),
 'repeat':([('menu',0),('menu',1)],[],['overview','repeat','coexist'])}
 results={}
 for version,(orders,carts,available) in cases.items():
  unit.goto('about:blank');unit.add_script_tag(path=str(ROOT/'playcanvas-shell/food-catalog.js'));unit.add_script_tag(path=str(ROOT/'playcanvas-shell/experience-record.js'))
  unit.evaluate("document.dispatchEvent(new CustomEvent('teahouse:serving-cancelled',{detail:{mode:'menu',index:0}}))")
  for i in carts:unit.evaluate("i=>document.dispatchEvent(new CustomEvent('teahouse:cart-arrived',{detail:{cart:i}}))",i)
  for mode,i in orders:unit.evaluate("d=>document.dispatchEvent(new CustomEvent('teahouse:dish-served',{detail:d}))",{'mode':mode,'index':i})
  got=unit.evaluate('TeaExperience.snapshot');assert got['version']==version,got;assert got['available']==available,got;assert len(got['menu'])+len(got['cart'])==len(orders);results[version]=got
 unit.close()
 c=b.new_context(viewport={'width':1440,'height':960});c.add_init_script("if(!localStorage.getItem('seeded')){localStorage.setItem('teahouse.menu-exploration.v1',JSON.stringify({version:1,experienced:['menu','trolley'],saved:['choice'],read:[],questions:[]}));localStorage.setItem('seeded','1');}")
 pg=c.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(URL,wait_until='networkidle',timeout=120000);pg.wait_for_function('window.teahouse&&teahouse.foodState.ready',timeout=120000)
 pg.locator('#explore-launch').click();assert pg.locator('#explore-title').inner_text()=='还没有完成点单，先试一份';assert pg.locator('[data-difference="choice"]').count()==0;assert pg.locator('#explore-save').is_disabled();pg.screenshot(path=str(OUT/'qa/no-current-experience.png'))
 pg.locator('#explore-close').click()
 pg.evaluate("document.dispatchEvent(new CustomEvent('teahouse:dish-served',{detail:{mode:'menu',index:0}}))")
 pg.locator('#explore-launch').click();assert '菜单点单 1 份：水晶虾饺' in pg.locator('#explore-session').inner_text();assert pg.locator('[data-difference="choice"]').count()==0;assert not pg.locator('#explore-slider').is_visible();pg.locator('#explore-save').click();old=pg.evaluate('TeaExploration.state.snapshots[0]');assert '已保存 2 条发现' in pg.locator('#explore-summary').inner_text();pg.screenshot(path=str(OUT/'qa/menu-only.png'))
 pg.locator('#explore-close').click();pg.evaluate("document.dispatchEvent(new CustomEvent('teahouse:dish-served',{detail:{mode:'menu',index:1}}))");pg.locator('#explore-launch').click();assert pg.locator('[data-difference="repeat"]').count()==1;pg.locator('[data-difference="repeat"]').click();pg.locator('#explore-save').click();assert pg.evaluate('TeaExploration.state.snapshots[0]')==old
 pg.locator('#explore-close').click();pg.evaluate("document.dispatchEvent(new CustomEvent('teahouse:dish-served',{detail:{mode:'trolley',index:0}}));document.dispatchEvent(new CustomEvent('teahouse:cart-arrived',{detail:{cart:0}}));document.dispatchEvent(new CustomEvent('teahouse:cart-arrived',{detail:{cart:1}}));")
 pg.locator('#explore-launch').click();assert pg.locator('#explore-title').inner_text()=='同一道点心，你试了两种点法';assert pg.locator('#explore-slider').is_visible();assert pg.locator('[data-difference="same"]').count()==1;assert pg.locator('[data-difference="carts"]').count()==1;pg.locator('[data-difference="same"]').click();assert '水晶虾饺' in pg.locator('#explore-copy').inner_text();pg.locator('#explore-save').click();pg.screenshot(path=str(OUT/'qa/same-dish-and-multiple-branches.png'))
 pg.locator('[data-difference="carts"]').click();pg.screenshot(path=str(OUT/'qa/two-cart-observation.png'))
 pg.locator('#explore-tab-background').click();assert '菜单点单 2 份' in pg.locator('#explore-copy').inner_text();pg.locator('#explore-tab-notebook').click();assert '旧版参考' in pg.locator('#explore-saved-list').inner_text();pg.locator('#explore-export').click();record=pg.locator('#explore-record').input_value();assert old['text'] in record and '水晶虾饺' in record
 count=pg.evaluate('TeaExploration.state.snapshots.length');pg.set_viewport_size({'width':390,'height':844});assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth');pg.screenshot(path=str(OUT/'qa/mobile-notebook.png'))
 pg.reload(wait_until='networkidle');pg.wait_for_function('window.teahouse&&teahouse.foodState.ready');assert pg.evaluate('TeaExperience.snapshot.version')=='start';assert pg.evaluate('TeaExploration.state.snapshots.length')==count;pg.locator('#explore-notebook').click();assert old['title'] in pg.locator('#explore-saved-list').inner_text()
 assert not errors,errors
 (OUT/'qa/adaptive-verification.json').write_text(json.dumps({'ruleFixtures':results,'legacyNotCurrent':True,'savedSnapshotsImmutable':True,'exportContainsActualOrders':True,'reloadStartsNewSessionAndKeepsNotebook':True,'mobileChecked':True,'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8');c.close();b.close();print('Seven rule fixtures, adaptive UI, legacy migration, snapshots, export, reload and mobile passed.')
