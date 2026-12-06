import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'output/teahouse-art-v3/茶楼-空桌与窗边修正版-v3.blend'))
def tree(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:]for p in o.data.polygons])
walls=[(o.name,tree(o)) for o in bpy.context.scene.objects if o.name.startswith('heritage_left_window')]
chairs=[o for o in bpy.context.scene.objects if o.name.startswith('chair.002_set_') and o.name.rsplit('_',1)[-1] in ['1','3','5']]
report={'windowChairs':{},'unrequestedTableSteamers':[],'menuTeaIntersections':{}}
for chair in chairs:
    t=tree(chair);report['windowChairs'][chair.name]={name:len(t.overlap(w))for name,w in walls}
report['unrequestedTableSteamers']=[o.name for o in bpy.context.scene.objects if o.name.startswith(('bamboo_steamer_','steamer_ring_','steamer_lid_'))]
for i in [1,2,3,4,5,6]:
    menu=bpy.data.objects.get(('menu_interactive'if i==1 else 'menu')+'_set_'+str(i))
    if not menu:continue
    t=tree(menu);report['menuTeaIntersections'][menu.name]={}
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and (o.name.startswith(('teapot_','tea_tray_')) and o.name.endswith('_'+str(i)) or o.name.startswith(('tea_cup_'+str(i)+'_','tea_liquor_'+str(i)+'_'))):
            count=len(t.overlap(tree(o)))
            if count:report['menuTeaIntersections'][menu.name][o.name]=count
(ROOT/'output/hi3d-parts-v1/scene-v3-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('SCENE_VERIFY',json.dumps(report),flush=True)
