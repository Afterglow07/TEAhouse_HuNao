import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'output/teahouse-art-v3/茶楼-空桌与窗边修正版-v3.blend'))
table=bpy.data.objects['table_set_1'];chairs=[o for o in bpy.context.scene.objects if o.name.endswith('_set_1') and o.name.startswith('chair')]
def tree(o,delta=Vector((0,0,0))):
 return BVHTree.FromPolygons([o.matrix_world@v.co+delta for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
t=tree(table);result=[]
for r in [.72,.76,.78,.80,.81,.82,.83,.84,.86]:
 hits=[]
 for c in chairs:
  v=Vector((c.location.x-table.location.x,c.location.y-table.location.y,0));delta=v.normalized()*r-v
  hits.append({'chair':c.name,'crossingTriangles':len(t.overlap(tree(c,delta)))})
 result.append({'radius':r,'hits':hits});print('RADIUS',r,hits,flush=True)
(OUT/'qa/furniture-intersections.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
