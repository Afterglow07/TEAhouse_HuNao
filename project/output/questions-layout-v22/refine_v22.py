from pathlib import Path
O=Path(__file__).resolve().parent;p=O/'src/decor-assets.js';s=p.read_text(encoding='utf-8')
s=s.replace('fan_|plant_|teapot_', 'fan_|heritage_front_entry|architecture_front_extension|plant_|teapot_')
s=s.replace("add('gate',-.34,0,2.12,180)","add('gate',1.82,0,2.12,180)")
tag=" add('fan',1.30,2.61,-1.15,0);"
addition=''' // The lattice door is installed in a complete entrance, rather than overlaid on the old arch.
 var entryWallMat=new pc.StandardMaterial();entryWallMat.diffuse.set(.75,.69,.57);entryWallMat.shininess=2;entryWallMat.update();
 var entryWood=new pc.StandardMaterial();entryWood.diffuse.set(.19,.085,.035);entryWood.shininess=12;entryWood.update();
 var entryTile=new pc.StandardMaterial();entryTile.diffuse.set(.075,.19,.12);entryTile.shininess=15;entryTile.update();
 function entryBox(name,pos,size,mat){var e=new pc.Entity(name);e.addComponent('render',{type:'box',material:mat,castShadows:false});root.addChild(e);e.setPosition.apply(e,pos);e.setLocalScale.apply(e,size);return e;}
 entryBox('Entrance_left_plaster',[-.09,1.55,2.23],[2.52,3.10,.10],entryWallMat);
 entryBox('Entrance_right_plaster',[3.735,1.55,2.23],[2.53,3.10,.10],entryWallMat);
 entryBox('Entrance_lintel_plaster',[1.82,2.79,2.23],[1.30,.62,.10],entryWallMat);
 entryBox('Entrance_left_tiles',[-.09,.47,2.16],[2.52,.94,.045],entryTile);
 entryBox('Entrance_right_tiles',[3.735,.47,2.16],[2.53,.94,.045],entryTile);
 [1.17,2.47].forEach(function(x){entryBox('Entrance_wood_jamb',[x,1.21,2.13],[.11,2.42,.16],entryWood);});
 entryBox('Entrance_wood_header',[1.82,2.43,2.13],[1.52,.13,.18],entryWood);
 entryBox('Entrance_recessed_inner_door',[1.82,1.19,2.35],[1.28,2.38,.055],entryWood);
 entryBox('Entrance_threshold',[1.82,.025,2.12],[1.35,.05,.24],entryWood);
'''
assert tag in s;s=s.replace(tag,addition+tag);p.write_text(s,encoding='utf-8')
p=O/'inspect_v22.py';s=p.read_text(encoding='utf-8').replace("a.locator('#question-text').fill", "a.locator('#questions-tab-ask').click();a.locator('#question-text').fill").replace("[1.8,-4.7,0,-5]","[1.8,-4.3,0,-15]");p.write_text(s,encoding='utf-8')
p=O/'src/questions.js';s=p.read_text(encoding='utf-8').replace("input.oninput=function(){draft=input.value;postId=null;searchSeq++;};", "input.oninput=function(){draft=input.value;postId=null;searchSeq++;if(searchBusy){dialog.querySelector('#question-search-status').textContent='问题已修改，请重新查找。';results.replaceChildren();}};")
# Make related questions visible directly from an object's knowledge popup.
s=s.replace("function open(text,newScope,showBoard){", "function open(text,newScope,showBoard){")
p.write_text(s,encoding='utf-8')
print('entrance integrated; inspector targets updated')
