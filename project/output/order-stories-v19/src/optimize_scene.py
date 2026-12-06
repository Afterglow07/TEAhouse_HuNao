"""Preserve the original artwork, export a lighter scene with tucked chairs and real bounds."""
import bpy
import json
import re
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'output/teahouse-art-v1/胡闹茶楼-美术修复版-v1.blend'
OUT = ROOT / 'output/teahouse-art-v3'
OUT.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
for obj in list(bpy.context.scene.objects):
    if obj.name.startswith(('bamboo_steamer_', 'steamer_ring_', 'steamer_lid_')):
        bpy.data.objects.remove(obj, do_unlink=True)
for obj in bpy.context.scene.objects:
    if re.search(r'_set_(1|3|5)$',obj.name) or re.search(r'^(?:teapot_(?:body|lid|knob|spout|handle)|tea_tray)_(1|3|5)$|^tea_(?:cup|liquor)_(1|3|5)_\d+$',obj.name):
        obj.location.x += .24
    if re.search(r'^(?:teapot_(?:body|lid|knob|spout|handle)|tea_tray)_\d+$|^tea_(?:cup|liquor)_\d+_\d+$',obj.name):
        obj.location.y += .37
        obj.location.z -= .015
chairs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith('chair')]
tables = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name.startswith('table_set_')]
original_faces = sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH')
processed = {}
for obj in chairs + tables:
    key = obj.data.as_pointer()
    if key in processed:
        obj.data = processed[key]
        continue
    obj.data = obj.data.copy()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    mod = obj.modifiers.new('Realtime geometric simplification', 'DECIMATE')
    mod.ratio = .20 if obj.name.startswith('chair') else .35
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    processed[key] = obj.data
    obj.select_set(False)

tables_by_set = {o.name.rsplit('_', 1)[-1]: o for o in tables}
for chair in chairs:
    table = tables_by_set[chair.name.rsplit('_', 1)[-1]]
    direction = Vector((chair.location.x - table.location.x, chair.location.y - table.location.y, 0))
    direction.normalize()
    chair.location.x = table.location.x + direction.x * .72
    chair.location.y = table.location.y + direction.y * .72
bpy.context.view_layer.update()

for obj in bpy.context.scene.objects:
    if re.match(r'^(?:menu_interactive|menu)_set_\d+$',obj.name):
        table=tables_by_set[obj.name.rsplit('_',1)[-1]]
        pts=[obj.matrix_world@Vector(v)for v in obj.bound_box]
        top=max((table.matrix_world@Vector(v)).z for v in table.bound_box)
        obj.location.x+=table.location.x+.12-(min(p.x for p in pts)+max(p.x for p in pts))/2
        obj.location.y+=table.location.y-.20-(min(p.y for p in pts)+max(p.y for p in pts))/2
        obj.location.z+=top+.003-min(p.z for p in pts)
bpy.context.view_layer.update()

def bounds(obj):
    points = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return {'name': obj.name, 'minX': min(p.x for p in points), 'maxX': max(p.x for p in points),
            'minZ': -max(p.y for p in points), 'maxZ': -min(p.y for p in points)}

layout = json.loads((ROOT / 'output/teahouse-art-v1/scene-layout.json').read_text(encoding='utf-8'))
fixed = [c for c in layout['colliders'] if not c['name'].startswith(('table_', 'chair_'))]
table_colliders = []
for o in tables:
    c = bounds(o)
    c.update(shape='circle', centerX=(c['minX']+c['maxX'])/2, centerZ=(c['minZ']+c['maxZ'])/2,
             radius=max(c['maxX']-c['minX'], c['maxZ']-c['minZ'])/2)
    table_colliders.append(c)
layout['colliders'] = table_colliders + [bounds(o) for o in chairs] + fixed
main_table=tables_by_set['1']
main_menu=bpy.data.objects['menu_interactive_set_1']
menu_points=[main_menu.matrix_world@Vector(v)for v in main_menu.bound_box]
layout['menuPos']=[(min(p.x for p in menu_points)+max(p.x for p in menu_points))/2,max(p.z for p in menu_points)+.005,-(min(p.y for p in menu_points)+max(p.y for p in menu_points))/2]
layout['tableTopY']=max((main_table.matrix_world@Vector(v)).z for v in main_table.bound_box)
layout['interactiveTable']={'x':main_table.location.x,'z':-main_table.location.y}
layout['asset'] = '../output/teahouse-art-v3/茶楼-空桌与窗边修正版-v3.glb'
layout['playerRadius'] = .18
(OUT / 'scene-layout.json').write_text(json.dumps(layout, ensure_ascii=False, indent=2), encoding='utf-8')
(ROOT / 'playcanvas-shell/scene-layout.js').write_text('window.TEAHOUSE_LAYOUT = ' + json.dumps(layout, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')

bpy.ops.object.select_all(action='DESELECT')
meshes = [o for o in bpy.context.scene.objects if o.type in {'MESH', 'CURVE'}]
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.export_scene.gltf(filepath=str(OUT / '茶楼-空桌与窗边修正版-v3.glb'), export_format='GLB', use_selection=True, export_extras=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / '茶楼-空桌与窗边修正版-v3.blend'))
report = {'originalFaces': original_faces, 'outputFaces': sum(len(o.data.polygons) for o in meshes if o.type == 'MESH'),
          'chairs': len(chairs), 'chairRadius': .72, 'playerRadius': .18, 'colliders': len(layout['colliders'])}
(OUT / 'optimization.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('OPTIMIZED', json.dumps(report), flush=True)
