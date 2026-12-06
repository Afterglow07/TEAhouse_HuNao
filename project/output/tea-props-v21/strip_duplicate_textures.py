import bpy,json
from pathlib import Path
O=Path(__file__).resolve().parent;ROOT=O.parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True);p=O/'models/teahouse-performance.glb';bpy.ops.import_scene.gltf(filepath=str(p));bindings=json.loads((ROOT/'output/steamer-runtime-v2/material-bindings.json').read_text(encoding='utf-8'))['scene']
missing=[o.name for o in bpy.context.scene.objects if o.type=='MESH' and o.name not in bindings]
assert not missing,missing
before=p.stat().st_size
bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER')
(O/'qa/scene-texture-deduplication.json').write_text(json.dumps({'beforeBytes':before,'afterBytes':p.stat().st_size,'allMeshesHaveNativeMaterialBindings':True,'materialMode':'PLACEHOLDER; preserves material primitive splits, native binding supplies existing shared textures'},indent=2),encoding='utf-8');print('DEDUPLICATED',before,p.stat().st_size)
