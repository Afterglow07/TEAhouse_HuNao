from pathlib import Path
import json,re
O=Path(__file__).resolve().parent;p=O/'src/decor-assets.js';s=p.read_text(encoding='utf-8');rows=json.loads((O/'qa/cabinet-support.json').read_text());arr=[[r['x'],round(r['y'],5),r['scale']] for r in rows]
s=s.replace('[[1.03,1.03,1],[1.73,1.03,.90],[2.42,1.03,1.05],[1.03,1.41,.88],[2.42,1.76,1]]',json.dumps(arr));p.write_text(s,encoding='utf-8')
rows=json.loads((O/'model-inventory.json').read_text(encoding='utf-8'));
for row in rows:row['bytes']=(O/'models'/row['file']).stat().st_size
(O/'model-inventory.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('shelf contact and final model sizes updated')
