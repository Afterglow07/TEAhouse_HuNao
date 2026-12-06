import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'output/teahouse-art-v3/茶楼-空桌与窗边修正版-v3.blend'))

def tree(o,delta=Vector((0,0,0))):
 return BVHTree.FromPolygons([o.matrix_world@v.co+delta for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
results=[]
for n in range(1,7):
 table=bpy.data.objects['table_set_'+str(n)];t=tree(table)
 for c in [o for o in bpy.context.scene.objects if o.name.endswith('_set_'+str(n)) and o.name.startswith('chair')]:
  v=Vector((c.location.x-table.location.x,c.location.y-table.location.y,0));delta=v.normalized()*.80-v
  hits=len(t.overlap(tree(c,delta)));results.append({'chair':c.name,'table':table.name,'crossingTriangles':hits})
assert len(results)==24 and all(r['crossingTriangles']==0 for r in results)
(OUT/'qa/furniture-final.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS all 24 chair/table pairs have no crossing triangles',flush=True)
