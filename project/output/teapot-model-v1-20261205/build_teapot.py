import bpy, math, json
from pathlib import Path
from mathutils import Vector

OUT=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mat(name,color,rough=.24):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 m.node_tree.nodes.clear(); p=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); out=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(p.outputs['BSDF'],out.inputs['Surface']); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough
 p.inputs['Coat Weight'].default_value=.3; p.inputs['Coat Roughness'].default_value=.18
 return m
ivory=mat('Warm ivory porcelain',(.83,.80,.69)); blue=mat('Cobalt blue underglaze',(.025,.075,.22)); props=[]
def mesh(name,verts,faces,material):
 me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update(); ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); ob.data.materials.append(material)
 for p in me.polygons:p.use_smooth=True
 props.append(ob); return ob
def lathe(name,profile,material,n=96):
 vs=[(r*math.cos(i*2*math.pi/n),r*math.sin(i*2*math.pi/n),z) for r,z in profile for i in range(n)]
 fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
 return mesh(name,vs,fs,material)
def smooth(ob):
 mod=ob.modifiers.new('Gentle ceramic curvature','SUBSURF'); mod.levels=1; mod.render_levels=1
 bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier=mod.name)
 return ob
# Hollow turned ceramic body. Interior returns down to the base.
body=smooth(lathe('Teapot_Body',[(0,.005),(.047,.005),(.052,.008),(.056,.014),(.070,.025),(.081,.045),(.085,.065),(.083,.086),(.075,.107),(.061,.124),(.046,.132),(.045,.137),(.044,.141),(.041,.141),(.040,.137),(.041,.132),(.057,.123),(.071,.105),(.079,.085),(.081,.065),(.077,.046),(.066,.028),(.051,.018),(0,.018)],ivory))
# Lid is a separate animated assembly, with a shallow seat and rounded knob.
lid=smooth(lathe('Teapot_Lid',[(0,.134),(.036,.134),(.039,.136),(.047,.138),(.049,.140),(.047,.143),(.040,.146),(.031,.151),(.019,.154),(.008,.156),(.007,.161),(.013,.163),(.015,.168),(.013,.174),(.008,.177),(0,.178)],ivory))
def ring(name,r,z,minor=.0007):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=minor,major_segments=96,minor_segments=8,location=(0,0,z)); ob=bpy.context.object; ob.name=name; ob.data.materials.append(blue)
 for p in ob.data.polygons:p.use_smooth=True
 props.append(ob); return ob
for r,z in [(.053,.013),(.054,.0155),(.075,.107),(.0735,.110)]:ring('Body_Blue_Ring',r,z)
for r,z in [(.047,.142),(.045,.1445)]:
 ob=ring('Lid_Blue_Ring',r,z); ob.parent=lid
# Hollow rising spout with a rounded lip. Cross sections are perpendicular to the curve.
centers=[(.060,0,.055),(.081,0,.061),(.099,0,.075),(.113,0,.095),(.125,0,.118),(.138,0,.134),(.144,0,.137)]
radii=[.022,.021,.018,.015,.012,.010,.010]
vs=[];N=40
for inner in [False,True]:
 for j,c in enumerate(centers):
  tangent=Vector(centers[min(j+1,len(centers)-1)])-Vector(centers[max(0,j-1)]); tangent.normalize(); a=Vector((0,1,0)); b=tangent.cross(a).normalized();r=radii[j]-(.0026 if inner else 0)
  for i in range(N):
   t=2*math.pi*i/N;v=Vector(c)+r*(math.cos(t)*a+math.sin(t)*b);vs.append(v[:])
fs=[];L=len(centers)
for k in range(2):
 for j in range(L-1):
  for i in range(N):
   f=(k*L*N+j*N+i,k*L*N+j*N+(i+1)%N,k*L*N+(j+1)*N+(i+1)%N,k*L*N+(j+1)*N+i);fs.append(f if k==0 else tuple(reversed(f)))
for i in range(N):fs.append(((L-1)*N+i,(L-1)*N+(i+1)%N,(2*L-1)*N+(i+1)%N,(2*L-1)*N+i))
spout=smooth(mesh('Teapot_Hollow_Spout',vs,fs,ivory))
# Broad upright handle, swept around the back with both ends embedded in the body.
vs=[];fs=[];steps=64;N=16
for j in range(steps+1):
 t=-math.pi/2+math.pi*j/steps;c=Vector((-.066-.062*math.cos(t),0,.077+.047*math.sin(t)))
 tangent=Vector((.062*math.sin(t),0,.047*math.cos(t))).normalized();a=Vector((0,1,0));b=tangent.cross(a).normalized()
 for i in range(N):
  q=2*math.pi*i/N;v=c+.0085*(math.cos(q)*a+math.sin(q)*b);vs.append(v[:])
for j in range(steps):
 for i in range(N):fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
fs.append(tuple(reversed(range(N))));fs.append(tuple(steps*N+i for i in range(N)))
handle=mesh('Teapot_Handle',vs,fs,ivory)
# Pivot at lid seat, so lifting does not affect the body.
bpy.context.scene.cursor.location=(0,0,.14); bpy.ops.object.select_all(action='DESELECT');lid.select_set(True);bpy.context.view_layer.objects.active=lid;bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
root=bpy.data.objects.new('Teapot_Complete',None);bpy.context.collection.objects.link(root)
for ob in props:
 if ob.parent is None:ob.parent=root
bpy.ops.object.select_all(action='DESELECT')
root.select_set(True)
for ob in props:ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT/'teapot-ivory-blue-v1.glb'),export_format='GLB',use_selection=True,export_yup=True)
report={'units':'meters','lid':'Teapot_Lid, independent node with pivot at seat','triangles':sum(len(o.data.loop_triangles) for o in props if o.type=='MESH'),'objects':[o.name for o in props]}
for ob in props:
 if ob.type=='MESH':ob.data.calc_loop_triangles()
report['triangles']=sum(len(o.data.loop_triangles) for o in props if o.type=='MESH')
(OUT/'model-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
# Studio render; staging is excluded from the GLB.
floor=mat('Backdrop',(.16,.19,.18),.85)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,0));bpy.context.object.data.materials.append(floor)
def point(ob,p):ob.rotation_euler=(Vector(p)-ob.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((.3,-.35,.55),35,.4),((-.35,-.1,.3),18,.3),((.1,.35,.4),28,.25)]:
 bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=power/10;ob.data.shape='DISK';ob.data.size=size;point(ob,(0,0,.07))
bpy.ops.object.camera_add(location=(.33,-.52,.30));cam=bpy.context.object;point(cam,(.008,0,.085));cam.data.type='ORTHO';cam.data.ortho_scale=.38;bpy.context.scene.camera=cam
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True;s.render.resolution_x=1100;s.render.resolution_y=900;s.render.resolution_percentage=100;s.world.color=(.25,.25,.25);s.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'teapot-editable.blend'))
s.render.filepath=str(OUT/'teapot-preview.png');bpy.ops.render.render(write_still=True)
# Lift lid and its decorative rings for a functional separation check.
lid.location.z+=.045;s.render.filepath=str(OUT/'teapot-lid-open.png');bpy.ops.render.render(write_still=True)
print('TEAPOT_DONE',json.dumps(report))
