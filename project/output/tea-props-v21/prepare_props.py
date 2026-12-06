import bpy, json, math, numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
(OUT/'models').mkdir(exist_ok=True);(OUT/'qa').mkdir(exist_ok=True)
items=[('teapot','Hi3D茶壶.glb','width',.28,12000),('teacup','Hi3D茶杯.glb','width',.135,8000),('canister','Hi3D茶叶罐.glb','height',.22,7000),('bonsai','Hi3D盆栽.glb','height',.82,22000)]
report=[]
for ident,name,axis,size,target in items:
 bpy.ops.wm.read_factory_settings(use_empty=True);source=ROOT/name;bpy.ops.import_scene.gltf(filepath=str(source));objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];arrays=[]
 for o in objs:
  a=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(o.matrix_world);arrays.append(a@m[:3,:3].T+m[:3,3])
 points=np.concatenate(arrays);lo=points.min(0);hi=points.max(0);raw=(hi-lo).tolist();print('BOUNDS',ident,raw,flush=True)
 center=(lo+hi)/2;origin=np.array([center[0],center[1],lo[2]]);scale=size/((hi-lo)[2] if axis=='height' else max((hi-lo)[0],(hi-lo)[1]))
 before=sum(len(o.data.polygons) for o in objs)
 for o,a in zip(objs,arrays):
  o.parent=None;o.matrix_world.identity();o.data.vertices.foreach_set('co',np.asarray((a-origin)*scale,dtype=np.float32).ravel());o.data.update();bpy.context.view_layer.objects.active=o;o.select_set(True)
  dec=o.modifiers.new('Runtime reduction','DECIMATE');dec.ratio=min(1,target/before);dec.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=dec.name);o.name='New_'+ident
  for mat in o.data.materials:
   if mat and mat.use_nodes:
    for bs in mat.node_tree.nodes:
     if bs.type=='BSDF_PRINCIPLED':
      bs.inputs['Roughness'].default_value=.48 if ident=='bonsai' else .32
      if 'Coat Weight' in bs.inputs:bs.inputs['Coat Weight'].default_value=.12 if ident!='bonsai' else 0
  o.select_set(False)
 for im in bpy.data.images:
  if max(im.size)>1024:
   rat=1024/max(im.size);im.scale(max(1,round(im.size[0]*rat)),max(1,round(im.size[1]*rat)));im.pack()
 for o in objs:o.select_set(True)
 dest=OUT/'models'/(ident+'.glb');bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=85)
 count=sum(len(o.data.polygons) for o in objs);points=np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in objs]);dims=(points.max(0)-points.min(0)).tolist()
 report.append(dict(id=ident,source=name,file=dest.name,sourceBytes=source.stat().st_size,sourceTriangles=before,triangles=count,bytes=dest.stat().st_size,rawBounds=raw,dimensions=dims))
 (OUT/'model-inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.render.resolution_x=600;sc.render.resolution_y=600;sc.render.resolution_percentage=100
 sc.world=bpy.data.worlds.new('Studio');sc.world.use_nodes=True
 for nd in sc.world.node_tree.nodes:
  if nd.type=='BACKGROUND':nd.inputs[0].default_value=(.35,.35,.35,1);nd.inputs[1].default_value=.6
 ext=max(dims);center=Vector((0,0,dims[2]/2))
 for loc,power in [((-1,-2,2),40),((1,1,2),25)]:
  dat=bpy.data.lights.new('Softbox','AREA');dat.energy=power*ext*ext;dat.size=ext*2;ob=bpy.data.objects.new('Softbox',dat);sc.collection.objects.link(ob);ob.location=center+Vector(loc)*ext;ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add(location=center+Vector((.8,-2,.65))*ext);cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=ext*1.35;sc.camera=cam;sc.render.filepath=str(OUT/'qa'/(ident+'-model.png'));bpy.ops.render.render(write_still=True)
 print('PREPARED',ident,count,dest.stat().st_size,flush=True)
