import bpy,json
from pathlib import Path
from mathutils import Vector
O=Path(__file__).resolve().parent
# Preserve the original models; smooth normals on the already reduced runtime meshes.
for p in (O/'models').glob('*.glb'):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p));obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 for ob in obs:
  for poly in ob.data.polygons:poly.use_smooth=True
  ob.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=85)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(O.parent/'decor-exploration-v9/models/cabinet.glb'))
bins={}
for ob in bpy.context.scene.objects:
 if ob.type!='MESH':continue
 for f in ob.data.polygons:
  if f.normal.z>.85 and abs(f.center.x)<.85 and f.center.y<.10:
   z=round(f.center.z,2);bins[z]=bins.get(z,0)+f.area
levels=sorted(bins.items(),key=lambda x:-x[1])[:25]
(O/'qa/cabinet-shelf-levels.json').write_text(json.dumps(levels,indent=2),encoding='utf-8');print('SHELF_LEVELS',levels)
