import bpy,json
from pathlib import Path
O=Path(__file__).resolve().parent;ROOT=O.parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
source=ROOT/'output/teahouse-art-v3/茶楼-空桌与窗边修正版-v3.glb';bpy.ops.import_scene.gltf(filepath=str(source))
report=[];done=set()
for ob in list(bpy.context.scene.objects):
 if ob.type!='MESH' or ob.data.as_pointer() in done:continue
 done.add(ob.data.as_pointer());target=16000 if ob.name.startswith('chair') else 24000 if ob.name.startswith('table_set_') else None
 if not target:continue
 count=len(ob.data.polygons);bpy.context.view_layer.objects.active=ob
 # Linked data is used by every copy: simplify once without duplicating it.
 users=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.data==ob.data]
 if len(users)>1:
  original=ob.data;ob.data=original.copy()
 mod=ob.modifiers.new('Runtime furniture','DECIMATE');mod.ratio=min(1,target/count);mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name)
 for u in users:u.data=ob.data
 done.add(ob.data.as_pointer());report.append(dict(name=ob.name,copies=len(users),before=count,after=len(ob.data.polygons)))
 print('SIMPLIFIED',report[-1],flush=True)
bpy.ops.object.select_all(action='SELECT');dest=O/'models/teahouse-performance.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_image_format='AUTO')
(O/'qa/furniture-reduction.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('SCENE_OPTIMIZED',dest.stat().st_size,flush=True)
