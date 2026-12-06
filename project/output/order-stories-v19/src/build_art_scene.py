import bpy
import bmesh
import json
import math
import random
import numpy as np
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "output" / "modular-teahouse-v1" / "茶楼-独立资产组合-v1.glb"
OUT = ROOT / "output" / "teahouse-art-v1"
TEX = OUT / "textures"
OUT.mkdir(parents=True, exist_ok=True)
random.seed(20261129)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    pass

bpy.ops.import_scene.gltf(filepath=str(SOURCE))
imported = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}

# Bring the slightly pink Hi3D tabletop into the same dark timber palette as the room.
def tint_base_image(material_name, factors):
    material = bpy.data.materials.get(material_name)
    if not material or not material.use_nodes:
        return
    bsdf = material.node_tree.nodes.get('Principled BSDF')
    for link in material.node_tree.links:
        if link.to_node == bsdf and link.to_socket.name == 'Base Color' and link.from_node.type == 'TEX_IMAGE':
            image = link.from_node.image
            pixels = np.asarray(image.pixels[:], dtype=np.float32).reshape((image.size[1], image.size[0], 4))
            pixels[..., :3] *= np.asarray(factors, dtype=np.float32)
            image.pixels.foreach_set(pixels.ravel())
            image.update()
            image.pack()
            break

tint_base_image('pbr_material.001', (0.62, 0.55, 0.48))
shell = imported['shell']


