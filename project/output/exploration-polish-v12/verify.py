from playwright.sync_api import sync_playwright
from pathlib import Path
import json
O=Path('output/exploration-polish-v12/qa');errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:8126/output/exploration-polish-v12/playcanvas-static/index.html',wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaDecorAssets&&TeaVisit.state.ready',timeout=150000);page.wait_for_function('TeaDecorAssets.items.find(i=>i.id==="tile").meshes[0].material.diffuseMap')
 page.locator('#visit-free').click();page.evaluate('teahouse.teleport(1.82,1.6,0,-17)');page.wait_for_timeout(250);page.screenshot(path=str(O/'full-floor.png'))
 result=page.evaluate('''(()=>{var t=TeaDecorAssets.items.filter(i=>i.id==='tile'),i=t[0],m=i.meshes[0].material,b=i.meshes[0].aabb;return {floorCount:t.length,node:i.node.name,size:[b.halfExtents.x*2,b.halfExtents.z*2],tiling:[m.diffuseMapTiling.x,m.diffuseMapTiling.y],texture:!!m.diffuseMap,chairMarkers:document.querySelectorAll('[data-knowledge=chair]').length,tableMarkers:document.querySelectorAll('[data-knowledge=table]').length,unseen:TeaDecorKnowledge.discoveries.length};})()''')
 assert result['floorCount']==1 and result['node']=='architecture_floor' and result['size'][0]>7 and result['size'][1]>8.8
 assert result['tiling']==[5,5] and result['chairMarkers']==result['tableMarkers']==1 and result['unseen']==0
 page.locator('#app-canvas').focus();page.keyboard.down('w');page.wait_for_timeout(1800);page.keyboard.up('w');assert page.evaluate('teahouse.camera.getPosition().z<-.8')
 page.evaluate('TeaDecorKnowledge.open("tile")');assert page.locator('#decor-reading-body a').count()>0;assert '搭档' not in page.locator('#decor-reading-body').inner_text();page.screenshot(path=str(O/'floor-knowledge.png'));assert not errors
 result['errors']=errors;result['walkPass']=True;result['knowledgePass']=True;(O/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=True));b.close()
