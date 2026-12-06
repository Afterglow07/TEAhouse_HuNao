import json,struct,numpy as np
from pathlib import Path
from PIL import Image
p=Path(__file__).resolve().parent.parent/'Hi3D茶楼模型.glb'
f=p.open('rb');f.seek(12);n,_=struct.unpack('<II',f.read(8));d=json.loads(f.read(n));f.read(8);binary=f.read()
def acc(i):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];return np.frombuffer(binary,dtype={5126:'<f4',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
pos=acc(1);uv=acc(2);idx=acc(0).reshape(-1,3);tri=pos[idx];cent=tri.mean(axis=1);norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(norm,axis=1);up=np.abs(norm[:,1])/(area+1e-15)
print('horizontal face height weighted bins',[(round(float(y),3),round(float(area[(abs(cent[:,1]-y)<.003)&(up>.9)].sum()),4)) for y in np.arange(-.27,-.18,.01)])
im=np.asarray(Image.open(Path(__file__).parent/'qa/basecolor-original.jpg'))
uvc=uv[idx].mean(axis=1);xy=np.clip(uvc*8191,0,8191).astype(int);color=im[8191-xy[:,1],xy[:,0],:3].astype(float)
floor=(cent[:,1]>-.24)&(cent[:,1]<-.233)&(up>.7)
brown=floor&(color[:,0]>color[:,1]*1.15)&(color[:,1]>color[:,2]*1.1)&(color[:,0]<160)
for x in np.arange(-.4,.4,.1):
 for z in np.arange(-.5,.5,.1):
  m=brown&(abs(cent[:,0]-x)<.05)&(abs(cent[:,2]-z)<.05)
  if area[m].sum()>.0005:print('brown',round(float(x),2),round(float(z),2),'area',round(float(area[m].sum()),4),'y',float(np.median(cent[m,1])),'uv',np.median(uvc[m],axis=0).tolist())

