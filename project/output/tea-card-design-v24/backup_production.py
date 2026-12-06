from pathlib import Path
import sqlite3,json,hashlib
O=Path(__file__).resolve().parent;db=O.parent/'order-stories-v19/data/community.sqlite3'
with sqlite3.connect(db) as c:
 tables=[r[0] for r in c.execute('SELECT name FROM sqlite_master WHERE type="table" AND name NOT LIKE "sqlite_%"')]
 rows={t:c.execute('SELECT * FROM '+t+' ORDER BY 1').fetchall() for t in tables}
 with sqlite3.connect(O/'production-before.sqlite3') as dst:c.backup(dst)
 report={t:{'count':len(data),'sha256':hashlib.sha256(json.dumps(data,ensure_ascii=False).encode()).hexdigest()} for t,data in rows.items()}
(O/'production-before.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('Backed up existing data:',{t:r['count'] for t,r in report.items()})