def extract_shell(name, predicate):
    mesh = shell.data.copy()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.matrix_world = shell.matrix_world.copy()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    remove = [f for f in bm.faces if not predicate(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=remove, context='FACES')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


left_window = extract_shell(
    'heritage_left_window_A',
    lambda c: c.x < -0.75 and c.y > -1.95 and c.z > -0.02 and c.z < 2.94,
)
front_entry = extract_shell(
    'heritage_front_entry',
    lambda c: c.y < -1.92 and c.z < 3.06,
)
left_window_b = left_window.copy()
left_window_b.data = left_window.data
left_window_b.name = 'heritage_left_window_B'
bpy.context.collection.objects.link(left_window_b)
left_window_b.location.y += 4.438

for name in ['shell', 'floor-planar']:
    obj = imported.get(name)
    if obj:
        bpy.data.objects.remove(obj, do_unlink=True)


def image_material(name, stem=None, color=(0.5, 0.5, 0.5, 1), roughness=0.5, metallic=0.0, normal_strength=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if stem:
        base = nodes.new('ShaderNodeTexImage')
        base.image = bpy.data.images.load(str(TEX / f'{stem}_base.png'), check_existing=True)
        base.label = 'Base color'
        links.new(base.outputs['Color'], bsdf.inputs['Base Color'])
        rough = nodes.new('ShaderNodeTexImage')
        rough.image = bpy.data.images.load(str(TEX / f'{stem}_rough.png'), check_existing=True)
        rough.image.colorspace_settings.name = 'Non-Color'
        links.new(rough.outputs['Color'], bsdf.inputs['Roughness'])
        normal_tex = nodes.new('ShaderNodeTexImage')
        normal_tex.image = bpy.data.images.load(str(TEX / f'{stem}_normal.png'), check_existing=True)
        normal_tex.image.colorspace_settings.name = 'Non-Color'
        normal = nodes.new('ShaderNodeNormalMap')
        normal.inputs['Strength'].default_value = normal_strength
        links.new(normal_tex.outputs['Color'], normal.inputs['Color'])
        links.new(normal.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def simple_material(name, color, roughness=0.5, metallic=0.0, emission=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*emission[0], 1)
        bsdf.inputs['Emission Strength'].default_value = emission[1]
    return mat


M = {
    'floor': image_material('ART_warm_terrazzo', 'terrazzo', roughness=0.45, normal_strength=0.24),
    'tile': image_material('ART_jade_ceramic', 'jade_tile', roughness=0.28, normal_strength=0.4),
    'plaster': image_material('ART_lime_plaster', 'lime_plaster', roughness=0.82, normal_strength=0.18),
    'wood': image_material('ART_aged_dark_wood', 'aged_wood', roughness=0.4, normal_strength=0.22),
    'brass': simple_material('ART_aged_brass', (0.42, 0.28, 0.11), 0.3, 0.75),
    'porcelain': simple_material('ART_warm_porcelain', (0.84, 0.86, 0.79), 0.18),
    'bamboo': simple_material('ART_steamer_bamboo', (0.57, 0.38, 0.18), 0.48),
    'tea': simple_material('ART_tea_liquor', (0.16, 0.065, 0.018), 0.16),
    'cloth': simple_material('ART_linen', (0.77, 0.73, 0.61), 0.92),
    'leaf': simple_material('ART_leaf_green', (0.11, 0.26, 0.12), 0.52),
    'leaf_light': simple_material('ART_leaf_light', (0.2, 0.34, 0.13), 0.5),
    'soil': simple_material('ART_pot_soil', (0.055, 0.035, 0.018), 1.0),
    'rubber': simple_material('ART_wheel_rubber', (0.035, 0.03, 0.024), 0.8),
    'lamp': simple_material('ART_lamp_glow', (0.92, 0.79, 0.5), 0.32, emission=((1.0, 0.72, 0.35), 1.8)),
}
M['leaf'].use_backface_culling = False
M['leaf_light'].use_backface_culling = False

art_mat = simple_material('ART_wall_painting', (0.8, 0.75, 0.62), 0.85)
art_bsdf = art_mat.node_tree.nodes.get('Principled BSDF')
art_tex = art_mat.node_tree.nodes.new('ShaderNodeTexImage')
art_tex.image = bpy.data.images.load(str(TEX / 'wall_art.png'), check_existing=True)
art_mat.node_tree.links.new(art_tex.outputs['Color'], art_bsdf.inputs['Base Color'])


def assign_mat(obj, mat):
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


def bevel(obj, amount=0.02, segments=3):
    mod = obj.modifiers.new('Soft crafted edges', 'BEVEL')
    mod.width = amount
    mod.segments = segments
    mod = obj.modifiers.new('Weighted corner normals', 'WEIGHTED_NORMAL')
    return obj


def box(name, location, dimensions, mat, edge=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign_mat(obj, mat)
    if edge:
        bevel(obj, edge)
    return obj


def cylinder(name, location, radius, depth, mat, vertices=40, rotation=None, edge=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    if rotation:
        obj.rotation_euler = rotation
    assign_mat(obj, mat)
    for poly in obj.data.polygons:
        poly.use_smooth = len(poly.vertices) == 4
    if edge:
        bevel(obj, edge, 2)
    return obj


def sphere(name, location, scale, mat, segments=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    assign_mat(obj, mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def torus(name, location, major, minor, mat, rotation=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=48, minor_segments=10, location=location)
    obj = bpy.context.object
    obj.name = name
    if rotation:
        obj.rotation_euler = rotation
    assign_mat(obj, mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def quad(name, vertices, mat, physical_uv=(1, 1)):
    mesh = bpy.data.meshes.new(name + '_mesh')
    mesh.from_pydata(vertices, [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    assign_mat(obj, mat)
    uv = mesh.uv_layers.new(name='Physical UV')
    width, height = physical_uv
    coords = [(0, 0), (width, 0), (width, height), (0, height)]
    for loop in mesh.loops:
        uv.data[loop.index].uv = coords[loop.vertex_index]
    return obj


def lathe(name, location, profile, mat, segments=48):
    vertices = []
    faces = []
    for radius, z in profile:
        for i in range(segments):
            angle = math.tau * i / segments
            vertices.append((radius * math.cos(angle), radius * math.sin(angle), z))
    for row in range(len(profile) - 1):
        for i in range(segments):
            a = row * segments + i
            b = row * segments + (i + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    mesh = bpy.data.meshes.new(name + '_mesh')
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    assign_mat(obj, mat)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def tube_curve(name, points, radius, mat):
    curve = bpy.data.curves.new(name + '_curve', 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 16
    curve.bevel_depth = radius
    curve.bevel_resolution = 4
    spline = curve.splines.new('BEZIER')
    spline.bezier_points.add(len(points) - 1)
    for p, co in zip(spline.bezier_points, points):
        p.co = co
        p.handle_left_type = 'AUTO'
        p.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj.select_set(False)
    return obj


# Large enclosed room: 7.1 m wide and 8.9 m deep.
x0, x1 = -2.05, 5.05
y0, y1 = -2.25, 6.65
floor_z = 0.013
quad('architecture_floor', [(x0, y0, floor_z), (x1, y0, floor_z), (x1, y1, floor_z), (x0, y1, floor_z)], M['floor'], ((x1-x0)/2.0, (y1-y0)/2.0))
quad('architecture_right_plaster', [(4.985, y1, 0.95), (4.985, y0, 0.95), (4.985, y0, 3.15), (4.985, y1, 3.15)], M['plaster'], ((y1-y0)/2.0, 2.2/2.0))
quad('architecture_right_tile', [(4.97, y1, 0.02), (4.97, y0, 0.02), (4.97, y0, 0.96), (4.97, y1, 0.96)], M['tile'], ((y1-y0)/0.6, 0.94/0.6))
quad('architecture_back_plaster', [(x0, 6.635, 0.95), (x1, 6.635, 0.95), (x1, 6.635, 3.15), (x0, 6.635, 3.15)], M['plaster'], ((x1-x0)/2.0, 2.2/2.0))
quad('architecture_back_tile', [(x0, 6.62, 0.02), (x1, 6.62, 0.02), (x1, 6.62, 0.96), (x0, 6.62, 0.96)], M['tile'], ((x1-x0)/0.6, 0.94/0.6))
quad('architecture_front_extension', [(1.96, -2.21, 0.02), (1.96, -2.21, 3.15), (5.0, -2.21, 3.15), (5.0, -2.21, 0.02)], M['plaster'], (3.04/2.0, 3.13/2.0))
quad('architecture_front_extension_tile', [(1.96, -2.195, 0.02), (1.96, -2.195, 0.96), (5.0, -2.195, 0.96), (5.0, -2.195, 0.02)], M['tile'], (3.04/0.6, 0.94/0.6))
quad('architecture_ceiling', [(x0, y1, 3.16), (x1, y1, 3.16), (x1, y0, 3.16), (x0, y0, 3.16)], M['wood'], ((x1-x0)/1.8, (y1-y0)/1.8))

for x in [4.91]:
    box('right_baseboard', (x, 2.2, 0.09), (0.11, 8.9, 0.16), M['wood'], 0.012)
    box('right_chair_rail', (x, 2.2, 0.99), (0.13, 8.9, 0.085), M['wood'], 0.012)
for y in [6.55]:
    box('back_baseboard', (1.5, y, 0.09), (7.1, 0.12, 0.16), M['wood'], 0.012)
    box('back_chair_rail', (1.5, y, 0.99), (7.1, 0.13, 0.085), M['wood'], 0.012)
for y in [-2.1, 0.1, 2.3, 4.5, 6.55]:
    box('ceiling_cross_beam', (1.5, y, 3.02), (7.1, 0.18, 0.24), M['wood'], 0.018)
    box('right_wall_column', (4.89, y, 1.52), (0.17, 0.16, 3.04), M['wood'], 0.015)
for x in [-1.95, 1.5, 4.9]:
    box('ceiling_long_beam', (x, 2.2, 2.96), (0.18, 8.9, 0.24), M['wood'], 0.018)
for x in [-1.92, 0.25, 2.5, 4.88]:
    box('back_wall_column', (x, 6.53, 1.52), (0.14, 0.16, 3.04), M['wood'], 0.014)

# Furniture sets use the original detailed Hi3D table and four chair meshes.
original_names = ['table', 'chair', 'chair.001', 'chair.002', 'chair.003', 'menu']
originals = {name: imported[name] for name in original_names}
original_locations = {name: originals[name].location.copy() for name in original_names}
base_table = originals['table'].location.copy()
set_positions = [(0.0, -0.45), (3.40, -0.45), (0.0, 2.25), (3.40, 2.25), (0.0, 5.0), (3.40, 5.0)]
set_objects = []
layout_tables = []
for set_index, (tx, ty) in enumerate(set_positions):
    delta = Vector((tx - base_table.x, ty - base_table.y, 0))
    current = []
    for name in original_names:
        source = originals[name]
        if set_index == 0:
            obj = source
        else:
            obj = source.copy()
            obj.data = source.data
            bpy.context.collection.objects.link(obj)
        obj.location = original_locations[name] + delta
        obj.name = f'{"menu_interactive" if name == "menu" and set_index == 0 else name}_set_{set_index + 1}'
        current.append(obj)
    set_objects.append(current)
    layout_tables.append({'x': tx, 'y': ty})


def tea_set(tx, ty, index):
    z = 0.79
    tray = box(f'tea_tray_{index}', (tx - 0.16, ty - 0.14, z + 0.008), (0.34, 0.25, 0.018), M['wood'], 0.014)
    pot_x, pot_y = tx - 0.19, ty - 0.12
    sphere(f'teapot_body_{index}', (pot_x, pot_y, z + 0.078), (0.075, 0.064, 0.06), M['porcelain'])
    lathe(f'teapot_lid_{index}', (pot_x, pot_y, z + 0.124), [(0, 0), (0.048, 0), (0.052, 0.008), (0.025, 0.02), (0, 0.022)], M['porcelain'])
    sphere(f'teapot_knob_{index}', (pot_x, pot_y, z + 0.151), (0.014, 0.014, 0.012), M['brass'], 24, 12)
    tube_curve(f'teapot_spout_{index}', [(pot_x + 0.055, pot_y, z + 0.07), (pot_x + 0.11, pot_y, z + 0.09), (pot_x + 0.14, pot_y, z + 0.135)], 0.014, M['porcelain'])
    torus(f'teapot_handle_{index}', (pot_x - 0.075, pot_y, z + 0.083), 0.044, 0.009, M['porcelain'], (math.pi/2, 0, 0))
    for cup_index, (dx, dy) in enumerate([(0.02, -0.055), (0.03, 0.075)]):
        cx, cy = tx - 0.08 + dx, ty - 0.16 + dy
        lathe(f'tea_cup_{index}_{cup_index}', (cx, cy, z + 0.022), [(0.026, 0), (0.034, 0.006), (0.036, 0.046), (0.032, 0.05), (0.029, 0.044), (0.027, 0.012)], M['porcelain'])
        cylinder(f'tea_liquor_{index}_{cup_index}', (cx, cy, z + 0.061), 0.029, 0.003, M['tea'])
    steamer_x, steamer_y = tx + 0.21, ty + 0.13
    lathe(f'bamboo_steamer_{index}', (steamer_x, steamer_y, z + 0.015), [(0.095, 0), (0.105, 0.006), (0.105, 0.065), (0.098, 0.07), (0.093, 0.012)], M['bamboo'])
    torus(f'steamer_ring_{index}', (steamer_x, steamer_y, z + 0.078), 0.103, 0.007, M['bamboo'])
    for slat in range(-4, 5):
        width = math.sqrt(max(0, 0.098 ** 2 - (slat * 0.02) ** 2)) * 2
        box(f'steamer_lid_{index}_{slat}', (steamer_x, steamer_y + slat * 0.02, z + 0.081), (width, 0.014, 0.007), M['bamboo'], 0.003)


for i, (tx, ty) in enumerate(set_positions):
    tea_set(tx, ty, i + 1)

# Rear tea cabinet with visible shelves and individual canisters.
cab_x, cab_y = 1.5, 6.27
box('tea_cabinet_base', (cab_x, cab_y, 0.46), (2.5, 0.54, 0.86), M['wood'], 0.025)
box('tea_cabinet_counter', (cab_x, cab_y - 0.02, 0.91), (2.62, 0.6, 0.08), M['wood'], 0.022)
box('tea_cabinet_back', (cab_x, 6.48, 1.78), (2.5, 0.08, 1.7), M['wood'], 0.012)
for dx in [-1.22, 1.22]:
    box('tea_cabinet_side', (cab_x + dx, cab_y, 1.78), (0.08, 0.5, 1.72), M['wood'], 0.012)
for z in [1.12, 1.53, 1.94, 2.35, 2.55]:
    box('tea_cabinet_shelf', (cab_x, cab_y, z), (2.48, 0.51, 0.055), M['wood'], 0.01)
for row, z in enumerate([1.15, 1.56, 1.97, 2.38]):
    for col in range(8):
        x = cab_x - 1.04 + col * 0.30
        mat = M['porcelain'] if (row + col) % 3 else M['brass']
        cylinder(f'tea_canister_{row}_{col}', (x, 6.20, z + 0.13), 0.09, 0.23, mat, 32, edge=0.007)
        cylinder(f'tea_canister_lid_{row}_{col}', (x, 6.20, z + 0.252), 0.096, 0.025, M['wood'], 32, edge=0.005)
for dx in [-0.62, 0.62]:
    box('cabinet_door_panel', (cab_x + dx, 5.982, 0.48), (1.12, 0.035, 0.68), M['wood'], 0.018)
    torus('cabinet_brass_handle', (cab_x + dx + 0.34, 5.951, 0.52), 0.036, 0.006, M['brass'], (math.pi/2, 0, 0))

box('shop_sign_board', (1.5, 6.46, 2.82), (2.25, 0.09, 0.43), M['wood'], 0.035)
font_curve = bpy.data.curves.new('shop_sign_lettering', 'FONT')
font_curve.body = '胡闹茶楼'
font_curve.align_x = 'CENTER'
font_curve.align_y = 'CENTER'
font_curve.size = 0.29
font_curve.extrude = 0.004
try:
    font_curve.font = bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
except RuntimeError:
    pass
font_obj = bpy.data.objects.new('shop_sign_lettering', font_curve)
bpy.context.collection.objects.link(font_obj)
font_obj.location = (1.5, 6.399, 2.82)
font_obj.rotation_euler = (math.pi/2, 0, 0)
font_curve.materials.append(M['brass'])
bpy.ops.object.select_all(action='DESELECT')
font_obj.select_set(True)
bpy.context.view_layer.objects.active = font_obj
bpy.ops.object.convert(target='MESH')

# Wall art and a restrained clock give the long right wall a rhythm.
def wall_art_right(y, index):
    x = 4.91
    z = 1.98
    quad(f'right_wall_art_{index}', [(x, y + 0.38, z - 0.52), (x, y - 0.38, z - 0.52), (x, y - 0.38, z + 0.52), (x, y + 0.38, z + 0.52)], art_mat, (1, 1))
    for dy in [-0.43, 0.43]:
        box('art_vertical_frame', (x - 0.018, y + dy, z), (0.07, 0.065, 1.18), M['wood'], 0.01)
    for dz in [-0.57, 0.57]:
        box('art_horizontal_frame', (x - 0.018, y, z + dz), (0.07, 0.91, 0.065), M['wood'], 0.01)

wall_art_right(0.85, 1)
wall_art_right(3.65, 2)

# Dim-sum trolley: crafted edges, rails, wheels, bamboo steamers and linen.
cart_x, cart_y = 1.30, 1.00
for z in [0.30, 0.76]:
    box('cart_wood_shelf', (cart_x, cart_y, z), (0.76, 0.48, 0.055), M['wood'], 0.018)
for dx in [-0.34, 0.34]:
    for dy in [-0.20, 0.20]:
        cylinder('cart_brass_post', (cart_x + dx, cart_y + dy, 0.51), 0.018, 0.76, M['brass'], 24)
        torus('cart_wheel', (cart_x + dx, cart_y + dy, 0.12), 0.072, 0.017, M['rubber'], (math.pi/2, 0, 0))
        cylinder('cart_wheel_hub', (cart_x + dx, cart_y + dy, 0.12), 0.024, 0.045, M['brass'], 24, (math.pi/2, 0, 0))
for dy in [-0.225, 0.225]:
    tube_curve('cart_brass_rail', [(cart_x - 0.35, cart_y + dy, 0.79), (cart_x, cart_y + dy, 0.84), (cart_x + 0.35, cart_y + dy, 0.79)], 0.012, M['brass'])
box('cart_linen', (cart_x - 0.15, cart_y, 0.795), (0.32, 0.43, 0.008), M['cloth'], 0.008)
for i, (dx, dy, levels) in enumerate([(-0.18, 0.02, 2), (0.18, 0.03, 3)]):
    for level in range(levels):
        z = 0.82 + level * 0.07
        lathe(f'cart_steamer_{i}_{level}', (cart_x + dx, cart_y + dy, z), [(0.12, 0), (0.13, 0.008), (0.13, 0.062), (0.12, 0.068), (0.115, 0.015)], M['bamboo'])
        torus('cart_steamer_rim', (cart_x + dx, cart_y + dy, z + 0.063), 0.126, 0.007, M['bamboo'])
    lathe(f'cart_steamer_lid_{i}', (cart_x + dx, cart_y + dy, 0.82 + levels * 0.07), [(0, 0.025), (0.06, 0.02), (0.13, 0), (0.13, -0.006)], M['bamboo'])

# Plants with actual leaf geometry rather than flat green blobs.
def plant(name, x, y, scale=1.0):
    lathe(name + '_pot', (x, y, 0.02), [(0.16*scale, 0), (0.21*scale, 0.05*scale), (0.25*scale, 0.38*scale), (0.23*scale, 0.43*scale), (0.19*scale, 0.43*scale), (0.18*scale, 0.38*scale)], M['porcelain'])
    cylinder(name + '_soil', (x, y, 0.40*scale), 0.19*scale, 0.02, M['soil'])
    for i in range(28):
        angle = i * 2.39996 + random.uniform(-0.2, 0.2)
        radius = random.uniform(0.08, 0.34) * scale
        z = random.uniform(0.62, 1.34) * scale
        start = Vector((x, y, 0.38*scale))
        end = Vector((x + math.cos(angle)*radius, y + math.sin(angle)*radius, z))
        tube_curve(name + '_stem', [start, (start+end)*0.5 + Vector((0, 0, 0.1*scale)), end], 0.006*scale, M['leaf'])
        length = random.uniform(0.20, 0.34) * scale
        width = length * 0.28
        direction = Vector((math.cos(angle), math.sin(angle), random.uniform(0.1, 0.65))).normalized()
        side = Vector((-math.sin(angle), math.cos(angle), 0))
        center = end + direction * length * 0.42
        vertices = [end, center + side*width, end + direction*length, center - side*width, center + Vector((0, 0, 0.025*scale))]
        mesh = bpy.data.meshes.new(name + '_leaf_mesh')
        mesh.from_pydata(vertices, [], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
        mesh.update()
        obj = bpy.data.objects.new(name + '_leaf', mesh)
        bpy.context.collection.objects.link(obj)
        assign_mat(obj, M['leaf_light'] if i % 4 == 0 else M['leaf'])

plant('plant_front_right', 4.52, -1.48, 1.05)
plant('plant_back_right', 4.47, 5.95, 1.15)
plant('plant_back_left', -0.85, 5.95, 0.95)

# Pendant lights and ceiling fans, positioned along the central aisle.
lamp_positions = []
for i, y in enumerate([-0.40, 2.40, 5.20]):
    x = 1.30
    cylinder(f'pendant_cord_{i}', (x, y, 2.87), 0.009, 0.46, M['brass'], 20)
    lathe(f'pendant_shade_{i}', (x, y, 2.45), [(0.22, 0), (0.20, 0.04), (0.12, 0.17), (0.05, 0.23), (0.035, 0.24)], M['porcelain'])
    torus(f'pendant_rim_{i}', (x, y, 2.45), 0.218, 0.009, M['brass'])
    sphere(f'pendant_diffuser_{i}', (x, y, 2.49), (0.095, 0.095, 0.06), M['lamp'])
    lamp_positions.append([x, y, 2.39])
for i, y in enumerate([1.15, 4.35]):
    x = 1.30
    cylinder(f'fan_stem_{i}', (x, y, 2.84), 0.025, 0.34, M['brass'], 28)
    sphere(f'fan_hub_{i}', (x, y, 2.68), (0.09, 0.09, 0.07), M['brass'])
    for blade in range(4):
        angle = blade * math.pi / 2 + 0.25
        obj = box(f'fan_blade_{i}_{blade}', (x + math.cos(angle)*0.27, y + math.sin(angle)*0.27, 2.68), (0.46, 0.105, 0.022), M['wood'], 0.025)
        obj.rotation_euler.z = angle

# Layout metadata uses PlayCanvas coordinates (x, y-up, z).
colliders = []
for i, (tx, ty) in enumerate(set_positions):
    colliders.append({'name': f'table_{i+1}', 'minX': tx-0.54, 'maxX': tx+0.54, 'minZ': -ty-0.54, 'maxZ': -ty+0.54})
    for dx, dy in [(0, -0.82), (0, 0.82), (-0.82, 0), (0.82, 0)]:
        colliders.append({'name': f'chair_{i+1}', 'minX': tx+dx-0.29, 'maxX': tx+dx+0.29, 'minZ': -(ty+dy)-0.34, 'maxZ': -(ty+dy)+0.34})
colliders.extend([
    {'name': 'dim_sum_cart', 'minX': cart_x-0.46, 'maxX': cart_x+0.46, 'minZ': -cart_y-0.35, 'maxZ': -cart_y+0.35},
    {'name': 'tea_cabinet', 'minX': 0.12, 'maxX': 2.88, 'minZ': -6.55, 'maxZ': -5.86},
    {'name': 'plant_front', 'minX': 4.15, 'maxX': 4.9, 'minZ': 1.1, 'maxZ': 1.9},
])
main_menu = set_objects[0][-1]
bpy.context.view_layer.update()
menu_world = main_menu.matrix_world @ Vector((0, 0, 0))
layout = {
    'bounds': {'minX': -0.92, 'maxX': 4.64, 'minZ': -5.78, 'maxZ': 1.88},
    'spawn': [-0.82, 1.62, 1.83],
    'yaw': -20,
    'pitch': -4,
    'menuPos': [menu_world.x, menu_world.z + 0.025, -menu_world.y],
    'colliders': colliders,
    'lamps': [[p[0], p[2], -p[1]] for p in lamp_positions],
}
layout_json = json.dumps(layout, ensure_ascii=False, indent=2)
(OUT / 'scene-layout.json').write_text(layout_json, encoding='utf-8')
(ROOT / 'playcanvas-shell' / 'scene-layout.js').write_text('window.TEAHOUSE_LAYOUT = ' + layout_json + ';\n', encoding='utf-8')

# Neutralize hidden selection and export a self-contained GLB without Blender lights.
bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.context.scene.objects:
    if obj.type == 'MESH':
        obj.select_set(True)

bpy.ops.wm.save_as_mainfile(filepath=str(OUT / '胡闹茶楼-美术修复版-v1.blend'))
bpy.ops.export_scene.gltf(
    filepath=str(OUT / '胡闹茶楼-美术修复版-v1.glb'),
    export_format='GLB',
    use_selection=True,
    export_apply=True,
    export_cameras=False,
    export_lights=False,
    export_animations=False,
    export_extras=True,
)

# A Cycles reference render makes the intended art direction inspectable on its own.
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1500
scene.render.resolution_y = 1050
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.world.color = (0.22, 0.20, 0.16)
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -0.35


def area_light(name, location, target, energy, color, size):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.color = color
    data.shape = 'DISK'
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    return obj

area_light('window_sun_front', (-3.4, -0.6, 2.45), (1.4, 0.7, 0.3), 1050, (1.0, 0.79, 0.50), 3.0)
area_light('window_sun_back', (-3.4, 3.9, 2.5), (1.7, 4.0, 0.3), 1150, (1.0, 0.84, 0.57), 3.2)
area_light('ceiling_soft_fill', (1.5, 2.1, 2.95), (1.5, 2.1, 0.0), 420, (1.0, 0.76, 0.49), 4.0)
area_light('front_soft_fill', (2.3, -1.9, 2.2), (0.6, 2.4, 1.0), 260, (0.72, 0.82, 1.0), 3.0)
for i, (x, y, z) in enumerate(lamp_positions):
    data = bpy.data.lights.new(f'pendant_light_{i}', 'POINT')
    data.energy = 48
    data.color = (1.0, 0.67, 0.33)
    data.shadow_soft_size = 0.18
    obj = bpy.data.objects.new(f'pendant_light_{i}', data)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, y, z)

camera_data = bpy.data.cameras.new('Entrance composition')
camera = bpy.data.objects.new('Entrance composition', camera_data)
bpy.context.collection.objects.link(camera)
camera.location = (-0.82, -1.83, 1.62)
target = Vector((1.12, 2.50, 1.18))
camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera_data.lens = 21.5
camera_data.sensor_width = 36
scene.camera = camera
scene.render.filepath = str(OUT / 'qa' / 'blender-entrance.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / '胡闹茶楼-美术修复版-v1.blend'))
print('ART_SCENE_COMPLETE', str(OUT / '胡闹茶楼-美术修复版-v1.glb'))
print('LAYOUT_JSON', json.dumps(layout, ensure_ascii=False))
