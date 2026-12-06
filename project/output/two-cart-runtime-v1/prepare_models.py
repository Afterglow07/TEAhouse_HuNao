import bpy,json,math,shutil,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(r"<PROJECT_ROOT>");OUT=Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True);(OUT/"qa").mkdir(exist_ok=True)
items=[("har-gow","虾饺","steamer"),("siu-mai","烧卖","steamer"),("char-siu-bao","叉烧包","steamer"),("cheung-fun","肠粉","steamer"),("spare-ribs","豉油排骨","steamer"),("lo-mai-gai","糯米鸡","steamer"),("turnip-cake","萝卜糕（无盘）","plate"),("egg-tart","蛋挞","plate"),("spring-roll","春卷","plate"),("ham-sui-gok","咸水角","plate"),("taro-puff","芋角","plate"),("sesame-ball","芝麻球","plate"),("cart-steamed","餐车-蒸","cart"),("cart-fried","餐车-煎炸","cart")]
old=json.loads((ROOT/"output/steamer-runtime-v2/models.json").read_text(encoding="utf-8"))
report=[]
def clear():bpy.ops.wm.read_factory_settings(use_empty=True)
def coords(objects):
 data=[]
 for o in objects:
  a=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get("co",a);a=a.reshape(-1,3)
  m=np.array(o.matrix_world);data.append(a@m[:3,:3].T+m[:3,3])
 return data
def bake(objects,arrays):
 for o,a in zip(objects,arrays):
  o.parent=None;o.matrix_world.identity();o.data.vertices.foreach_set("co",np.asarray(a,dtype=np.float32).ravel());o.data.update()
def plate():
 # Closed ceramic cross section, spun around Z. Upper rim includes one green stripe.
 profile=[(0,.009),(.050,.009),(.075,.010),(.091,.014),(.106,.021),(.114,.027),(.118,.029),(.119,.028),(.119,.025),(.115,.021),(.106,.016),(.089,.008),(.072,.003),(.054,.002),(.052,.005),(0,.005)]
 verts=[];faces=[];count=128;L=len(profile)
 for i in range(count):
  a=2*math.pi*i/count
  verts.extend([(r*math.cos(a),r*math.sin(a),z) for r,z in profile])
 for i in range(count):
  for j in range(L):faces.append((i*L+j,((i+1)%count)*L+j,((i+1)%count)*L+(j+1)%L,i*L+(j+1)%L))
 mesh=bpy.data.meshes.new("Ceramic_plate_mesh");mesh.from_pydata(verts,[],faces);mesh.update()
 ob=bpy.data.objects.new("Added_ivory_green_rim_plate",mesh);bpy.context.collection.objects.link(ob)
 for name,color,rough in [("Porcelain_ivory",(.82,.775,.65,1),.32),("Porcelain_green_rim",(.055,.15,.065,1),.35)]:
  mat=bpy.data.materials.new(name);mat.diffuse_color=color;mat.use_nodes=True
  bs=mat.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=color;bs.inputs["Roughness"].default_value=rough
  mesh.materials.append(mat)
 for p in mesh.polygons:p.use_smooth=True;p.material_index=1 if p.index%L in (5,6,7) else 0
 return ob
def render(objects,name):
 pts=np.concatenate(coords(objects));lo=pts.min(axis=0);hi=pts.max(axis=0);center=Vector((lo+hi)/2);size=hi-lo
 scene=bpy.context.scene;scene.render.engine="CYCLES";scene.cycles.samples=8;scene.cycles.use_denoising=True
 scene.render.resolution_x=600;scene.render.resolution_y=540;scene.render.resolution_percentage=100
 scene.world=bpy.data.worlds.new("Studio");scene.world.use_nodes=True;scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.65,.65,.65,1);scene.world.node_tree.nodes["Background"].inputs[1].default_value=.7
 scale=float(max(size))
 for loc,power in [((-.8,-1,1.8),120),((1,.4,1),70)]:
  d=bpy.data.lights.new("Softbox","AREA");d.energy=power*scale*scale;d.size=scale*2
  ob=bpy.data.objects.new("Softbox",d);scene.collection.objects.link(ob);ob.location=center+Vector(loc)*scale;ob.rotation_euler=(center-ob.location).to_track_quat("-Z","Y").to_euler()
 bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type="ORTHO";cam.data.ortho_scale=scale*1.38;cam.location=center+Vector((1,-1.8,1.7))*scale;cam.rotation_euler=(center-cam.location).to_track_quat("-Z","Y").to_euler();scene.camera=cam
 scene.render.filepath=str(OUT/"qa"/(name+".png"));bpy.ops.render.render(write_still=True)
