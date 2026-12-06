from pathlib import Path
p=Path(r"<PROJECT_ROOT>/playcanvas-shell/food-model-props.js")
s=p.read_text(encoding="utf-8")
s=s.replace("var bamboo=new pc.StandardMaterial();bamboo.diffuse.set(.56,.36,.17);bamboo.emissive.set(.02,.012,.005);bamboo.shininess=15;","""var bamboo=new pc.StandardMaterial();bamboo.diffuse.set(.76,.58,.35);bamboo.emissive.set(.014,.009,.004);bamboo.shininess=12;
 var bc=document.createElement('canvas');bc.width=256;bc.height=256;var bx=bc.getContext('2d');bx.fillStyle='#ae783b';bx.fillRect(0,0,256,256);
 for(var line=0;line<256;line++){var tone=Math.sin(line*.71)*9+Math.sin(line*.117)*6;bx.fillStyle='rgba('+(85+tone)+','+(47+tone)+',18,.20)';bx.fillRect(0,line,256,1);}
 for(var seam=0;seam<5;seam++){bx.fillStyle='rgba(70,38,12,.20)';bx.fillRect(seam*58,0,1,256);}
 var bt=new pc.Texture(app.graphicsDevice,{width:256,height:256,mipmaps:true});bt.setSource(bc);bt.addressU=pc.ADDRESS_REPEAT;bt.addressV=pc.ADDRESS_REPEAT;bamboo.diffuseMap=bt;""")
s=s.replace("function ring(profile){var p=[],n=[],idx=[],len=profile.length;","function ring(profile){var p=[],n=[],uv=[],idx=[],len=profile.length;")
s=s.replace("p.push(Math.cos(a)*profile[j][0],profile[j][1],Math.sin(a)*profile[j][0]);n.push", "p.push(Math.cos(a)*profile[j][0],profile[j][1],Math.sin(a)*profile[j][0]);uv.push(i/64,profile[j][1]/.095);n.push")
s=s.replace("mesh.setNormals(n);mesh.setIndices(idx);","mesh.setNormals(n);mesh.setUvs(0,uv);mesh.setIndices(idx);")
a=s.index(" var rim=ring(");b=s.index(" function band(",a)
s=s[:a]+""" var body=ring([[0,.010],[.098,.010],[.101,.002],[.106,.002],[.108,.008],[.108,.014],[.114,.019],[.114,.079],[.118,.081],[.118,.090],[.115,.095],[.108,.095],[.105,.090],[.105,.027],[.097,.024],[0,.024]]);
 var stripe=ring([[.1135,-.001],[.115,-.001],[.115,.001],[.1135,.001]]);
 var foodMeshes=new Map();
 function foodOnly(source,meta){
  var key=source.id+':'+meta.id;if(foodMeshes.has(key))return foodMeshes.get(key);
  var p=[],n=[],uv=[],ta=[],ix=[],kept=[];source.getPositions(p);source.getNormals(n);source.getUvs(0,uv);source.getIndices(ix);if(source.getTangents)source.getTangents(ta);
  var sx=.215/meta.width,sy=.085/meta.height;
  // Keep the food and central liner, discard each source's differently shaped basket.
  for(var t=0;t<ix.length;t+=3){var cx=0,cy=0,cz=0;
   for(var k=0;k<3;k++){var v=ix[t+k]*3;cx+=p[v]*sx/3;cy+=p[v+1]*sy/3+.008;cz+=p[v+2]*sx/3;}
   if(cx*cx+cz*cz<.100*.100&&cy>.034)kept.push(ix[t],ix[t+1],ix[t+2]);
  }
  var mesh=new pc.Mesh(app.graphicsDevice);mesh.setPositions(p);if(n.length)mesh.setNormals(n);if(uv.length)mesh.setUvs(0,uv);if(ta.length)mesh.setTangents(ta);mesh.setIndices(kept);mesh.update(pc.PRIMITIVE_TRIANGLES);foodMeshes.set(key,mesh);return mesh;
 }
""" +s[b:]
old="if(steam){model.setLocalScale(.215/meta.width,.085/meta.height,.215/meta.width);model.setLocalPosition(0,.008,0);band(root,'Steamer_rim',rim);band(root,'Steamer_foot',foot);}"
new="""if(steam){
   model.setLocalScale(.215/meta.width,.085/meta.height,.215/meta.width);model.setLocalPosition(0,.008,0);
   (function crop(e){if(e.render)e.render.meshInstances.forEach(function(mi){mi.mesh=foodOnly(mi.mesh,meta);});e.children.forEach(crop);})(model);
   band(root,'Standard_bamboo_basket',body);
   for(var h=0;h<4;h++){var line=band(root,'Bamboo_band_'+h,stripe);line.setLocalPosition(0,.029+h*.015,0);}
  }"""
assert old in s;s=s.replace(old,new)
s=s.replace("root.addChild(e);}\n var lidSource", "root.addChild(e);return e;}\n var lidSource")
# The shared basket also participates in ray picking through its food meshes.
s=s.replace("item.enabled=steam||level===n-1;","item.enabled=true;")
s=s.replace("root.setLocalPosition((slot%3-1)*.25,steam?.80:(slot<3?.44:.76),steam?(Math.floor(slot/3)-.5)*.25:0);","root.setLocalPosition((slot%3-1)*.25,steam?.78:(slot<3?.44:.76),steam?(Math.floor(slot/3)-.5)*.25:0);")
s=s.replace("item.setLocalPosition(0,steam?level*step:0,0);", "item.setLocalPosition(0,steam?level*step:level*.085,0);")
s=s.replace("if(old&&s.cart===1)old.enabled=false;", "if(old)old.enabled=true;")
s=s.replace("item.setLocalPosition(0,s.cart===0?s.items.length*step:0,0);", "item.setLocalPosition(0,s.cart===0?s.items.length*step:s.items.length*.085,0);")
p.write_text(s,encoding="utf-8")
p=Path(r"<PROJECT_ROOT>/output/two-cart-runtime-v1/verify_two_carts.py");s=p.read_text(encoding="utf-8").replace('trolleyTime===1",c,timeout=', 'trolleyTime===1",arg=c,timeout=').replace('diagnostics.selected===i",i,timeout=', 'diagnostics.selected===i",arg=i,timeout=');s=s.replace('#menu-exploration:not([hidden])','#tea-exploration:not([hidden])');p.write_text(s,encoding="utf-8")
print("Unified basket geometry, 3 visible dishes per type.")

