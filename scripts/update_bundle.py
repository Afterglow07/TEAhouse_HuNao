"""Refresh PlayCanvas metadata after editing the current release bundle."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/'project/output/tea-card-watercolor-v25/deploy-public-v1'
path=APP/'config.json'
config=json.loads(path.read_text(encoding='utf-8'))
entry=config['assets']['318753035']['file']
data=(APP/entry['url']).read_bytes()
entry.update(size=len(data),hash=hashlib.md5(data).hexdigest())
path.write_text(json.dumps(config,ensure_ascii=False),encoding='utf-8')
print('Updated',entry['url'],entry['size'])
