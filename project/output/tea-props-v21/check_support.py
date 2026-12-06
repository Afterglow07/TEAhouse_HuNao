import bpy,json
from pathlib import Path
from mathutils import Vector
O=Path(__file__).resolve().parent;bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(O.parent/'decor-exploration-v9/models/cabinet.glb'))
placements=[[1.03,1.03,1],[1.73,1.03,.90],[2.42,1.03,1.05],[1.03,1.41,.88],[2.42,1.76,1]];result=[]
for x,h,scale in placements:
 hits=[]
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH':continue
  inv=ob.matrix_world.inverted();origin=inv@Vector((x-1.75,-.09,h+.025));direc=(inv.to_3x3()@Vector((0,0,-1))).normalized();ok,loc,normal,index=ob.ray_cast(origin,direc)
  if ok:hits.append((ob.matrix_world@loc).z)
 result.append(dict(x=x,y=max(hits)+.0015,scale=scale))
(O/'qa/cabinet-support.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(result)
