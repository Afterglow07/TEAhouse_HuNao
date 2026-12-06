const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const {execFile}=require('node:child_process');
const root=__dirname,model=path.resolve(root,'..','Hi3D茶楼模型.glb');
const mime={'.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.html':'text/html; charset=utf-8','.glb':'model/gltf-binary'};

// 知乎 CLI 路径：本机默认位置；换机器可用环境变量 ZHIHU_CLI 指定，无需改代码。
// 凭证由 CLI 自身的本机配置提供，不写在本项目任何文件里。
const CLI=process.env.ZHIHU_CLI||'<USER_HOME>/AppData/Local/ZhihuCLI/current/zhihu-cli.exe';
const CLI_TIMEOUT=25000;

function sendJSON(res,code,obj){
  // 允许从本地静态预览（file:// 或其它本地端口）跨域调用本机接口。
  res.writeHead(code,{
    'Content-Type':'application/json; charset=utf-8',
    'Cache-Control':'no-store',
    'Access-Control-Allow-Origin':'*',
    'Access-Control-Allow-Methods':'POST, OPTIONS',
    'Access-Control-Allow-Headers':'Content-Type'
  });
  res.end(JSON.stringify(obj));
}

function runCLI(args){
  return new Promise((resolve,reject)=>{
    execFile(CLI,args,{timeout:CLI_TIMEOUT,maxBuffer:8*1024*1024,windowsHide:true},(err,stdout,stderr)=>{
      if(err){reject(new Error(String(stderr||err.message||'CLI 调用失败').slice(0,300)));return;}
      try{resolve(JSON.parse(stdout));}catch(e){reject(new Error('CLI 返回内容无法解析'));}
    });
  });
}

function parseAnswer(raw){
  const content=raw&&raw.choices&&raw.choices[0]&&raw.choices[0].message&&raw.choices[0].message.content;
  return typeof content==='string'?content:null;
}

function parseSearch(raw){
  const items=raw&&raw.Data&&raw.Data.Items;
  if(!Array.isArray(items))return [];
  return items.map(it=>({
    title:it.Title||it.Headline||'（无标题）',
    url:it.Url||'',
    excerpt:String(it.ContentText||'').replace(/\s+/g,' ').slice(0,240),
    author:it.AuthorName||'',
    votes:typeof it.VoteUpCount==='number'?it.VoteUpCount:null
  })).filter(x=>x.url).slice(0,4);
}

function handleAsk(req,res){
  let body='';
  req.on('data',chunk=>{body+=chunk;if(body.length>4000)req.destroy();});
  req.on('end',async()=>{
    let query='';
    try{query=JSON.parse(body).query||'';}catch{}
    query=String(query).trim().slice(0,200);
    if(!query){sendJSON(res,400,{ok:false,error:'请先输入一个问题。'});return;}
    if(!fs.existsSync(CLI)){
      sendJSON(res,503,{ok:false,error:'本机未找到知乎 CLI，请检查 ZHIHU_CLI 环境变量指向。'});
      return;
    }
    // 三条命令并发：直答出综合答案，知乎/全网各出可追溯的原文来源。
    const [answerRes,zhihuRes,webRes]=await Promise.allSettled([
      runCLI(['answer','--query',query]),
      runCLI(['search','zhihu','--query',query,'--count','4']),
      runCLI(['search','global','--query',query,'--count','4'])
    ]);
    const errors=[];
    const answer=answerRes.status==='fulfilled'?parseAnswer(answerRes.value):null;
    const zhihu=zhihuRes.status==='fulfilled'?parseSearch(zhihuRes.value):[];
    const web=webRes.status==='fulfilled'?parseSearch(webRes.value):[];
    if(answerRes.status==='rejected')errors.push('综合答案：'+answerRes.reason.message);
    if(zhihuRes.status==='rejected')errors.push('知乎来源：'+zhihuRes.reason.message);
    if(webRes.status==='rejected')errors.push('全网来源：'+webRes.reason.message);
    if(!answer&&!zhihu.length&&!web.length){
      sendJSON(res,502,{ok:false,error:'搜索没有拿到结果，请稍后再试。',errors});
      return;
    }
    sendJSON(res,200,{ok:true,query,answer,zhihu,web,errors});
  });
}

http.createServer((req,res)=>{
  let name;
  try{name=decodeURIComponent(new URL(req.url,'http://localhost').pathname);}catch{res.writeHead(400).end();return;}
  if(name==='/api/ask'){
    // 浏览器跨域预检：直接放行，避免 file:// 预览时 POST 被拦。
    if(req.method==='OPTIONS'){
      res.writeHead(204,{
        'Access-Control-Allow-Origin':'*',
        'Access-Control-Allow-Methods':'POST, OPTIONS',
        'Access-Control-Allow-Headers':'Content-Type',
        'Access-Control-Max-Age':'86400'
      }).end();
      return;
    }
    if(req.method!=='POST'){sendJSON(res,405,{ok:false,error:'请用 POST 提交问题。'});return;}
    handleAsk(req,res);return;
  }
  const file=name==='/model.glb'?model:path.resolve(root,'.'+(name==='/'?'/index.html':name));
  if(file!==model&&!file.startsWith(root+path.sep)){res.writeHead(403).end();return;}
  fs.stat(file,(err,st)=>{
    if(err||!st.isFile()){res.writeHead(404).end('Not found');return;}
    res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream','Content-Length':st.size,'Cache-Control':'no-store'});
    fs.createReadStream(file).pipe(res);
  });
}).listen(5181,'127.0.0.1',()=>console.log('Model preview http://127.0.0.1:5181'));
