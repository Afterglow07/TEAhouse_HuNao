from pathlib import Path
import sqlite3,json,urllib.request
O=Path(__file__).resolve().parent;run=json.loads((O/'qa/verification.json').read_text(encoding='utf-8'))['run']
with sqlite3.connect(O/'qa/test-questions.sqlite3') as c:
 row=c.execute('SELECT q.id,q.text,count(a.id) FROM tea_questions q JOIN tea_answers a ON a.question_id=q.id WHERE q.text LIKE ? GROUP BY q.id ORDER BY q.id DESC LIMIT 1',(run+'%',)).fetchone()
assert row and row[2]>0
with urllib.request.urlopen('http://127.0.0.1:8133/api/teahouse-questions?id='+str(row[0])) as r:d=json.load(r)
result={'serverRestartKeepsQuestion':d['question']['text']==row[1],'serverRestartKeepsAnswers':len(d['answers'])==row[2] and run in d['answers'][0]['text']}
assert all(result.values());(O/'qa/persistence.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(result)
