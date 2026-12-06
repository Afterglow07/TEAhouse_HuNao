import bpy,json,numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT/'output/steamer-runtime-v1';OUT=ROOT/'output/steamer-runtime-v2';OUT.mkdir(exist_ok=True)
metadata=json.loads((SOURCE/'models.json').read_text(encoding='utf-8'));report=[]
for item in metadata:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(SOURCE/item['file']))
 objects=[o for o in bpy.context.scene.objects if o.type=='MESH'];points=np.array([o.matrix_world@v.co for o in objects for v in o.data.vertices])
 values,vectors=np.linalg.eigh(np.cov(points.T));axis=Vector(vectors[:,0]);axis=axis if axis.z>=0 else -axis
 rotation=axis.rotation_difference(Vector((0,0,1))).to_matrix()
 for o in objects:
  world=o.matrix_world.copy();o.parent=None
  for v in o.data.vertices:v.co=rotation@(world@v.co)
  o.matrix_world.identity()
 points=[v.co.copy()for o in objects for v in o.data.vertices];low=Vector(tuple(min(p[i]for p in points)for i in range(3)));high=Vector(tuple(max(p[i]for p in points)for i in range(3)));center=(low+high)/2;factor=.265/max(high.x-low.x,high.y-low.y)
 for o in objects:
  for v in o.data.vertices:v.co=Vector(((v.co.x-center.x)*factor,(v.co.y-center.y)*factor,(v.co.z-low.z)*factor))
  o.name='Full_detail'
  lower=o.copy();lower.data=o.data.copy();bpy.context.collection.objects.link(lower);lower.name='Stack_detail'
  bpy.context.view_layer.objects.active=lower;lower.select_set(True)
  mod=lower.modifiers.new('Hidden lower tier detail','DECIMATE');mod.ratio=min(1,3000/len(lower.data.polygons));mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name);lower.select_set(False)
 bpy.context.view_layer.update();height=(high.z-low.z)*factor
 for o in bpy.context.scene.objects:
  o.select_set(o.type=='MESH')
 path=OUT/item['file'];bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=85)
 item.pop('stackStep',None)
 entry={**item,'assembledBodyHeight':.085,'assembledBasketHeight':.095,'assembledDiameter':.236,'assembledStackStep':.094,'height':height,'width':.265,'stackTriangles':sum(len(o.data.polygons)for o in bpy.context.scene.objects if o.type=='MESH'and o.name.startswith('Stack_detail')),'axisCorrection':list(axis),'bytes':path.stat().st_size,'url':'../output/steamer-runtime-v2/'+item['file']};report.append(entry)
 print('FOOD_LOD',json.dumps(entry,ensure_ascii=False),flush=True)
(OUT/'models.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'playcanvas-shell/food-models.js').write_text('window.TEA_FOOD_MODEL_DATA='+json.dumps(report,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
