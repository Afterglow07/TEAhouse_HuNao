from pathlib import Path
O=Path(__file__).resolve().parent;p=O/'build_native.py';s=p.read_text(encoding='utf-8')
tag='# Independently decoded new containers'
addition='''# Preserve entity names and native material bindings; reduce shared chair/table meshes only.
scene_key=json.loads((BASE/"scene-layout.js").read_text(encoding="utf-8").split("=",1)[1].strip().rstrip(";"))["asset"]
aid=mapping[scene_key];dest=BUILD/"scene-models/teahouse-performance.glb";dest.parent.mkdir(exist_ok=True);shutil.copy2(OUT/"models/teahouse-performance.glb",dest)
config["assets"][str(aid)]["file"].update({"url":"scene-models/teahouse-performance.glb","filename":dest.name,"size":dest.stat().st_size,"hash":hashlib.md5(dest.read_bytes()).hexdigest()})
'''
assert tag in s;s=s.replace(tag,addition+'\n'+tag);p.write_text(s,encoding='utf-8')
p=O/'community_server.py';p.write_text(p.read_text(encoding='utf-8').replace('output/experience-community-v20','output/tea-props-v21'),encoding='utf-8')
print('build configured for isolated optimized scene')
