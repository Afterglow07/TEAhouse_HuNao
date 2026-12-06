import bpy,numpy as np,json
from pathlib import Path
r=Path(r"<PROJECT_ROOT>/output/two-cart-runtime-v1")
for name in ["cart-steamed","cart-fried"]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(r/(name+".glb")))
 vals=[]
 for o in bpy.context.scene.objects:
  if o.type!="MESH":continue
  a=np.array([o.matrix_world@v.co for v in o.data.vertices]);n=np.array([v.normal for v in o.data.vertices]);vals.extend(a[np.abs(n[:,2])>.9,2])
 h,e=np.histogram(vals,bins=np.arange(0,1.3,.01));peaks=np.argsort(h)[-14:][::-1]
 print(name,[(round(float(e[i]),3),int(h[i]))for i in peaks],flush=True)

