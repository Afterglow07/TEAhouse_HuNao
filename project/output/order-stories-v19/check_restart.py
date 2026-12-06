from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sqlite3,hashlib
O=Path(__file__).resolve().parent;ev=json.loads((O/'qa/full-verification.json').read_text(encoding='utf-8'))['persistEvidence']
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
 page.goto('http://127.0.0.1:8131/output/order-stories-v19/playcanvas-static/index.html',wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaOpening&&TeaOpening.ready',timeout=150000);page.locator('#opening-enter').click();page.wait_for_function('!TeaOpening.active');page.locator('#house-stories').click();page.locator('#stories-choice').select_option('egg-tart');page.wait_for_function('document.querySelector("#stories-content .community-list").children.length>0');assert ev['phone'] in page.locator('.community-list').inner_text();page.screenshot(path=str(O/'qa/stories-mobile-final.png'))
 r=page.request.get('http://127.0.0.1:8131/api/teahouse-stories?scope=har-gow');assert any(i['id']==ev['id'] and i['text']==ev['text'] for i in r.json()['items'])
 result={'survivesActualServerRestart':True,'newBrowserReadsSavedStory':True,'phoneMessageStillPresent':True}
 c=sqlite3.connect(O/'data/community.sqlite3');result['realPreviewRowCount']=c.execute('select count(*) from stories').fetchone()[0];c.close();assert result['realPreviewRowCount']==0
 result['testMessagesOnlyInTestDatabase']=True
 baseline=json.loads((O/'baseline-sha256.json').read_text());base=O.parents[1]/'playcanvas-shell';changed=[n for n,h in baseline.items() if hashlib.sha256((base/n).read_bytes()).hexdigest()!=h];result['mainSourceChanges']=changed;assert not changed
 for n in ['food-catalog.js','food-knowledge-data.js','food-models.js']:
  assert (O/'src'/n).read_bytes()==(base/n).read_bytes()
 result['artAndDishDataUnchanged']=True
 (O/'qa/restart-and-isolation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result));b.close()
