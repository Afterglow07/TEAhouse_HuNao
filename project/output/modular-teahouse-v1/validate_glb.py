import json, struct, os, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
results=[]
for path in root.glob('*.glb'):
    raw=path.read_bytes();magic,version,total=struct.unpack_from('<4sII',raw)
    assert magic==b'glTF' and version==2 and total==len(raw),path.name
    n,kind=struct.unpack_from('<II',raw,12);doc=json.loads(raw[20:20+n]);binary=raw[28+n:]
    def read(index):
        acc=doc['accessors'][index];view=doc['bufferViews'][acc['bufferView']]
        dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[acc['componentType']]
        width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[acc['type']]
        return np.ndarray((acc['count'],width),dtype=dtype,buffer=binary,offset=view.get('byteOffset',0)+acc.get('byteOffset',0),strides=(view.get('byteStride',np.dtype(dtype).itemsize*width),np.dtype(dtype).itemsize))
    triangles=0
    for m in doc['meshes']:
        for p in m['primitives']:
            a=read(p['attributes']['POSITION']);assert np.isfinite(a).all()
            idx=read(p['indices']);assert int(idx.max())<len(a)
            for name,ac in p['attributes'].items():assert len(read(ac))==len(a)
            triangles+=len(idx)//3
    results.append(dict(file=path.name,bytes=len(raw),meshes=len(doc['meshes']),mesh_nodes=sum('mesh'in n for n in doc.get('nodes',[])),unique_triangles=triangles,valid=True))
assert any(r['file']=='茶楼-独立资产组合-v1.glb' for r in results),'Combined model missing'
(root/'validation.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=False))
