const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const fs=require('node:fs');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']});
 try{
  const p=await browser.newPage({viewport:{width:1365,height:900}}),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto('http://127.0.0.1:5181/',{waitUntil:'networkidle'});
  await p.waitForFunction(()=>window.modelPreview?.ready,null,{timeout:90000});
  await p.waitForTimeout(500);
  const camera=await p.evaluate(()=>window.modelPreview.camera),times=[];
  for(const id of ['morning','noon','night']){
   await p.locator('#'+id).click();
   await p.waitForFunction(()=>!window.modelPreview.lightTransitioning);
   const state=await p.evaluate(()=>({time:window.modelPreview.mode,light:window.modelPreview.lighting,camera:window.modelPreview.camera,title:document.querySelector('#discovery-title').textContent}));
   assert.equal(state.time,id);assert(camera.every((v,i)=>Math.abs(v-state.camera[i])<1e-8),'Time selection moved the camera');
   assert.equal(await p.locator('.light [aria-pressed="true"]').count(),1);
   await p.screenshot({path:`model-preview/qa/time-${id}.png`,fullPage:true});
   for(let i=0;i<2;i++){
    await p.locator('#followup-options button').nth(i).click();assert(await p.locator('#followup-result').isVisible());
    assert.match(await p.locator('#followup-link').getAttribute('href'),/^https:\/\/www.zhihu.com\/question\/\d+\/answer\/\d+$/);
    await p.locator('#close-followup').click();assert(!await p.locator('#followup-result').isVisible());
   }
   times.push(state);
  }
  assert(times[1].light.sun>times[0].light.sun);assert(times[2].light.warm>times[0].light.warm);
  await p.locator('#morning').click();await p.waitForTimeout(180);await p.locator('#noon').click();await p.waitForTimeout(180);await p.locator('#night').click();
  await p.waitForFunction(()=>!window.modelPreview.lightTransitioning);assert.equal(await p.evaluate(()=>window.modelPreview.mode),'night');
  await p.locator('#source-details summary').click();assert(await p.locator('#source-link').isVisible());
  await p.emulateMedia({reducedMotion:'reduce'});await p.locator('#noon').click();await p.waitForFunction(()=>!window.modelPreview.lightTransitioning);
  assert.equal(await p.evaluate(()=>window.modelPreview.mode),'noon');
  await p.setViewportSize({width:390,height:844});await p.waitForTimeout(600);
  await p.screenshot({path:'model-preview/qa/time-mobile.png',fullPage:true});
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Mobile horizontal overflow');
  await p.locator('#source-details summary').click();await p.screenshot({path:'model-preview/qa/time-mobile-source.png',fullPage:true});
  await p.setViewportSize({width:1365,height:900});await p.locator('#night').click();await p.waitForFunction(()=>!window.modelPreview.lightTransitioning);
  const download=p.waitForEvent('download');await p.locator('#capture').click();assert.equal((await download).suggestedFilename(),'胡闹茶楼-夜里.png');
  assert.deepEqual(errors,[]);assert(!await p.locator('#error').isVisible());
  const report={passed:true,times,checks:['three lighting states','time selection preserves camera','six follow-ups','sources','rapid switching','reduced motion','390px layout','PNG filename'],errors};
  fs.writeFileSync('model-preview/qa/time-report.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
