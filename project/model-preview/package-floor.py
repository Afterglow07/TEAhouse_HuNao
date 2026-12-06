import struct,json
from pathlib import Path
root=Path(__file__).resolve().parent
f=(root.parent/'Hi3D茶楼模型.glb').open('rb');f.seek(12);n,_=struct.unpack('<II',f.read(8));d=json.loads(f.read(n));f.read(8);binary=f.read();parts=[];offset=0
for i,v in enumerate(d['bufferViews']):
 data=(root/'qa'/('floor-fixed-color.jpg' if i==2 else 'floor-fixed-mr.jpg')).read_bytes() if i == 2 else binary[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
 v['byteOffset']=offset;v['byteLength']=len(data);data+=b'\x00'*((-len(data))%4);parts.append(data);offset+=len(data)
for im in d['images']:im['mimeType']='image/jpeg'
d['buffers'][0]['byteLength']=offset
j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4);b=b''.join(parts)
out=root/'茶楼地面修正版.glb';out.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\x00')+b)
print(out.name,out.stat().st_size)


