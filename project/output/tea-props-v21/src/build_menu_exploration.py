"""Make a versioned native build without replacing the prior runtime or source GLBs."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote
sys.stdout.reconfigure(encoding='utf-8')

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/menu-exploration-v1'
BUILD = OUT / 'playcanvas-static'
source = ROOT / 'output/steamer-runtime-v2/playcanvas-static'
shutil.copytree(source, BUILD, dirs_exist_ok=True)
index=BUILD/'index.html'
index.write_text(re.sub(r'<title>.*?</title>','<title>胡闹茶楼 · 点法与探索</title>',index.read_text(encoding='utf-8'),flags=re.S),encoding='utf-8')
subprocess.run([sys.executable, str(ROOT/'playcanvas-shell/package_playcanvas.py'), str(OUT/'tea-stack-experience.js')], check=True)
config_path = BUILD / 'config.json'
config = json.loads(config_path.read_text(encoding='utf-8'))
entry = config['assets']['318753035']['file']
target = (BUILD / unquote(entry['url'])).resolve()
assert target.is_relative_to(BUILD.resolve())
script = (OUT/'tea-stack-experience.js').read_bytes()
target.write_bytes(script)
entry.update(hash=hashlib.md5(script).hexdigest(), size=len(script))
config_path.write_text(json.dumps(config, ensure_ascii=False), encoding='utf-8')
shutil.make_archive(str(OUT/'playcanvas-menu-exploration'), 'zip', BUILD)
print(json.dumps({'build':str(BUILD), 'scriptBytes':len(script), 'priorBuildPreserved':True}, ensure_ascii=False))
