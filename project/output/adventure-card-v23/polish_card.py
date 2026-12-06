from pathlib import Path
O=Path(__file__).resolve().parent;p=O/'src/adventure-card.js';s=p.read_text(encoding='utf-8')
s=s.replace("return {title:'这一桌，还有新的发现',orders:order,", "var cooking={};order.forEach(function(o){var k=o.id==='egg-tart'?'烘焙点心':o.id==='turnip-cake'?'香煎点心':['spring-roll','ham-sui-gok','taro-puff','sesame-ball'].includes(o.id)?'煎炸点心':'蒸点';cooking[k]=(cooking[k]||0)+o.count;});return {title:'这一桌，还有新的发现',cooking:cooking,orders:order,")
s=s.replace("['用过的点单方式',card.methods.join('、')||'尚未完成点单'],", "['用过的点单方式',card.methods.join('、')||'尚未完成点单'],['这一桌的做法',Object.keys(card.cooking||{}).map(function(k){return k+' '+card.cooking[k]+' 份';}).join('、')||'先点一份，再看看不同做法'],")
s=s.replace("busy=true;button.disabled=true;", "busy=true;dialog.querySelector('#adventure-save').disabled=true;button.disabled=true;")
s=s.replace("finally{busy=false;button.disabled=false;", "finally{busy=false;dialog.querySelector('#adventure-save').disabled=false;button.disabled=false;")
p.write_text(s,encoding='utf-8')
p=O/'src/adventure-card.css';s=p.read_text(encoding='utf-8')+'\n#adventure-card>header>button{white-space:nowrap;flex-shrink:0}.table-heading h1{white-space:nowrap;flex-shrink:0}.table-links{min-width:0;justify-content:flex-end}\n';p.write_text(s,encoding='utf-8')
print('cooking breakdown and card header refined')
