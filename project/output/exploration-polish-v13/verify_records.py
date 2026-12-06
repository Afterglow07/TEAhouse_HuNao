from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding='utf-8');O=Path(__file__).resolve().parent/'qa';r={'checks':[],'errors':[]}
def check(n,v):
 assert v,n
 r['checks'].append(n);print('PASS',n,flush=True)
def ready(page):page.wait_for_function('window.TeaDecorAssets&&TeaVisit.state.ready',timeout=150000)
def seed(page):page.evaluate('''()=>{localStorage.setItem('teahouse.decor-discoveries.v1',JSON.stringify([{id:'window',name:'满洲窗',openedAt:'2026-12-03T00:00:00Z'}]));localStorage.setItem('teahouse.menu-exploration.v1',JSON.stringify({version:1,experienced:['menu'],read:['choice'],saved:[],questions:['早茶问题'],snapshots:[]}));localStorage.setItem('teahouse.dish-reading.v1','["har-gow"]');localStorage.setItem('unrelated-test','keep');}''')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900});page.on('pageerror',lambda e:r['errors'].append(str(e)))
 page.goto('http://127.0.0.1:8126/output/exploration-polish-v13/playcanvas-static/index.html',wait_until='networkidle',timeout=120000);ready(page)
 check('first visit starts directly',not page.locator('#record-choice').is_visible())
 check('full floor retained',page.evaluate('TeaDecorAssets.items.find(i=>i.id==="tile").node.name==="architecture_floor"'))
 seed(page);page.reload(wait_until='networkidle');ready(page)
 check('return visit offers both choices',page.locator('#records-continue').is_visible() and page.locator('#records-new').is_visible());page.screenshot(path=str(O/'returning-choices.png'))
 check('choice blocks background controls',page.locator('#app-canvas').evaluate('(e)=>e.matches(":modal")===false') and page.evaluate('TeaRecordChoice.active'))
 page.locator('#records-new').click();check('restart requires confirmation',page.locator('#records-confirm').is_visible())
 page.keyboard.press('Escape');check('escape cancels deletion and keeps choice',page.locator('#records-continue').is_visible() and page.evaluate('TeaDecorKnowledge.discoveries.length===1'))
 page.locator('#records-continue').click();check('continue keeps all three record stores',page.evaluate('TeaDecorKnowledge.discoveries.length===1&&TeaExploration.state.questions.length===1&&JSON.parse(localStorage.getItem("teahouse.dish-reading.v1")).length===1'))
 page.locator('#visit-free').click();page.evaluate('teahouse.teleport(1.82,1.6,0,-17)');page.locator('#app-canvas').focus();page.keyboard.down('w');page.wait_for_timeout(700);page.keyboard.up('w');check('continue restores walking',page.evaluate('teahouse.camera.getPosition().z<1.0'))
 page.locator('#free-notes').click();page.locator('#records-reset').click();check('notebook offers reset with confirmation',page.locator('#records-confirm').is_visible());page.screenshot(path=str(O/'reset-confirm.png'))
 page.locator('#records-cancel').click();check('cancel returns to notebook without clearing',page.locator('#explore-panel').is_visible() and page.evaluate('TeaDecorKnowledge.discoveries.length===1'))
 page.locator('#records-reset').click()
 with page.expect_navigation(wait_until='networkidle',timeout=120000):page.locator('#records-confirm').click()
 ready(page);check('reset clears live saved discoveries and questions',page.evaluate('TeaDecorKnowledge.discoveries.length===0&&TeaExploration.state.questions.length===0&&TeaExploration.state.snapshots.length===0'))
 check('reset removes three exact storage keys',page.evaluate('["teahouse.decor-discoveries.v1","teahouse.menu-exploration.v1","teahouse.dish-reading.v1"].every(k=>localStorage.getItem(k)===null)'))
 check('unrelated browser data preserved',page.evaluate('localStorage.getItem("unrelated-test")==="keep"'))
 check('fresh start does not reopen choice',not page.locator('#record-choice').is_visible())
 # Re-enter on a phone viewport and use the entry-page reset path.
 seed(page);page.set_viewport_size({'width':390,'height':844});page.reload(wait_until='networkidle');ready(page);page.screenshot(path=str(O/'returning-mobile.png'));check('phone choice fits viewport',page.locator('#record-choice').evaluate('(e)=>{var r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight;}'))
 page.locator('#records-new').click()
 with page.expect_navigation(wait_until='networkidle',timeout=120000):page.locator('#records-confirm').click()
 ready(page);check('entry-page reset clears previous readings',page.evaluate('!TeaRecordChoice.hasRecords()&&TeaDecorKnowledge.discoveries.length===0'))
 check('no browser script errors',not r['errors']);(O/'record-verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');b.close()
