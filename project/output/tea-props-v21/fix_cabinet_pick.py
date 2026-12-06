from pathlib import Path
p=Path(__file__).resolve().parent/'src/decor-assets.js';s=p.read_text(encoding='utf-8')
tag=' function pick(clientX,clientY)'
helper='''
 // A cabinet's enclosing box covers empty shelves too. Resolve its actual triangles
 // only when clicked, so jars inside an opening are not intercepted by empty space.
 var pickGeometry=new Map();
 function cabinetDistance(mi,ray){
  var mesh=mi.mesh,data=pickGeometry.get(mesh.id);
  if(!data){data={p:[],ix:[]};mesh.getPositions(data.p);mesh.getIndices(data.ix);pickGeometry.set(mesh.id,data);}
  var inv=mi.node.getWorldTransform().clone().invert(),o=inv.transformPoint(ray.origin),d=inv.transformVector(ray.direction),p=data.p,ix=data.ix,best=Infinity;
  for(var k=0;k<ix.length;k+=3){
   var a=ix[k]*3,b=ix[k+1]*3,c=ix[k+2]*3,e1x=p[b]-p[a],e1y=p[b+1]-p[a+1],e1z=p[b+2]-p[a+2],e2x=p[c]-p[a],e2y=p[c+1]-p[a+1],e2z=p[c+2]-p[a+2];
   var hx=d.y*e2z-d.z*e2y,hy=d.z*e2x-d.x*e2z,hz=d.x*e2y-d.y*e2x,det=e1x*hx+e1y*hy+e1z*hz;if(Math.abs(det)<1e-9)continue;
   var sx=o.x-p[a],sy=o.y-p[a+1],sz=o.z-p[a+2],u=(sx*hx+sy*hy+sz*hz)/det;if(u<0||u>1)continue;
   var qx=sy*e1z-sz*e1y,qy=sz*e1x-sx*e1z,qz=sx*e1y-sy*e1x,v=(d.x*qx+d.y*qy+d.z*qz)/det;if(v<0||u+v>1)continue;
   var t=(e2x*qx+e2y*qy+e2z*qz)/det;if(t>0&&t<best)best=t;
  }return best;
 }
'''
assert tag in s;s=s.replace(tag,helper+tag);s=s.replace('var d=o.distance(hit);if(d<10',"var d=item.id==='cabinet'?cabinetDistance(mi,ray):o.distance(hit);if(d<10")
p.write_text(s,encoding='utf-8')
p=Path(__file__).resolve().parent/'verify_v21.py';s=p.read_text(encoding='utf-8').replace("a.evaluate('teahouse.teleport(1.8,-4.7,0,-2)');xy=", "a.evaluate('teahouse.teleport(1.8,-4.7,0,-2)');a.wait_for_timeout(300);xy=");p.write_text(s,encoding='utf-8')
