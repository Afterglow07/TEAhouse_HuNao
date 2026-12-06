from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
old=root/'tea-card-design-v24';new=root/'tea-card-watercolor-v25'
new.mkdir(exist_ok=True)
for name in ['src','models','references']:
 shutil.copytree(old/name,new/name,dirs_exist_ok=True)
for name in ['build_native.py','community_server.py','question_service.py','adventure_service.py','public_config.py','launch_preview.py','model-inventory.json','decor-model-inventory.json','backup_production.py','verify_design.py']:
 shutil.copy2(old/name,new/name)
for path in [new/'build_native.py',new/'community_server.py',new/'launch_preview.py',new/'src/decor-assets.js',new/'verify_design.py']:
 text=path.read_text(encoding='utf-8').replace('tea-card-design-v24','tea-card-watercolor-v25').replace(':8135',':8136')
 path.write_text(text,encoding='utf-8')
assets=new/'src/assets';assets.mkdir(exist_ok=True)
base=Path('<USER_HOME>/.codex/generated_images/01a2465c-5a1a-7203-a934-45cf3ffaf5cb')
shutil.copy2(base/'exec-63266baf-5c8d-47a6-acc9-32c2f5131301.png',assets/'tea-card-watercolor.png')
shutil.copy2(base/'exec-d87a332a-0061-4cb5-b52d-3421eace7eda.png',new/'references/approved-tea-card-style.png')
(new/'qa').mkdir(exist_ok=True)
build=new/'build_native.py';text=build.read_text(encoding='utf-8');text += '\nshutil.copy2(BASE/"assets/tea-card-watercolor.png",BUILD/"tea-card-watercolor.png")\n'
build.write_text(text,encoding='utf-8')
print(new)
