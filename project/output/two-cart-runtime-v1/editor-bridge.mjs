import { Client } from 'file:///<USER_HOME>/AppData/Local/npm-cache/_npx/20d826f10427e92e/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js';
import { StdioClientTransport } from 'file:///<USER_HOME>/AppData/Local/npm-cache/_npx/20d826f10427e92e/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js';
import http from 'node:http';
const client=new Client({name:'teahouse-two-carts',version:'1.0.0'});
await client.connect(new StdioClientTransport({command:'node',args:['<USER_HOME>/AppData/Local/npm-cache/_npx/20d826f10427e92e/node_modules/@playcanvas/editor-mcp-server/cli.mjs']}));
http.createServer(async(req,res)=>{try{
 if(req.method==='GET'){res.end(JSON.stringify(await client.listTools()));return;}
 let data='';for await(const chunk of req)data+=chunk;
 const job=JSON.parse(data);const result=await client.callTool({name:job.name,arguments:job.arguments||{}},undefined,{timeout:180000});
 res.setHeader('Content-Type','application/json');res.end(JSON.stringify(result));
}catch(e){res.statusCode=500;res.end(JSON.stringify({error:String(e)}));}}).listen(52050,'127.0.0.1',()=>console.log('BRIDGE_READY'));

