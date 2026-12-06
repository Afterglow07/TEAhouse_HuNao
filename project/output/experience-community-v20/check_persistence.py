from pathlib import Path
import json,urllib.request
O=Path('output/experience-community-v20');qa=O/'qa';r=json.loads((qa/'verification.json').read_text(encoding='utf-8'));print('Checks:',len(r['checks']));persist={}
for scope,key in [('decor:window','window'),('house','house')]:
 with urllib.request.urlopen('http://127.0.0.1:8131/api/teahouse-stories?scope='+scope) as response:data=json.load(response)
 persist[scope]=any(x['text']==r['testText'][key] for x in data['items'])
assert all(persist.values());(qa/'restart-persistence.json').write_text(json.dumps(persist,indent=2),encoding='utf-8');print('After actual QA server restart:',persist)
