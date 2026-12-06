import json, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

base=Path(__file__).resolve().parent
b=(base.parent/'Hi3D茶楼模型.glb').read_bytes()
n=struct.unpack_from('<I',b,12)[0]; d=json.loads(b[20:20+n]); off=28+n
pr=d['meshes'][0]['primitives'][0]
def acc(i):
    a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]
    size={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
    return np.frombuffer(b,dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],count=a['count']*size,offset=off+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)
pos=acc(pr['attributes']['POSITION']).copy()*6
pos[:,1]+=.236*6
idx=acc(pr['indices']).reshape(-1,3)
tri=pos[idx]; h=tri[:,:,1]
# Mark surfaces crossing the body, including tabletops, chairs and glazed walls.
mask=(h.max(1)>.12)&(h.min(1)<1.65)
pts=np.concatenate([tri[mask].reshape(-1,3),tri[mask].mean(1)],axis=0)
cell=.045; minX=-2.65; minZ=-3.15; width=120; height=142
obs=np.zeros((height,width),np.uint8)
xx=np.floor((pts[:,0]-minX)/cell).astype(int); zz=np.floor((pts[:,2]-minZ)/cell).astype(int)
m=(xx>=0)&(xx<width)&(zz>=0)&(zz<height);obs[zz[m],xx[m]]=255
obs=np.asarray(Image.fromarray(obs).filter(ImageFilter.MaxFilter(9)))>0
# Convex foundation footprint; source floor is not a rectangular room.
floor=pos[pos[:,1]<-.15][:,[0,2]]
points=sorted(set(map(tuple,np.round(floor,2))))
def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
lo=[];up=[]
for p in points:
    while len(lo)>1 and cross(lo[-2],lo[-1],p)<=0:lo.pop()
    lo.append(p)
for p in points[::-1]:
    while len(up)>1 and cross(up[-2],up[-1],p)<=0:up.pop()
    up.append(p)
hull=lo[:-1]+up[:-1]
im=Image.new('L',(width,height));dr=ImageDraw.Draw(im)
dr.polygon([((x-minX)/cell,(z-minZ)/cell) for x,z in hull],fill=255)
inside=np.asarray(im.filter(ImageFilter.MinFilter(9)))>0
blocked=obs|~inside
from collections import deque
seen=np.zeros_like(blocked); components=[]
for zz,xx in np.argwhere(~blocked):
    if seen[zz,xx]:continue
    todo=deque([(int(zz),int(xx))]);seen[zz,xx]=True; comp=[]
    while todo:
        z,x=todo.popleft();comp.append((z,x))
        for nz,nx in [(z-1,x),(z+1,x),(z,x-1),(z,x+1)]:
            if 0<=nz<height and 0<=nx<width and not blocked[nz,nx] and not seen[nz,nx]:
                seen[nz,nx]=True;todo.append((nz,nx))
    components.append(comp)
free=np.array(max(components,key=len))
target=np.array([(1.7-minZ)/cell,(0-minX)/cell])
near=free[np.argmin(((free-target)**2).sum(1))]
spawn=[round(minX+(float(near[1])+.5)*cell,3),1.65,round(minZ+(float(near[0])+.5)*cell,3)]
data=dict(cell=cell,minX=minX,minZ=minZ,width=width,height=height,rows=[''.join('1' if v else '0' for v in row) for row in blocked],spawn=spawn,modelScale=6,floorY=-.236)
(base/'茶楼行走碰撞网格.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
preview=np.full((height,width,3),[62,78,64],dtype=np.uint8);preview[blocked]=[217,210,188]
preview[near[0]-2:near[0]+3,near[1]-2:near[1]+3]=[195,90,45]
Image.fromarray(preview).resize((600,710)).save(base/'collision-map.png')
print(json.dumps(dict(spawn=spawn,freeCells=int((~blocked).sum()),total=int(blocked.size))))
