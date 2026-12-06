"""Update the downloaded PlayCanvas build with the same locally packaged project script."""
from pathlib import Path
from urllib.parse import unquote
import json,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/steamer-runtime-v2';BUILD=(OUT/'playcanvas-static').resolve()
config=BUILD/'config.json';data=json.loads(config.read_text(encoding='utf-8'));entry=data['assets']['318753035']['file']
target=(BUILD/unquote(entry['url'])).resolve();assert target.is_relative_to(BUILD)
source=(OUT/'tea-stack-experience.js').read_bytes();target.write_bytes(source);entry['hash']=hashlib.md5(source).hexdigest();entry['size']=len(source)
config.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8');print('Synchronized PlayCanvas build script',entry['hash'])
