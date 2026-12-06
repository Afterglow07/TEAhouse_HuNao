from pathlib import Path
import sqlite3,json,hashlib
o=Path(__file__).resolve().parent
before=json.loads((o/'production-before.json').read_text())
with sqlite3.connect(o.parent/'order-stories-v19/data/community.sqlite3') as c:
 now={t:{'count':len(rows),'sha256':hashlib.sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest()} for t in before for rows in [c.execute('SELECT * FROM '+t+' ORDER BY 1').fetchall()]}
assert now==before,'Public records changed'
(o/'qa/live-data-preserved.json').write_text(json.dumps(now,indent=2))
print('Public database preserved:',{t:v['count'] for t,v in now.items()})
