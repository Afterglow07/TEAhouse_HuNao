"""Create reversible runtime copies of the user's complete steamer models."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/steamer-runtime-v1';OUT.mkdir(parents=True,exist_ok=True)
FOODS=[('har-gow','虾饺'),('siu-mai','烧卖'),('char-siu-bao','叉烧包'),('cheung-fun','肠粉'),('turnip-cake','萝卜糕'),('egg-tart','蛋挞')]
report=[]
def corners(objects):return [o.matrix_world@Vector(v)for o in objects for v in o.bound_box]
def bounds(objects):
 p=corners(objects);return Vector(tuple(min(v[i]for v in p)for i in range(3))),Vector(tuple(max(v[i]for v in p)for i in range(3)))
for identifier,name in FOODS:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(ROOT/('Hi3D'+name+'.glb')))
 objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
 if identifier=='egg-tart':
  pivot=bpy.data.objects.new('Orientation_fix',None);bpy.context.collection.objects.link(pivot)
  for o in list(bpy.context.scene.objects):
   if o!=pivot and o.parent is None:o.parent=pivot
  pivot.rotation_euler.x=-math.pi/2
 bpy.context.view_layer.update()
 # Bake import transforms before normalization, preserving source files untouched.
 for o in objects:
  world=o.matrix_world.copy();o.parent=None;o.matrix_world=world
  bpy.context.view_layer.objects.active=o;o.select_set(True)
  bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);o.select_set(False)
 low,high=bounds(objects);size=high-low;factor=.265/max(size.x,size.y)
 center=(low+high)/2
 # Place the bottom at zero so the same GLB can be stacked or served on a table.
 for o in objects:
  for v in o.data.vertices:
   point=o.matrix_world@v.co;point.x=(point.x-center.x)*factor;point.y=(point.y-center.y)*factor;point.z=(point.z-low.z)*factor;v.co=point
  o.matrix_world.identity();o.name='Steamer_'+identifier
 before=sum(len(o.data.polygons)for o in objects)
 for o in objects:
  bpy.context.view_layer.objects.active=o;o.select_set(True)
  mod=o.modifiers.new('Game mesh simplification','DECIMATE');mod.ratio=min(1,48000/before);mod.use_collapse_triangulate=True
  bpy.ops.object.modifier_apply(modifier=mod.name);o.select_set(False)
 for image in bpy.data.images:
  if image.size[0]>2048 or image.size[1]>2048:
   ratio=2048/max(image.size);image.scale(max(1,round(image.size[0]*ratio)),max(1,round(image.size[1]*ratio)));image.pack()
 bpy.context.view_layer.update();low,high=bounds(objects);height=high.z-low.z
 # The uppermost food and the basket rim must not intersect the next steamer's base.
 step=height+.002
 for o in objects:o.select_set(True)
 path=OUT/(identifier+'.glb')
 bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_extras=True,export_image_format='JPEG',export_jpeg_quality=85)
 after=sum(len(o.data.polygons)for o in objects)
 item={'id':identifier,'name':name,'source':'Hi3D'+name+'.glb','file':identifier+'.glb','sourceTriangles':before,'runtimeTriangles':after,'width':max(high.x-low.x,high.y-low.y),'height':height,'stackStep':step,'bytes':path.stat().st_size}
 report.append(item);(OUT/'models.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('PREPARED',json.dumps(item,ensure_ascii=False),flush=True)
 # Inspect actual textures and upright orientation with a studio render.
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=12
 scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
 scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.38,.30,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.7
 for location,power,size in [((-.4,-.4,.7),40,.5),((.4,.1,.45),25,.4)]:
  data=bpy.data.lights.new('Softbox','AREA');data.energy=power;data.shape='DISK';data.size=size
  light=bpy.data.objects.new('Softbox',data);scene.collection.objects.link(light);light.location=location;light.rotation_euler=(Vector((0,0,height/2))-light.location).to_track_quat('-Z','Y').to_euler()
 data=bpy.data.cameras.new('Inspect');camera=bpy.data.objects.new('Inspect',data);scene.collection.objects.link(camera);camera.location=(.31,-.42,.40);camera.rotation_euler=(Vector((0,0,height*.45))-camera.location).to_track_quat('-Z','Y').to_euler();data.type='ORTHO';data.ortho_scale=.38;scene.camera=camera
 scene.render.filepath=str(OUT/(identifier+'-inspection.png'));bpy.ops.render.render(write_still=True)
print('ALL_FOOD_MODELS_PREPARED',flush=True)
