import bpy,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(r"<PROJECT_ROOT>")
OUT=Path(__file__).resolve().parent
names=["虾饺","烧卖","叉烧包","肠粉","萝卜糕","蛋挞","糯米鸡","芝麻球","餐车-蒸","餐车-煎炸"]
report=[]
def bounds(meshes):
 pts=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box]
 lo=Vector([min(v[i] for v in pts) for i in range(3)])
 hi=Vector([max(v[i] for v in pts) for i in range(3)])
 return lo,hi
for name in names:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 source=ROOT/("Hi3D"+name+".glb")
 bpy.ops.import_scene.gltf(filepath=str(source))
 meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
 bpy.context.view_layer.update()
 lo,hi=bounds(meshes);size=hi-lo
 if not name.startswith("餐车"):
  axis=min(range(3),key=lambda i:size[i])
  if axis!=2:
   pivot=bpy.data.objects.new("InspectOrientation",None);bpy.context.collection.objects.link(pivot)
   for o in list(bpy.context.scene.objects):
    if o!=pivot and o.parent is None:o.parent=pivot
   if axis==1:pivot.rotation_euler.x=math.pi/2
   else:pivot.rotation_euler.y=math.pi/2
   bpy.context.view_layer.update()
 lo,hi=bounds(meshes);size=hi-lo;center=(hi+lo)/2
 scene=bpy.context.scene;scene.render.engine="BLENDER_WORKBENCH"
 scene.display.shading.light="STUDIO";scene.display.shading.color_type="TEXTURE"
 scene.display.shading.show_shadows=False;scene.display.shading.show_cavity=False
 scene.display.shading.background_type="WORLD"
 scene.world=bpy.data.worlds.new("Studio");scene.world.color=(.22,.22,.22)
 scene.render.resolution_x=720;scene.render.resolution_y=640;scene.render.resolution_percentage=100
 bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
 cam.data.type="ORTHO";cam.data.ortho_scale=max(size)*1.45
 for view,vec in [("angle",(1,-1.6,1.6)),("top",(0,-.01,3))]:
  cam.location=center+Vector(vec)*max(size)
  cam.rotation_euler=(center-cam.location).to_track_quat("-Z","Y").to_euler()
  scene.render.filepath=str(OUT/(name+"-"+view+".png"));bpy.ops.render.render(write_still=True)
 item={"name":name,"file":str(source),"bytes":source.stat().st_size,"mesh_count":len(meshes),"triangles":sum(len(o.data.polygons) for o in meshes),"display_bounds":list(size)}
 report.append(item)
 (OUT/"inventory.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print("INSPECTED",name,flush=True)
print("DONE",flush=True)

