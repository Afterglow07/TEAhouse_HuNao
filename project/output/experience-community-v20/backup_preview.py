from pathlib import Path
import sqlite3,json,datetime,hashlib
O=Path('output/experience-community-v20');db=Path('output/order-stories-v19/data/community.sqlite3');dest=db.parent/'backups'/('before-v20-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sqlite3');dest.parent.mkdir(exist_ok=True)
with sqlite3.connect(db) as src,sqlite3.connect(dest) as dst:
 src.backup(dst);rows=src.execute('select id,scope from stories order by id').fetchall()
(O/'production-before.json').write_text(json.dumps({'backup':str(dest),'rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
baseline=json.loads((O/'baseline-sha256.json').read_text(encoding='utf-8'));print('backup rows',len(rows));print('baseline format',type(baseline).__name__);print('backup',str(dest))
