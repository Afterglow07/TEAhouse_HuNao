const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const fs=require('node:fs');const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']});
 const context=await browser.newContext({viewport:{width:1440,height:960},deviceScaleFactor:1});
 const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const qa=path.join(__dirname,'qa');fs.mkdirSync(qa,{recursive:true});
 try{
  const response=await page.goto('http://127.0.0.1:5180',{waitUntil:'networkidle'});if(response.status()!==200)throw Error('Page status');
  await page.waitForFunction(()=>window.teahouse?.rendered,{timeout:20000});
  await page.screenshot({path:path.join(qa,'day.png'),fullPage:true});
  await page.getByRole('button',{name:'夜里',exact:true}).click();
  await page.waitForFunction(()=>window.teahouse.mode==='night'&&window.teahouse.lightMode===1);
  await page.waitForTimeout(1600);
  if(await page.locator('#time-display').textContent()!=='22:00')throw Error('Time label');
  await page.locator('summary').click();
  if(!await page.locator('#finding a').getAttribute('href').then(s=>s.includes('2055340641928975336')))throw Error('Wrong source');
  await page.screenshot({path:path.join(qa,'night.png'),fullPage:true});
  await page.getByRole('button',{name:'夜茶后来怎样了？',exact:true}).click();
  if(!await page.locator('#detail').textContent().then(s=>s.includes('没有说明停开的具体原因')))throw Error('Unsupported cause guard');
  await page.getByRole('button',{name:'快到中午才去呢？',exact:true}).click();
  if(await page.locator('#detail .comparison').count()!==2)throw Error('Comparison missing');
  await page.getByRole('button',{name:'点心车里有什么记忆？',exact:true}).click();
  if(!await page.locator('#detail a').getAttribute('href').then(s=>s.includes('157152490')))throw Error('Cart source');
  await page.getByRole('button',{name:'收起，继续改茶楼'}).click();
  await page.getByRole('button',{name:'保存这间茶楼'}).click();
  await page.reload({waitUntil:'networkidle'});await page.waitForFunction(()=>window.teahouse?.rendered);
  if(await page.locator('#time-display').textContent()!=='22:00')throw Error('Saved time not restored');
  if(!await page.locator('#open-question').textContent().then(s=>s.includes('为什么停开')))throw Error('Question not restored');
  await page.getByRole('button',{name:'白天',exact:true}).click();await page.getByRole('button',{name:'夜里',exact:true}).click();await page.getByRole('button',{name:'白天',exact:true}).click();
  if(await page.locator('#time-display').textContent()!=='10:00')throw Error('Latest state inconsistent');
  await page.setViewportSize({width:768,height:1024});await page.waitForTimeout(300);await page.screenshot({path:path.join(qa,'tablet.png'),fullPage:true});
  await page.setViewportSize({width:390,height:844});await page.waitForTimeout(300);await page.screenshot({path:path.join(qa,'mobile.png'),fullPage:true});
  if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))throw Error('Mobile horizontal overflow');
  const report={status:'passed',checks:['3D frame rendered','day/night and display consistent','valid source URLs','followup retains evidence limits','two-experience comparison','cart memory','save/reload restores mode and question','rapid changes keep latest mode','768 and 390px responsive'],objects:await page.evaluate(()=>window.teahouse.sceneObjects),pageErrors:errors};
  if(errors.length)throw Error(errors.join('\n'));fs.writeFileSync(path.join(qa,'report.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
