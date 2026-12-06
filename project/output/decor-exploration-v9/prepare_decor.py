import bpy,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
items=[('window','Hi3D_传统木制花格窗',1.10,1.75,.12,24000),('gate','Hi3D_写实木制百叶',1.10,2.35,.13,20000),('fan','Hi3D吊扇',1.05,.52,1.05,16000),('cabinet','Hi3D柜子',2.15,2.20,.50,24000),('tablets','Hi3D水牌',.75,.80,.06,16000),('plaque','Hi3D牌匾',2.20,.46,.07,12000),('screen','Hi3DC屏风',.80,1.72,.30,24000),('scroll','Hi3D_中式水墨',.48,1.20,.035,12000),('relief','Hi3D_3D木雕',.76,1.10,.06,20000)]
report=[]
for ident,prefix,w,h,d,target in items:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 source=next(ROOT.glob(prefix+'*.glb'));bpy.ops.import_scene.gltf(filepath=str(source));objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 arrays=[]
 for o in objs:
  a=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(o.matrix_world);arrays.append(a@m[:3,:3].T+m[:3,3])
 points=np.concatenate(arrays);lo=points.min(0);hi=points.max(0);print('RAW_BOUNDS',ident,(hi-lo).tolist(),flush=True)
 # Hi3D exports upright assets. Only the flat fan has its long span along X/Y.
 # Correct vertical-plane assets if the importer placed their narrow axis vertically.
 size=hi-lo
 if ident!='fan' and np.argmin(size)==2:
  rot=np.array([[1,0,0],[0,0,-1],[0,1,0]],dtype=float);arrays=[a@rot.T for a in arrays]
 points=np.concatenate(arrays);lo=points.min(0);hi=points.max(0);size=hi-lo
 scale=np.array([w/size[0],d/size[1],h/size[2]])
 if ident=='fan':scale=np.array([w/size[0],d/size[1],h/size[2]])
 centre=(lo+hi)/2;origin=np.array([centre[0],centre[1],lo[2]])
 before=sum(len(o.data.polygons) for o in objs)
 for o,a in zip(objs,arrays):
  o.parent=None;o.matrix_world.identity();o.data.vertices.foreach_set('co',np.asarray((a-origin)*scale,dtype=np.float32).ravel());o.data.update();bpy.context.view_layer.objects.active=o;o.select_set(True)
  dec=o.modifiers.new('Realtime','DECIMATE');dec.ratio=min(1,target/before);dec.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=dec.name);o.name='Decor_'+ident
  for mat in o.data.materials:
   if mat and mat.use_nodes:
    bs=mat.node_tree.nodes.get('Principled BSDF')
    if bs:bs.inputs['Roughness'].default_value=.65
  o.select_set(False)
 for im in bpy.data.images:
  if max(im.size)>1024:
   ratio=1024/max(im.size);im.scale(max(1,round(im.size[0]*ratio)),max(1,round(im.size[1]*ratio)));im.pack()
 for o in objs:o.select_set(True)
 dest=OUT/'models'/(ident+'.glb');bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=84)
 count=sum(len(o.data.polygons) for o in objs);report.append({'id':ident,'source':source.name,'file':dest.name,'triangles':count,'sourceTriangles':before,'bytes':dest.stat().st_size,'width':w,'height':h,'depth':d})
 (OUT/'model-inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 # A quick neutral preview to inspect orientation and silhouette.
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=4;sc.cycles.use_denoising=True;sc.render.resolution_x=480;sc.render.resolution_y=480;sc.render.resolution_percentage=100
 sc.world=bpy.data.worlds.new('Studio');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.55,.55,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.8
 centre=Vector((0,0,h/2));extent=max(w,h,d)
 for position,power in [((-1,-2,2),180),((1,1,2),100)]:
  dat=bpy.data.lights.new('Softbox','AREA');dat.energy=power*extent*extent;dat.size=extent*2;ob=bpy.data.objects.new('Softbox',dat);sc.collection.objects.link(ob);ob.location=centre+Vector(position)*extent;ob.rotation_euler=(centre-ob.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=extent*1.4;cam.location=centre+Vector((.5,-2, .45 if ident!='fan' else -1.1))*extent;cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler();sc.camera=cam;sc.render.filepath=str(OUT/'qa'/(ident+'.png'));bpy.ops.render.render(write_still=True)
 print('PREPARED',ident,count,dest.stat().st_size,flush=True)
