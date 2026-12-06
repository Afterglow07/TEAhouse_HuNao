import bpy,bmesh,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(r'<PROJECT_ROOT>');OUT=ROOT/'output/menu-cart-polish-v3';OLD=ROOT/'output/two-cart-runtime-v1'
meta=json.loads((OLD/'models-all.json').read_text(encoding='utf-8'))
def basket():
 profile=[(0,.010),(.098,.010),(.101,.002),(.106,.002),(.108,.008),(.108,.014),(.114,.019),(.114,.079),(.118,.081),(.118,.090),(.115,.095),(.108,.095),(.105,.090),(.105,.027),(.097,.024),(0,.024)]
 vs=[];fs=[];N=96;L=len(profile)
 for i in range(N):
  a=i*math.tau/N;vs.extend([(r*math.cos(a),r*math.sin(a),z)for r,z in profile])
 for i in range(N):
  for j in range(L):fs.append((i*L+j,((i+1)%N)*L+j,((i+1)%N)*L+(j+1)%L,i*L+(j+1)%L))
 mesh=bpy.data.meshes.new('Serving_basket');mesh.from_pydata(vs,[],fs);mesh.update();ob=bpy.data.objects.new('Serving_basket',mesh);bpy.context.collection.objects.link(ob)
 mat=bpy.data.materials.new('Honey_bamboo');mat.diffuse_color=(.63,.40,.19,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.63,.40,.19,1);bs.inputs['Roughness'].default_value=.5;mesh.materials.append(mat)
 for p in mesh.polygons:p.use_smooth=True
 return ob
for m in [x for x in meta if x['kind']!='cart']:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(OLD/m['file']))
 objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 for o in objs:
  world=o.matrix_world.copy();o.parent=None;o.matrix_world=world;bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.select_set(False)
  if m['kind']=='steamer':
   for v in o.data.vertices:v.co=Vector((v.co.x*.215/m['width'],v.co.y*.215/m['width'],v.co.z*.085/m['height']+.008))
   bm=bmesh.new();bm.from_mesh(o.data);drop=[f for f in bm.faces if f.calc_center_median().xy.length>=.100 or f.calc_center_median().z<=.034];bmesh.ops.delete(bm,geom=drop,context='FACES');bm.to_mesh(o.data);bm.free()
 if m['kind']=='steamer':objs.append(basket())
 points=[o.matrix_world@v.co for o in objs for v in o.data.vertices];lo=Vector(tuple(min(v[k] for v in points)for k in range(3)));hi=Vector(tuple(max(v[k] for v in points)for k in range(3)));center=(lo+hi)*.5;width=max(hi.x-lo.x,hi.y-lo.y)
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=True;scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.film_transparent=True
 scene.world=bpy.data.worlds.new('Bright_food_studio');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,.97,.91,1);bg.inputs[1].default_value=1.15
 scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.65
 for location,power,size in [((-1.0,-1.5,2.3),220,2.3),((1.8,-.4,1.4),130,2.0),((0,1.3,2),100,1.6)]:
  light=bpy.data.lights.new('Large_softbox','AREA');light.energy=power*width*width;light.shape='DISK';light.size=size*width;ob=bpy.data.objects.new('Large_softbox',light);scene.collection.objects.link(ob);ob.location=center+Vector(location)*width;ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=width*1.18;cam.location=center+Vector((.3,-1.7,1.75))*width;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();scene.camera=cam
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.filepath=str(OUT/'menu-photos'/('food-'+m['id']+'.png'));bpy.ops.render.render(write_still=True)
 print('PHOTO_COMPLETE',m['id'],flush=True)
