import bpy, json, os, math
from mathutils import Vector
ROOT = r'<PROJECT_ROOT>'
OUT = os.path.dirname(os.path.abspath(__file__))
report = []
for name in ['Hi3D空茶楼','Hi3D木桌模型','Hi3D椅子模型','Hi3D菜单','Hi3D鸟笼模型']:
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,name+'.glb'))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    corners=[o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
    lo=Vector([min(v[i] for v in corners) for i in range(3)])
    hi=Vector([max(v[i] for v in corners) for i in range(3)])
    size=hi-lo; center=(hi+lo)/2
    report.append(dict(name=name,objects=[dict(name=o.name,vertices=len(o.data.vertices),polygons=len(o.data.polygons),materials=[m.name for m in o.data.materials]) for o in meshes],bounds=[list(lo),list(hi)],size=list(size)))
    scene=bpy.context.scene; scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='STUDIO'; scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_shadows=True; scene.display.shading.show_cavity=True
    scene.display.shading.background_type='WORLD'; scene.world.color=(.19,.19,.19)
    scene.render.resolution_x=1100; scene.render.resolution_y=900; scene.render.resolution_percentage=100
    bpy.ops.object.camera_add(); cam=bpy.context.object; scene.camera=cam
    cam.data.type='ORTHO'; cam.data.ortho_scale=max(size)*1.45
    for view,vec in [('front',(1,-1.8,1.2)),('back',(-1,1.8,1.2)),('top',(0,-.01,3))]:
        cam.location=center+Vector(vec)*max(size)
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.join(OUT,name+'-'+view+'.png'); bpy.ops.render.render(write_still=True)
    with open(os.path.join(OUT,'asset-inspection.json'),'w',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2)
print('INSPECTION_COMPLETE')
