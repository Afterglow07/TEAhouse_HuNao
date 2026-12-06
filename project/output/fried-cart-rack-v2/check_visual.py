from playwright.sync_api import sync_playwright
from pathlib import Path
import json
OUT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel="msedge",args=["--enable-webgl","--ignore-gpu-blocklist"])
 page=b.new_page(viewport={"width":1440,"height":960});errors=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 page.goto("http://127.0.0.1:8126/output/fried-cart-rack-v2/playcanvas-static/index.html?cart=1&v=rack-2",wait_until="networkidle",timeout=120000)
 page.wait_for_function("window.teahouse&&teahouse.foodState.ready",timeout=120000)
 page.wait_for_function("teahouse.foodState.trolleyTime===1",timeout=20000)
 page.locator("#trolley-take").click()
 page.wait_for_timeout(1800)
 page.screenshot(path=str(OUT/"qa/local-steamed.png"))
 print(json.dumps({"state":page.evaluate("teahouse.foodState"),"errors":errors},ensure_ascii=False))
 page.locator("#trolley-switch").click()
 page.wait_for_function("teahouse.foodState.activeCart===1 && teahouse.foodState.trolleyTime===1 && !teahouse.foodState.switching",timeout=20000)
 page.locator("#trolley-take").click()
 page.wait_for_timeout(1000);page.screenshot(path=str(OUT/"qa/local-fried.png"))
 print("FRIED",page.locator("#trolley-choices").inner_text())
 (OUT/"qa/local-initial.json").write_text(json.dumps({"state":page.evaluate("teahouse.foodState"),"errors":errors},ensure_ascii=False,indent=2),encoding="utf-8")
 b.close()


