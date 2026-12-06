import io,json,struct,hashlib
from pathlib import Path
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parent.parent
source=ROOT/'Hi3D鸟笼模型.glb'
out=ROOT/'output/bird-model-inspection';out.mkdir(exist_ok=True)
raw=source.read_bytes();n,t=struct.unpack_from('<II',raw,12);doc=json.loads(raw[20:20+n]);bn,bt=struct.unpack_from('<II',raw,20+n);binary=raw[28+n:28+n+bn]
types={5126:'<f4',5125:'<u4',5123:'<u2'};width={'SCALAR':1,'VEC2':2,'VEC3':3}
def accessor(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];return np.frombuffer(binary,dtype=types[a['componentType']],count=a['count']*width[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
p=doc['meshes'][0]['primitives'][0]
pos=accessor(p['attributes']['POSITION']);uv=accessor(p['attributes']['TEXCOORD_0']);indices=accessor(p['indices']).reshape(-1,3)
v=doc['bufferViews'][doc['images'][0]['bufferView']]
image=Image.open(io.BytesIO(binary[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])).convert('RGB')
image.save(out/'basecolor-original.jpg')
tex=np.asarray(image);h,w=tex.shape[:2]
def sample(coords):
 # glTF UV origin is the top-left of an image. GLTFLoader sets flipY=false.
 x=np.clip((coords[:,0]*w).astype(int),0,w-1);y=np.clip((coords[:,1]*h).astype(int),0,h-1);return tex[y,x].astype(np.float32)
# Sample centroid and all three corners. Remove only consistently dark triangles.
center_uv=(uv[indices[:,0]]+uv[indices[:,1]]+uv[indices[:,2]])/3
center_color=sample(center_uv)
maxima=np.maximum.reduce([sample(uv[indices[:,k]]).max(axis=1) for k in range(3)])
gold=center_color[:,0] > center_color[:,1]*1.4+12
report={'source':str(source),'source_sha256':hashlib.sha256(raw).hexdigest(),'vertices':len(pos),'triangles':len(indices),'meshes':len(doc['meshes']),'image_mode':image.mode,'image_size':image.size,'material_alpha_mode':doc['materials'][0].get('alphaMode','OPAQUE'),'variants':[]}
for limit in [40,65]:
 remove=(center_color.max(axis=1)<limit)&(maxima<limit+25)&(~gold)
 keep=np.ascontiguousarray(indices[~remove],dtype='<u4').ravel()
 d=json.loads(json.dumps(doc));data=bytearray(binary);data.extend(b'\x00'*((-len(data))%4));offset=len(data);data.extend(keep.tobytes())
 view_id=len(d['bufferViews']);d['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':keep.nbytes,'target':34963})
 acc_id=len(d['accessors']);d['accessors'].append({'bufferView':view_id,'componentType':5125,'count':len(keep),'type':'SCALAR','min':[int(keep.min())],'max':[int(keep.max())]})
 d['meshes'][0]['primitives'][0]['indices']=acc_id;d['buffers'][0]['byteLength']=len(data)
 js=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();js+=b' '*((-len(js))%4);data.extend(b'\x00'*((-len(data))%4))
 target=out/f'鸟笼-黑面清理试修-{limit}.glb'
 target.write_bytes(struct.pack('<III',0x46546c67,2,12+8+len(js)+8+len(data))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(data),0x004e4942)+data)
 report['variants'].append({'file':str(target),'threshold':limit,'removed_triangles':int(remove.sum()),'retained_triangles':int((~remove).sum()),'status':'experimental, needs visual verification; may remove shadowed geometry'})
(out/'inspection-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
