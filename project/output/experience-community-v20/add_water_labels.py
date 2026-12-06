from pathlib import Path
p=Path('output/experience-community-v20/src/decor-assets.js')
s=p.read_text(encoding='utf-8').replace(" add('tablets',4.87,1.32,.68,-90);"," var tablets=add('tablets',4.87,1.32,.68,-90);")
needle=" // Reuse the actual floor mesh"
insert=""" // Six editable dish labels on the existing water-sign boards; catalogue is the source.
 var tabletFoods=[0,1,2,4,6,7],tc=document.createElement('canvas');tc.width=1536;tc.height=1536;var tg=tc.getContext('2d');
 tg.fillStyle='#f1dda3';tg.textAlign='center';tg.textBaseline='middle';tg.font='bold 112px KaiTi,SimSun,serif';
 tabletFoods.forEach(function(index,col){var chars=Array.from(TEA_FOODS[index].name);chars.forEach(function(ch,row){tg.fillText(ch,128+col*256,400+row*155);});});
 var tt=new pc.Texture(app.graphicsDevice,{mipmaps:true});tt.setSource(tc);var tm=new pc.StandardMaterial();tm.name='Water_sign_menu_lettering';tm.diffuseMap=tt;tm.emissiveMap=tt;tm.emissive.set(.32,.32,.32);tm.opacityMap=tt;tm.opacityMapChannel='a';tm.blendType=pc.BLEND_NORMAL;tm.depthWrite=false;tm.cull=pc.CULLFACE_NONE;tm.update();
 var words=new pc.Entity('Water_sign_dish_names');words.addComponent('render',{type:'plane',material:tm,castShadows:false});tablets.addChild(words);words.setLocalScale(.70,1,.70);words.setLocalEulerAngles(90,0,0);words.setLocalPosition(0,.40,.033);words.dishNames=tabletFoods.map(function(i){return TEA_FOODS[i].name;});
"""
assert needle in s;s=s.replace(needle,insert+needle);p.write_text(s,encoding='utf-8')
