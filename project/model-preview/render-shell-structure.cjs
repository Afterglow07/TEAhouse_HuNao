const {chromium}=require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path');
(async()=>{const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader','--allow-file-access-from-files']});
const page=await browser.newPage({viewport:{width:1800,height:1400}});const errors=[];page.on('pageerror',e=>errors.push(e.message));
const out=path.resolve(__dirname,'../output/modular-assets/storefront-structure-v1');fs.mkdirSync(out,{recursive:true});
try{await page.goto('file:///'+path.resolve(__dirname,'shell-structure.html').replaceAll('\\','/'));await page.waitForFunction(()=>window.structureReady);
const names={full:'01-完整斜视图',front:'02-正视图',back:'03-后视图',left:'04-左视图',right:'05-右视图'};const views=[];
for(const [view,name]of Object.entries(names)){views.push(await page.evaluate(v=>window.shellStructure.setView(v),view));const data=await page.evaluate(()=>window.shellStructure.getPNG());fs.writeFileSync(path.join(out,name+'.png'),Buffer.from(data.split(',')[1],'base64'));}
if(errors.length)throw Error(errors.join('\n'));fs.writeFileSync(path.join(out,'结构参数与检查.json'),JSON.stringify({design:await page.evaluate(()=>window.shellStructure.design),views,errors},null,2));console.log(JSON.stringify({output:out,views:views.length,errors}));
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
