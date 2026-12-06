import bpy,os,math
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'茶楼-可编辑工程-v1.blend'))
mat=bpy.data.materials['Warm terrazzo']
for n in mat.node_tree.nodes:
    if n.type=='OUTPUT_MATERIAL':n.is_active_output=any(link.from_node.type=='BSDF_PRINCIPLED' and any(inp.is_linked for inp in link.from_node.inputs) for link in n.inputs['Surface'].links)
floor=bpy.data.objects['floor-planar']
for name,rot in [('chair',math.pi),('chair.001',0),('chair.002',math.pi/2),('chair.003',-math.pi/2)]:
    chair=bpy.data.objects[name];chair.rotation_mode='XYZ';chair.rotation_euler=(0,0,rot)
menu=bpy.data.objects['menu'];menu.rotation_mode='XYZ';menu.rotation_euler=(-math.pi/2,0,-.22);menu.location.z=.805
bpy.data.objects['table'].location=(.25,.1,.014)
menu.location.x=.31
for name,pos in [('chair',(.25,-.72,.014)),('chair.001',(.25,.92,.014)),('chair.002',(-.57,.1,.014)),('chair.003',(1.07,.1,.014))]:bpy.data.objects[name].location=pos
for v in floor.data.vertices:
    v.co.x=max(-1.65,min(1.62,v.co.x));v.co.y=max(-1.78,min(1.75,v.co.y))
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
def export(name,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,name),export_format='GLB',use_selection=True,export_extras=True)
export('shell-edited.glb',[bpy.data.objects['shell'],floor]);export('茶楼-独立资产组合-v1.glb',objects)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'茶楼-可编辑工程-v1.blend'))
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True
scene.render.resolution_x=1200;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.world.use_nodes=True
bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.64,.72,.8,1);bg.inputs[1].default_value=.45
for name,loc,power,size,color in [('Daylight',(0,-4,5),850,5,(1,.91,.79)),('Window fill',(4,0,3),600,4,(.85,.93,1)),('Ceiling fill',(0,1,2.8),100,2,(1,.85,.65))]:
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.name=name;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.data.color=color;l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
for view,pos,target in [('overview',(6,-8,6),(0,0,1.2)),('inside',(1.43,-1.55,1.65),(-.5,.45,1.15))]:
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=28 if view=='inside' else 48
    scene.render.filepath=os.path.join(OUT,'scene-'+view+'.png');bpy.ops.render.render(write_still=True)
print('FINISHED',flush=True)
