import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(r'<PROJECT_ROOT>');OUT=ROOT/'output/fried-cart-rack-v2';OLD=ROOT/'output/two-cart-runtime-v1'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(OLD/'cart-fried.glb'))
for o in list(bpy.context.scene.objects):
 if o.type!='MESH':continue
 world=o.matrix_world.copy();o.parent=None;o.matrix_world=world
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.select_set(False)
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=(0,0,.468),plane_no=(0,0,1),clear_outer=True,clear_inner=False)
 bm.to_mesh(o.data);bm.free();o.name='Original_walnut_base_and_wheels'
def mat(name,color,metal=0,rough=.4):
 m=bpy.data.materials.new(name);m.diffuse_color=color;m.use_nodes=True;s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=color;s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough
 if color[3]<1:s.inputs['Alpha'].default_value=color[3];m.surface_render_method='DITHERED'
 return m
wood=mat('Walnut_frame',(.095,.041,.018,1),0,.35);brass=mat('Aged_brass',(.28,.19,.083,1),.75,.32);steel=mat('Satin_metal_shelf',(.30,.29,.25,1),.65,.42);glass=mat('Clear_side_guard',(.84,.94,.91,.12),0,.16)
def box(name,loc,size,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material);return o
# Three load-bearing shelves, six flat plates per shelf. Front remains open for serving.
for tier,z in enumerate([.49,.72,.95]):
 box('Bearing_shelf_'+str(tier),(0,0,z-.007),(.80,.59,.014),steel)
 for y in [-.303,.303]:box('Shelf_edge_'+str(tier),(0,y,z-.006),(.84,.018,.028),brass)
 for x in [-.411,.411]:box('Shelf_side_rail_'+str(tier),(x,0,z+.008),(.018,.62,.045),wood)
for x in [-.422,.422]:
 for y in [-.312,.312]:box('Cabinet_post',(x,y,.824),(.025,.025,.712),wood)
 box('Transparent_side_guard',(x,0,.83),(.004,.60,.65),glass)
box('Transparent_back_guard',(0,.314,.83),(.82,.004,.65),glass)
box('Walnut_canopy',(0,0,1.18),(.88,.65,.036),wood)
box('Canopy_brass_trim',(0,-.328,1.175),(.87,.008,.012),brass)
for x in [-.36,.36]:box('Rear_handle_arm',(x,.365,.97),(.018,.12,.018),brass)
box('Rear_push_handle',(0,.42,.97),(.74,.025,.025),wood)
for im in bpy.data.images:
 if max(im.size)>1024:
  f=1024/max(im.size);im.scale(round(im.size[0]*f),round(im.size[1]*f));im.pack()
bpy.ops.export_scene.gltf(filepath=str(OUT/'cart-fried-rack.glb'),export_format='GLB',export_image_format='JPEG',export_jpeg_quality=85)
# A separate assembled editor preview follows the same shelf and row layout.
meta=json.loads((OLD/'models-all.json').read_text(encoding='utf-8'))
for slot,m in enumerate([m for m in meta if m['kind']=='plate']):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(OLD/m['file']))
 parts=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
 for o in parts:
  world=o.matrix_world.copy();o.parent=None;o.matrix_world=world
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.select_set(False)
  if len(o.data.polygons)>8000:
   d=o.modifiers.new('Preview_detail','DECIMATE');d.ratio=8000/len(o.data.polygons);bpy.ops.object.modifier_apply(modifier=d.name)
  # Blender Y maps to negative PlayCanvas Z.
  y=-.145 if slot%2==0 else .145;z=.49+(slot//2)*.23
  for col in range(3):
   cp=o.copy();cp.data=o.data;bpy.context.collection.objects.link(cp);cp.location+=Vector(((col-1)*.26,y,z));cp.name=m['id']+'_plate_'+str(col)
  bpy.data.objects.remove(o,do_unlink=True)
for im in bpy.data.images:
 if max(im.size)>1024:
  f=1024/max(im.size);im.scale(round(im.size[0]*f),round(im.size[1]*f));im.pack()
bpy.ops.object.select_all(action='DESELECT')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.join();bpy.context.object.name='Complete_fried_rack_preview'
bpy.ops.export_scene.gltf(filepath=str(OUT/'cart-fried-rack-preview.glb'),export_format='GLB',export_image_format='JPEG',export_jpeg_quality=82)
print('RACK_AND_PREVIEW_EXPORTED',flush=True)
