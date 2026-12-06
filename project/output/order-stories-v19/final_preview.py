from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sqlite3
O=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:8126/output/order-stories-v19/playcanvas-static/index.html?v=release-19',wait_until='networkidle',timeout=120000);page.wait_for_function('window.TeaOpening&&TeaOpening.ready',timeout=150000);page.locator('#opening-enter').click();page.wait_for_function('!TeaOpening.active')
 page.locator('[data-station="menu"]').click();page.locator('#visit-next').click();page.wait_for_function('TeaMenuBook.diagnostics.settled');page.mouse.click(550,450);page.wait_for_function('TeaMenuBook.diagnostics.selected===0');count=page.evaluate('teahouse.foodState.counts[0]');page.locator('#book-order').click();page.locator('#order-return').click();assert page.evaluate('teahouse.foodState.counts[0]')==count and page.evaluate('TeaExperience.snapshot.menu.length===0')
 page.locator('[data-station="paper"]').click();page.locator('.paper-marker').click();page.screenshot(path=str(O/'qa/final-paper-preview.png'));page.locator('#paper-close').click();page.locator('#house-stories').click();page.wait_for_function('document.querySelector("#stories-content .community-load").textContent.startsWith("还没有")');page.screenshot(path=str(O/'qa/final-empty-community-preview.png'));assert not errors
 c=sqlite3.connect(O/'data/community.sqlite3');count=c.execute('SELECT count(*) FROM stories').fetchone()[0];c.close();assert count==0
 (O/'qa/final-preview.json').write_text(json.dumps({'actualPreviewPort':8126,'menuCancellationRestoresStock':True,'noTestStoriesInRealPreview':True,'realPreviewRows':count,'errors':errors},indent=2),encoding='utf-8');print('Actual production preview checked; shared story DB empty; menu cancellation restores stock');b.close()
