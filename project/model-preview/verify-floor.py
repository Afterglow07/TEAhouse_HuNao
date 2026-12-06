import json,struct
from pathlib import Path
def read(p):
 with open(p,'rb') as f:
  h=struct.unpack('<4sII',f.read(12));n,_=struct.unpack('<II',f.read(8));d=json.loads(f.read(n));f.read(8);b=f.read()
 return h,d,b
a,da,ba=read('Hi3D茶楼模型.glb');c,dc,bc=read('model-preview/茶楼地面修正版.glb')
for i in [0,1,4]:
 va=da['bufferViews'][i];vc=dc['bufferViews'][i]
 assert ba[va['byteOffset']:va['byteOffset']+va['byteLength']]==bc[vc['byteOffset']:vc['byteOffset']+vc['byteLength']]
assert c[2]==Path('model-preview/茶楼地面修正版.glb').stat().st_size
print('Valid GLB; indices, positions and UV identical; bytes',c[2])
