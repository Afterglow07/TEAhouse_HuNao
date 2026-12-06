import bpy, math, os, json, time, sys, numpy as np
from mathutils import Vector
ROOT=r'<PROJECT_ROOT>'
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
report=[]; assets={}
def bounds(o):
    vs=[o.matrix_world@Vector(v) for v in o.bound_box]
    return Vector([min(v[i] for v in vs) for i in range(3)]),Vector([max(v[i] for v in vs) for i in range(3)])
def export(path,objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,path),export_format='GLB',use_selection=True,export_image_format='AUTO',export_materials='EXPORT',export_extras=True)
for src,key,target in [('Hi3D空茶楼','shell',500000),('Hi3D木桌模型','table',150000),('Hi3D椅子模型','chair',240000),('Hi3D菜单','menu',45000)]:
    if '--reuse' in sys.argv:
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT,key+'-edited.glb'))
        imported=[o for o in bpy.context.selected_objects if o.type=='MESH']
        o=next((o for o in imported if o.name.startswith(key)),imported[0]);o.name=key
        for extra in imported:
            if extra!=o:bpy.data.objects.remove(extra,do_unlink=True)
        o.data.validate();o.data.update();assets[key]=o;lo2,hi2=bounds(o)
        before={'shell':1961154,'table':1958256,'chair':2000000,'menu':1952731}[key]
        report.append(dict(asset=key,source=src+'.glb',before=before,after=len(o.data.polygons),size_m=list(hi2-lo2)))
        export(key+'-edited.glb',[o])
        continue
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,src+'.glb'))
    o=next(o for o in bpy.context.selected_objects if o.type=='MESH'); o.name=key
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    before=len(o.data.polygons);lo,hi=bounds(o)
    if key=='shell':
        # Flatten only the low interior floor band; retain wall bases and outer plinth.
        a=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3)
        mask=(a[:,2]>lo.z+.014)&(a[:,2]<lo.z+.068)&(a[:,0]>lo.x+.065)&(a[:,0]<hi.x-.04)&(a[:,1]>lo.y+.055)&(a[:,1]<hi.y-.06)
        a[mask,2]=lo.z+.034;o.data.vertices.foreach_set('co',a.ravel());o.data.update()
        print('FLOOR_VERTICES',int(mask.sum()),flush=True)
        scale=3.1/(hi.z-lo.z); origin_z=lo.z+.034
    else:
        scale={'table':.76/(hi.z-lo.z),'chair':.94/(hi.z-lo.z),'menu':.30/(hi.z-lo.z)}[key];origin_z=lo.z
    o.scale=(scale,)*3;o.location=(-((lo.x+hi.x)/2)*scale,-((lo.y+hi.y)/2)*scale,-origin_z*scale)
    bpy.ops.object.transform_apply(location=True,rotation=False,scale=True)
    # Join identical positions before decimation (the shell has per-face split vertices).
    if key=='shell':
        weld=o.modifiers.new('Join coincident vertices','WELD');weld.merge_threshold=.000015
        bpy.ops.object.modifier_apply(modifier=weld.name)
    dec=o.modifiers.new('Retain silhouette and UVs','DECIMATE');dec.ratio=min(1,target/len(o.data.polygons));dec.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=dec.name)
    o.data.validate();o.data.update()
    for p in o.data.polygons:p.use_smooth=True
    o['source_file']=src+'.glb';o['units']='metres';o['triangles_before']=before
    assets[key]=o
    # Keep 4K base colour and 2K auxiliary maps; originals are untouched.
    for mat in o.data.materials:
        if mat and mat.use_nodes:
            bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if bs:bs.inputs['Metallic'].default_value=0
            for node in mat.node_tree.nodes:
                if node.type=='TEX_IMAGE' and node.image:
                    im=node.image;limit=4096 if im.colorspace_settings.name=='sRGB' else 2048
                    if max(im.size)>limit:
                        factor=limit/max(im.size);im.scale(int(im.size[0]*factor),int(im.size[1]*factor))
    export(key+'-edited.glb',[o]);lo2,hi2=bounds(o)
    report.append(dict(asset=key,source=src+'.glb',before=before,after=len(o.data.polygons),size_m=list(hi2-lo2)))
    print('ASSET_DONE',key,report[-1],flush=True)

# Clean, planar terrazzo surface over the repaired low floor band.
verts=[(-1.66,-1.84,.012),(1.36,-1.84,.012),(1.71,-1.45,.012),(1.71,1.48,.012),(1.38,1.87,.012),(-1.66,1.87,.012)]
mesh=bpy.data.meshes.new('Planar terrazzo');mesh.from_pydata(verts,[],[tuple(range(len(verts)))]);mesh.update()
floor=bpy.data.objects.new('floor-planar',mesh);bpy.context.collection.objects.link(floor)
uv=mesh.uv_layers.new()
for loop in mesh.loops:
    p=mesh.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((p.x+1.66)/3.37,(p.y+1.84)/3.71)
mat=bpy.data.materials.new('Warm terrazzo');mat.use_nodes=True;mat.node_tree.nodes.clear();bs=mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=.82
output=mat.node_tree.nodes.new('ShaderNodeOutputMaterial');mat.node_tree.links.new(bs.outputs['BSDF'],output.inputs['Surface'])
tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.join(ROOT,'model-preview','floor-repair-stone.png'));mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);floor.data.materials.append(mat)
export('shell-edited.glb',[assets['shell'],floor])

table=assets['table'];table.location=(.10,.10,.014)
chairs=[assets['chair']]
for i in range(3):
    c=assets['chair'].copy();c.data=assets['chair'].data;bpy.context.collection.objects.link(c);chairs.append(c)
for c,(x,y,rot) in zip(chairs,[(.1,-.84,math.pi),(.1,1.04,0),(-.84,.1,math.pi/2),(1.04,.1,-math.pi/2)]):
    c.location=(x,y,.014);c.rotation_mode='XYZ';c.rotation_euler=(0,0,rot)
menu=assets['menu'];menu.rotation_mode='XYZ';menu.rotation_euler=(-math.pi/2,0,-.22);menu.location=(.16,.14,.805)
scene_objects=[assets['shell'],floor,table,*chairs,menu]
export('茶楼-独立资产组合-v1.glb',scene_objects)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'茶楼-可编辑工程-v1.blend'))
with open(os.path.join(OUT,'build-report.json'),'w',encoding='utf-8') as f:json.dump(dict(assets=report,placed_objects=[o.name for o in scene_objects],notes=['Layout is an assistant draft, not a user-approved final plan.','Bird cage omitted: generated dark surfaces remain.','Menu geometry retained; no factual cultural content added.']),f,ensure_ascii=False,indent=2)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.64,.72,.8,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
for name,loc,power,size,color in [('Daylight',(0,-4,5),850,5,(1,.91,.79)),('Window fill',(4,0,3),600,4,(.85,.93,1)),('Ceiling fill',(0,1,2.8),100,2,(1,.85,.65))]:
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.name=name;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.data.color=color;l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
for view,pos,target in [('overview',(6,-8,6),(0,0,1.2)),('inside',(1.43,-1.55,1.65),(-.5,.45,1.15))]:
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=28 if view=='inside' else 48
    scene.render.filepath=os.path.join(OUT,'scene-'+view+'.png');bpy.ops.render.render(write_still=True)
print('BUILD_COMPLETE',flush=True)
