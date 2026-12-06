import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'output/teahouse-art-v2/胡闹茶楼-轻量与椅子修正版-v2.blend'))
def tree(obj,shift=0):
    points=[obj.matrix_world@v.co for v in obj.data.vertices]
    for p in points:p.x+=shift
    return BVHTree.FromPolygons(points,[p.vertices[:] for p in obj.data.polygons])
def bounds(obj):
    points=[obj.matrix_world@v.co for v in obj.data.vertices]
    return [min(p.x for p in points),max(p.x for p in points),min(p.y for p in points),max(p.y for p in points)]
chair=bpy.data.objects['chair.002_set_3']
walls=[o for o in bpy.context.scene.objects if o.name.startswith('heritage_left_window')]
walltrees=[(o.name,tree(o))for o in walls]
report={'chair':chair.name,'chairBounds':bounds(chair),'wallBounds':{o.name:bounds(o)for o in walls},'shiftTests':[]}
for amount in [0,.1,.2,.3,.4]:
    t=tree(chair,amount);report['shiftTests'].append({'moveX':amount,'triangleIntersections':{name:len(t.overlap(w))for name,w in walltrees}})
out=ROOT/'output/hi3d-parts-v1/window-chair-inspection.json';out.write_text(json.dumps(report,indent=2),encoding='utf-8');print('CHAIR_INSPECTION',json.dumps(report),flush=True)
