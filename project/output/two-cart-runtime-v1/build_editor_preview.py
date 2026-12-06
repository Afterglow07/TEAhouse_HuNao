import bpy,bmesh,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(r"<PROJECT_ROOT>");OUT=ROOT/"output/two-cart-runtime-v1"
meta=json.loads((OUT/"models-all.json").read_text(encoding="utf-8"))
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(*color,1);bs.inputs["Roughness"].default_value=.5;return m
def basket():
 prof=[(0,.010),(.098,.010),(.101,.002),(.106,.002),(.108,.008),(.108,.014),(.114,.019),(.114,.079),(.118,.081),(.118,.090),(.115,.095),(.108,.095),(.105,.090),(.105,.027),(.097,.024),(0,.024)]
 v=[];f=[];N=64;L=len(prof)
 for i in range(N):
  a=2*math.pi*i/N;v.extend([(r*math.cos(a),r*math.sin(a),z)for r,z in prof])
 for i in range(N):
  for j in range(L):f.append((i*L+j,((i+1)%N)*L+j,((i+1)%N)*L+(j+1)%L,i*L+(j+1)%L))
 me=bpy.data.meshes.new("Standard_bamboo");me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new("Uniform_basket",me);bpy.context.collection.objects.link(o);me.materials.append(mat("Common_honey_bamboo",(.64,.43,.22)))
 for p in me.polygons:p.use_smooth=True
 return o
def importmesh(path):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(path));created=[o for o in bpy.data.objects if o not in before];meshes=[o for o in created if o.type=="MESH" and not o.name.startswith("Stack_detail")]
 for o in created:
  if o.type=="MESH"and o.name.startswith("Stack_detail"):bpy.data.objects.remove(o,do_unlink=True)
 for o in meshes:
  world=o.matrix_world.copy();o.parent=None;o.matrix_world=world;bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.select_set(False)
 return meshes
for cart in [0,1]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 c=next(m for m in meta if m["id"]==("cart-steamed"if cart==0 else"cart-fried"));car=importmesh(OUT/c["file"])
 if cart==0:
  bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.615));deck=bpy.context.object;deck.scale=(.82,.49,.025);deck.name="Level_serving_deck";deck.data.materials.append(mat("Walnut_deck",(.24,.13,.065)));deck.select_set(False)
 body=basket() if cart==0 else None
 if body:body.hide_render=True;body.hide_viewport=True
 for slot,m in enumerate([x for x in meta if x["kind"]==("steamer"if cart==0 else"plate")]):
  parts=importmesh(OUT/m["file"])
  if cart==0:
   for o in parts:
    for v in o.data.vertices:v.co=Vector((v.co.x*.215/m["width"],v.co.y*.215/m["width"],v.co.z*.085/m["height"]+.008))
    bm=bmesh.new();bm.from_mesh(o.data);remove=[]
    for face in bm.faces:
     co=face.calc_center_median()
     if co.x*co.x+co.y*co.y>=.100*.100 or co.z<=.034:remove.append(face)
    bmesh.ops.delete(bm,geom=remove,context="FACES");bm.to_mesh(o.data);bm.free()
  for o in parts:
   bpy.context.view_layer.objects.active=o;o.select_set(True)
   if len(o.data.polygons)>8000:
    mod=o.modifiers.new("Preview_detail","DECIMATE");mod.ratio=8000/len(o.data.polygons);bpy.ops.object.modifier_apply(modifier=mod.name)
   o.select_set(False)
  x=(slot%3-1)*.25;y=(int(slot/3)-.5)*.25 if cart==0 else 0
  if cart==0:
   for level in range(6):
    copy=body.copy();copy.data=body.data;copy.hide_render=False;copy.hide_viewport=False;bpy.context.collection.objects.link(copy);copy.location=(x,y,.626+level*.094)
   for o in parts:o.location+=(Vector((x,y,.626+5*.094)))
  else:
   for level in [1,2]:
    for o in parts:
     cp=o.copy();cp.data=o.data;bpy.context.collection.objects.link(cp);cp.location+=Vector((x,y,(.485 if slot<3 else.775)+level*max(.045,m["height"]+.003)))
   for o in parts:o.location+=Vector((x,y,.485 if slot<3 else.775))
 if body:bpy.data.objects.remove(body,do_unlink=True)
 for im in bpy.data.images:
  if max(im.size)>1024:
   f=1024/max(im.size);im.scale(round(im.size[0]*f),round(im.size[1]*f));im.pack()
 bpy.ops.object.select_all(action="DESELECT")
 for o in bpy.context.scene.objects:
  if o.type=="MESH":o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(OUT/("cart-preview-"+str(cart)+".glb")),export_format="GLB",use_selection=True,export_image_format="JPEG",export_jpeg_quality=80)
 print("PREVIEW_CREATED",cart,flush=True)

