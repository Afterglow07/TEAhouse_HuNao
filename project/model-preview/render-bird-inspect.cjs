const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader','--allow-file-access-from-files']});
 const page=await browser.newPage({viewport:{width:1500,height:1300}});
 const out=path.resolve(__dirname,'../output/bird-model-inspection');fs.mkdirSync(out,{recursive:true});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const variant=process.argv[2]||'';
 try{
  const url=pathToFileURL(path.resolve(__dirname,'bird-inspect.html'));
  if(variant)url.searchParams.set('model','../output/bird-model-inspection/鸟笼-黑面清理试修-'+variant+'.glb');
  await page.goto(url.href);await page.waitForFunction(()=>window.birdReady||window.birdError,{timeout:90000});
  const e=await page.evaluate(()=>window.birdError);if(e)throw Error(e);
  for(const [mode,view] of [['original','angle'],['gray','angle'],['gray','front'],['gray','side']]){
   await page.evaluate(([m,v])=>window.birdInspect.show(m,v),[mode,view]);
   const data=await page.evaluate(()=>window.birdInspect.png());
   fs.writeFileSync(path.join(out,`${variant?variant+'-':''}${mode}-${view}.png`),Buffer.from(data.split(',')[1],'base64'));
  }
  console.log(JSON.stringify({variant,size:await page.evaluate(()=>window.birdInspect.size),errors,out}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
