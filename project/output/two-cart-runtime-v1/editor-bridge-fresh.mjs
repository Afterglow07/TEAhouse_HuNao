import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import http from 'node:http';
const child=spawn('node',['<USER_HOME>/AppData/Local/npm-cache/_npx/20d826f10427e92e/node_modules/@playcanvas/editor-mcp-server/cli.mjs','--port','52011'],{stdio:['pipe','pipe','pipe'],windowsHide:true});
child.stderr.on('data',b=>process.stderr.write(b));
let serial=0;const pending=new Map();
createInterface({input:child.stdout}).on('line',line=>{try{const m=JSON.parse(line);if(pending.has(m.id)){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(m.error):p.resolve(m.result);}}catch{}});
function call(method,params={}){return new Promise((resolve,reject)=>{const id=++serial;pending.set(id,{resolve,reject});child.stdin.write(JSON.stringify({jsonrpc:'2.0',id,method,params})+'\n');setTimeout(()=>{if(pending.has(id)){pending.delete(id);reject(new Error('RPC timeout'));}},180000).unref();});}
await call('initialize',{protocolVersion:'2024-11-05',clientInfo:{name:'teahouse-two-carts',version:'1.0'},capabilities:{}});
child.stdin.write(JSON.stringify({jsonrpc:'2.0',method:'notifications/initialized'})+'\n');
http.createServer(async(req,res)=>{try{
 if(req.method==='GET'){res.end(JSON.stringify(await call('tools/list')));return;}
 let data='';for await(const chunk of req)data+=chunk;const job=JSON.parse(data);
 const result=await call('tools/call',{name:job.name,arguments:job.arguments||{}});
 res.setHeader('Content-Type','application/json');res.end(JSON.stringify(result));
}catch(e){res.statusCode=500;res.end(JSON.stringify({error:String(e)}));}}).listen(52053,'127.0.0.1',()=>console.log('BRIDGE_READY'));

