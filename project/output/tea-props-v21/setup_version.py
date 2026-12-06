from pathlib import Path
import shutil
O=Path(__file__).resolve().parent;B=O.parent/'experience-community-v20'
for name in ['src','references']:shutil.copytree(B/name,O/name,dirs_exist_ok=True)
for name in ['build_native.py','community_server.py','launch_preview.py','models-all.json','model-inventory.json']:
 if name=='model-inventory.json':continue
 shutil.copy2(B/name,O/name)
p=O/'build_native.py';p.write_text(p.read_text(encoding='utf-8').replace('output/experience-community-v20','output/tea-props-v21'),encoding='utf-8')
p=O/'launch_preview.py';p.write_text(p.read_text(encoding='utf-8').replace('output/experience-community-v20','output/tea-props-v21'),encoding='utf-8')
shutil.copy2(B/'model-inventory.json',O/'decor-model-inventory.json')
print('v21 source copied; prior versions unchanged')