for identifier,name,kind in items:
 source=ROOT/("Hi3D"+name+".glb");dest=OUT/(identifier+".glb")
 if identifier in ("har-gow","siu-mai","char-siu-bao","cheung-fun"):
  entry=next(x for x in old if x["id"]==identifier).copy()
  shutil.copy2(ROOT/"output/steamer-runtime-v2"/entry["file"],dest)
  entry.update(url="../output/two-cart-runtime-v1/"+dest.name,kind=kind,reused=True)
  report.append(entry);continue
 clear();bpy.ops.import_scene.gltf(filepath=str(source));objects=[o for o in bpy.context.scene.objects if o.type=="MESH"]
 arrays=coords(objects);points=np.concatenate(arrays);before=sum(len(o.data.polygons) for o in objects)
 if kind!="cart":
  vals,vecs=np.linalg.eigh(np.cov(points[::max(1,len(points)//100000)].T));axis=Vector(vecs[:,0]);axis=axis if axis.z>=0 else -axis
  rotation=np.array(axis.rotation_difference(Vector((0,0,1))).to_matrix())
  arrays=[a@rotation.T for a in arrays];points=np.concatenate(arrays)
 low=points.min(axis=0);high=points.max(axis=0);size=high-low;center=(low+high)/2
 width=.84 if kind=="cart" else (.175 if identifier=="turnip-cake" else .265 if kind=="steamer" else .236)
 factor=width/max(size[0],size[1])
 arrays=[(a-np.array([center[0],center[1],low[2]]))*factor for a in arrays]
 if kind=="cart":
  target=.79 if identifier=="cart-steamed" else 1.12
  for a in arrays:a[:,2]*=target/(size[2]*factor)
 if identifier=="turnip-cake":
  for a in arrays:a[:,2]+=.012
 bake(objects,arrays)
 for o in objects:
  bpy.context.view_layer.objects.active=o;o.select_set(True);mod=o.modifiers.new("Runtime mesh","DECIMATE");mod.ratio=min(1,48000/before);mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name);o.select_set(False);o.name="User_"+identifier
 if identifier=="turnip-cake":
  pl=plate();objects.append(pl)
  # Provide the requested complete food+plate asset, with separate editable ceramic mesh.
  for o in objects:o.select_set(True)
  bpy.ops.export_scene.gltf(filepath=str(OUT/"萝卜糕-已补盘-完整份.glb"),export_format="GLB",use_selection=True)
 for im in bpy.data.images:
  if max(im.size)>2048:
   ratio=2048/max(im.size);im.scale(max(1,round(im.size[0]*ratio)),max(1,round(im.size[1]*ratio)));im.pack()
 for o in objects:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(dest),export_format="GLB",use_selection=True,export_image_format="JPEG",export_jpeg_quality=88)
 points=np.concatenate(coords(objects));low=points.min(axis=0);high=points.max(axis=0)
 entry={"id":identifier,"name":name,"source":source.name,"file":dest.name,"kind":kind,"width":float(max(high[:2]-low[:2])),"height":float(high[2]-low[2]),"sourceTriangles":before,"runtimeTriangles":sum(len(o.data.polygons) for o in objects),"bytes":dest.stat().st_size,"url":"../output/two-cart-runtime-v1/"+dest.name,"addedPlate":identifier=="turnip-cake"}
 report.append(entry);(OUT/"models-all.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 render(objects,identifier)
 print("PREPARED",identifier,entry["runtimeTriangles"],flush=True)
(OUT/"models-all.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
foods=[x for x in report if x["kind"]!="cart"];carts=[x for x in report if x["kind"]=="cart"]
(ROOT/"playcanvas-shell/food-models.js").write_text("window.TEA_FOOD_MODEL_DATA="+json.dumps(foods,ensure_ascii=False,indent=2)+";\nwindow.TEA_CART_MODEL_DATA="+json.dumps(carts,ensure_ascii=False,indent=2)+";\n",encoding="utf-8")
print("PREPARE_COMPLETE",flush=True)

