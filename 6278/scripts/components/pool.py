"""Honor backyard pool — additive companion to honor_exterior.py.

RUN: Run the house script first, then run this file in Blender's Text Editor.
This file NEVER imports, executes, edits, deletes or recolors the house. It only
replaces its own HONOR_POOL collection when rerun. One adjustable bench light; no cameras, ground
plane, landscaping, simulations or external textures are added.
Procedural Glacier concrete and Lapis Blue waterline; flat Principled colors elsewhere.
Sets scene-wide Standard/sRGB color management; no companion script required.
Cage structure is retained without screen sheets by default.
Appearance varies with lighting. All surface materials use lit Principled shaders.

REFERENCE: supplied pool_specs.jpg, pool1.jpeg and pool2.jpeg.
Plan dimensions govern geometry; renders govern approximate finishes.
  Basin 24 x 12 ft plus 7 x 3.5 ft entry bay: 312.5 sf, perimeter 79 ft.
  Depth 3 to 5 ft, 6-inch shell/beam, 6 x 6-inch waterline tiles.
  Three entry treads, far shallow-corner bench, full deep-end bench.
  Rear feature: 4.5 / 8 / 4.5 ft tiers, +6 / +12 / +6 inches,
  3-ft-deep caps/platforms, centered 36-inch sheer-descent waterfall.
  Deck envelope 33 x 30 ft, 6 / 3 ft left/right pool margins, 3 ft behind pool.
  House wall to main pool edge 15 ft, to step-bay edge 11.5 ft.
  One drain, one skimmer, four returns, modeled nicheless light fitting.
  Bronze mansard enclosure, two doors and removable child barrier per specs.

INFERRED: floor transition, seat/tread heights, coping width, paver module/color,
exact feature centering, cage member sections/roof height, barrier/gate routing,
equipment shapes and pipe routes. These are VISUAL models, not engineering.
The specified 571 sf deck is not used to distort the dimensioned footprint;
quoted takeoffs and small access aprons may use different inclusion conventions.
No spa, heater, landscape beds or optional extra features are invented.

Coordinates are built in plan feet, then converted to meters. +Y is backyard.
The plan ALREADY specifies garage R: do not mirror the pool again.
If the original main foundation exists, its rear edge/top and object transform
anchor the new model. Otherwise use the known house coordinates as a fallback.
Deck paving continues beneath the rear lanai.
"""

import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix


# ------------------------------- user switches -------------------------------
BUILD_SCREEN_ENCLOSURE = True     # Keep the cage structure and door frames
BUILD_SCREEN_MESH = False         # No cage screen sheets; open structure for GLB export
BUILD_CHILD_BARRIER = False       # Child barrier omitted at user's request
BUILD_EQUIPMENT = True
BUILD_WATER = False  # Omit opaque water volume so basin, steps and benches stay visible.
BUILD_WATERFALL = True
POOL_LIGHT_POWER = 48.0          # Blender radiant watts, not fixture rating; 0 = off
POOL_LIGHT_RGB = (0.35, 0.82, 1.0)
BENCH_CENTER_Y = (15.0 + 27.0) / 2

COLLECTION_NAME = 'HONOR_POOL'
OWNER = 'honor_pool_generated'
FT = 0.3048
SEED = 395
DECK_W, DECK_D = 33.0, 30.0
WATER_Z = -0.45                   # feet below coping, estimated freeboard
SHALLOW_DEPTH, DEEP_DEPTH = 3.0, 5.0
SHELL_T = 0.5
COPING_W = 0.9
CAGE_EAVE, CAGE_RISE, CAGE_INSET = 9.85, 3.0, 3.0
BARRIER_H = 4.0                  # visual assumption, not a safety certification
# CCW outline, including the outward entry-step bay on the house side.
OUTLINE = [(6.0, 11.5), (13.0, 11.5), (13.0, 15.0),
           (30.0, 15.0), (30.0, 27.0), (6.0, 27.0)]
FEATURES = [(9.5, 14.0, 0.5), (14.0, 22.0, 1.0), (22.0, 26.5, 0.5)]


def polygon_area(poly):
    return sum(a[0] * b[1] - b[0] * a[1]
               for a, b in zip(poly, poly[1:] + poly[:1])) * 0.5


AREA = polygon_area(OUTLINE)
PERIMETER = sum(math.hypot(b[0] - a[0], b[1] - a[1])
                for a, b in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]))
assert abs(AREA - 312.5) < 1e-8
assert abs(PERIMETER - 79.0) < 1e-8


# ------------------------------ house: READ ONLY -----------------------------
def house_anchor():
    house = bpy.data.collections.get('HONOR_FH1')
    fallback = Matrix.Translation(((10.06 - DECK_W * FT) / 2, 17.04, 0.18))
    lanai_x = DECK_W - 4.98 / FT
    lanai_y = 8.0
    if house is None:
        return fallback, lanai_x, lanai_y
    if house.get('garage_side_from_street', 'right') != 'right':
        raise RuntimeError('This pool plan is for the right-hand-garage house.')
    foundation = next((o for o in house.all_objects
                       if o.type == 'MESH' and o.name.startswith('Main foundation')), None)
    if foundation is None:
        return fallback, lanai_x, lanai_y
    points = [v.co for v in foundation.data.vertices]
    x0, x1 = min(p.x for p in points), max(p.x for p in points)
    rear, top = max(p.y for p in points), max(p.z for p in points)
    origin = Vector(((x0 + x1 - DECK_W * FT) / 2, rear, top))
    anchor = foundation.matrix_world @ Matrix.Translation(origin)
    # Match the former slab edge for the screen enclosure.
    # Retain the 4.98 m lanai width measured from the right deck edge.
    return anchor, lanai_x, lanai_y


ANCHOR, LANAI_X, LANAI_Y = house_anchor()


# ------------------------ strictly isolated rerun cleanup ---------------------
def descendants(collection):
    result = [collection]
    for child in collection.children:
        result.extend(descendants(child))
    return result


old = bpy.data.collections.get(COLLECTION_NAME)
if old is not None:
    groups = descendants(old)
    if any(not c.get(OWNER) for c in groups) or any(not o.get(OWNER) for o in old.all_objects):
        raise RuntimeError('HONOR_POOL contains unowned data; rename that collection first.')
    for obj in list(old.all_objects):
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if isinstance(data, bpy.types.Mesh) and data.users == 0:
            bpy.data.meshes.remove(data)
        elif isinstance(data, bpy.types.Light) and data.users == 0 and data.get(OWNER):
            bpy.data.lights.remove(data)
    for group in reversed(groups):
        bpy.data.collections.remove(group)
for mat in list(bpy.data.materials):
    if mat.get(OWNER) and mat.users == 0:
        bpy.data.materials.remove(mat)

ROOT = bpy.data.collections.new(COLLECTION_NAME)
ROOT[OWNER] = True
ROOT['reference'] = 'User pool_specs.jpg / pool1.jpeg / pool2.jpeg; garage R'
ROOT['water_outline_sqft'] = AREA
ROOT['water_outline_perimeter_ft'] = PERIMETER
ROOT['dimensions_ft'] = '24 x 12 plus 7 x 3.5 step bay; depth 3 to 5'
ROOT['visual_model_only'] = 'Not a construction, electrical or barrier-compliance design'
bpy.context.scene.collection.children.link(ROOT)
GROUPS = {}
for name in ('Basin', 'Deck and coping', 'Water', 'Waterfall feature',
             'Screen enclosure', 'Child barrier', 'Equipment and fittings'):
    group = bpy.data.collections.new('Pool | ' + name)
    group[OWNER] = True
    ROOT.children.link(group)
    GROUPS[name] = group


# -------------------------------- materials ----------------------------------
# Always use lit Principled materials, including refractive water.
CONFIGURE_COLOR_MANAGEMENT = True

if CONFIGURE_COLOR_MANAGEMENT:
    scene = bpy.context.scene
    scene.display_settings.display_device = 'sRGB'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.view_settings.use_curve_mapping = False
    if hasattr(scene.view_settings, 'use_white_balance'):
        scene.view_settings.use_white_balance = False


def linear(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def color(rgb):
    return tuple(linear(v) for v in rgb) + (1.0,)


def material(name, rgb, roughness=0.6, noise=0.0, metallic=0.0):
    mat = bpy.data.materials.new('Pool | ' + name)
    mat[OWNER] = True
    mat.use_nodes = True
    mat.diffuse_color = color(rgb)
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color(rgb)
    if name == 'Aqua Blue pebble finish':
        link = mat.node_tree.links.new

        def node(kind, x, y):
            n = mat.node_tree.nodes.new('ShaderNode' + kind)
            n.location = (x, y)
            return n

        coords = node('TexCoord', -1450, 100)
        stones = node('TexVoronoi', -1240, 100)
        stones.inputs['Scale'].default_value = 175.0  # roughly 6 mm spacing
        link(coords.outputs['Object'], stones.inputs['Vector'])
        channel = node('SeparateXYZ', -1020, 300)
        link(stones.outputs['Color'], channel.inputs[0])
        palette = node('ValToRGB', -820, 350)
        ramp = palette.color_ramp
        ramp.interpolation = 'CONSTANT'
        ramp.elements.remove(ramp.elements[1])
        for pos, rgb in [(0.0, (0.05, 0.13, 0.17)), (0.07, (0.02, 0.39, 0.58)),
                         (0.25, (0.24, 0.62, 0.70)), (0.51, (0.48, 0.69, 0.71)),
                         (0.74, (0.76, 0.86, 0.83)), (0.95, (0.73, 0.57, 0.33))]:
            stop = ramp.elements.new(pos) if pos else ramp.elements[0]
            stop.color = color(rgb)
        link(channel.outputs['X'], palette.inputs[0])
        mask = node('ValToRGB', -820, 20)
        mask.color_ramp.elements[0].position = 0.47
        mask.color_ramp.elements[1].position = 0.55
        link(stones.outputs['Distance'], mask.inputs[0])
        mix = node('MixRGB', -470, 280)
        link(mask.outputs[0], mix.inputs[0])
        link(palette.outputs[0], mix.inputs[1])
        mix.inputs[2].default_value = color((0.56, 0.81, 0.85))
        link(mix.outputs[0], bsdf.inputs['Base Color'])
        bump = node('Bump', -470, -60)
        bump.invert = True
        bump.inputs['Strength'].default_value = 0.32
        bump.inputs['Distance'].default_value = 0.00035
        link(mask.outputs[0], bump.inputs['Height'])
        link(bump.outputs[0], bsdf.inputs['Normal'])
        bsdf.inputs['Roughness'].default_value = 0.48
    return mat


M = {
    'pebble': material('Aqua Blue pebble finish', (0.43, 0.74, 0.80)),
    'concrete': material('structural concrete', (0.57, 0.57, 0.53), 0.9, 0.002),
    'grout': material('blue gray tile grout', (0.29, 0.39, 0.43), 0.75),
    'joint': material('warm gray paver joints', (0.57, 0.55, 0.51), 0.9),
    'coping': material('light ivory limestone-style coping', (0.89, 0.875, 0.835), 0.65, 0.0007),
    'bronze': material('dark bronze coated aluminum', (0.20, 0.175, 0.15), 0.42, metallic=0.35),
    'black': material('dark openings and rubber', (0.075, 0.085, 0.09), 0.7),
    'pvc': material('ivory fittings and PVC', (0.83, 0.85, 0.83), 0.4),
    'steel': material('stainless fitting rims', (0.67, 0.70, 0.71), 0.24, metallic=0.8),
    'lens': material('pool fixture lens', (0.50, 0.70, 0.76), 0.15),
    'equipment': material('graphite pool equipment', (0.29, 0.31, 0.31), 0.56),
    'filter': material('cartridge filter housing', (0.69, 0.68, 0.60), 0.55),
    'foam': material('subtle waterfall aeration', (0.81, 0.93, 0.95), 0.33),
}


def glacier(i, shade):
    mat = material('Glacier | Mega Olde Towne %02d' % i, (shade, shade, shade - 0.01))
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.84
    coord = nodes.new('ShaderNodeTexCoord')
    coord.location = (-1150, 0)

    def noise(scale, detail, y):
        n = nodes.new('ShaderNodeTexNoise')
        n.location = (-920, y)
        n.noise_dimensions = '4D'
        n.inputs['W'].default_value = i * 5.17
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = 0.64
        links.new(coord.outputs['Object'], n.inputs['Vector'])
        return n.outputs['Fac']

    def ramp(source, low, high, y):
        r = nodes.new('ShaderNodeValToRGB')
        r.location = (-650, y)
        links.new(source, r.inputs[0])
        for e, (pos, rgb) in zip(r.color_ramp.elements, (low, high)):
            e.position, e.color = pos, color(rgb)
        return r.outputs[0]

    cloud = noise(5.3, 5, 450)
    grit = noise(265, 2, 0)
    base = ramp(cloud, (0.34, (shade - 0.145, shade - 0.14, shade - 0.13)),
                (0.66, (shade + 0.16, shade + 0.15, shade + 0.13)), 450)
    aggregate = ramp(grit, (0.30, (0.40,) * 3), (0.70, (0.97,) * 3), 0)
    mix = nodes.new('ShaderNodeMixRGB')
    mix.location = (-315, 425)
    mix.blend_type = 'OVERLAY'
    mix.inputs[0].default_value = 0.87
    links.new(base, mix.inputs[1])
    links.new(aggregate, mix.inputs[2])
    links.new(mix.outputs[0], bsdf.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.location = (-305, -80)
    bump.inputs['Strength'].default_value = 0.46
    bump.inputs['Distance'].default_value = 0.0014
    links.new(grit, bump.inputs['Height'])
    links.new(bump.outputs[0], bsdf.inputs['Normal'])
    return mat


PAVERS = [glacier(i, shade) for i, shade in enumerate((0.47, 0.51, 0.54, 0.56, 0.59, 0.62, 0.66))]
TILES = [material('blue waterline ceramic %02d' % i, (0.16 * f, 0.30 * f, 0.405 * f), 0.28, 0.00025)
         for i, f in enumerate((0.85, 0.94, 1.0, 1.06, 1.13))]


def water_material(name, volume=False):
    mat = material(name, (0.94, 0.985, 1.0), 0.10)
    # Solid water tint only: no refraction, bump or volume shader.
    return mat


M['water'] = water_material('clear blue pool water - closed refractive volume', True)
M['sheet'] = water_material('clear falling water sheet')


def screen_material():
    mat = material('fine dark insect/barrier screen - procedural open weave', (0.16, 0.15, 0.14), 0.8)
    # Flat opaque screen color. Screen geometry remains disabled by default.
    return mat


M['screen'] = screen_material()


# ---------------------------- direct mesh utilities ---------------------------
class Geo:
    def __init__(self):
        self.v, self.f, self.mi = [], [], []

    def face(self, points, index=0):
        start = len(self.v)
        self.v.extend(tuple(p) for p in points)
        self.f.append(tuple(range(start, start + len(points))))
        self.mi.append(index)

    def prism(self, ring, offset, index=0):
        start, count = len(self.v), len(ring)
        ring = [Vector(p) for p in ring]
        off = Vector(offset)
        self.v.extend(tuple(p) for p in ring + [p + off for p in ring])
        self.f.extend([tuple(start + i for i in reversed(range(count))),
                       tuple(start + count + i for i in range(count))])
        self.mi.extend([index, index])
        for i in range(count):
            j = (i + 1) % count
            self.f.append((start + i, start + j, start + count + j, start + count + i))
            self.mi.append(index)

    def loft(self, first, second, index=0):
        # Connected end rings let normal correction identify a solid's outside.
        count, start = len(first), len(self.v)
        assert count == len(second)
        self.v.extend(tuple(p) for p in list(first) + list(second))
        self.f.extend([tuple(start + i for i in reversed(range(count))),
                       tuple(start + count + i for i in range(count))])
        self.mi.extend([index, index])
        for i in range(count):
            j = (i + 1) % count
            self.f.append((start + i, start + j, start + count + j, start + count + i))
            self.mi.append(index)

    def box(self, x0, y0, z0, x1, y1, z1, index=0):
        if min(x1 - x0, y1 - y0, z1 - z0) <= 1e-7:
            return
        self.prism([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)],
                   (0, 0, z1 - z0), index)

    def finish(self, name, materials, group, bevel=0.0, uv=False, smooth=False):
        # Omit only cage screen sheets, not bronze framing or door kick plates.
        # This covers wall, door, lanai-flank and roof mesh panels.
        if group == 'Screen enclosure' and materials is M['screen'] and not BUILD_SCREEN_MESH:
            return None
        if not self.f:
            return None
        if not isinstance(materials, (list, tuple)):
            materials = [materials]
        mesh = bpy.data.meshes.new('Pool | ' + name)
        mesh.from_pydata([(x * FT, y * FT, z * FT) for x, y, z in self.v], [], self.f)
        for mat in materials:
            mesh.materials.append(mat)
        for poly, index in zip(mesh.polygons, self.mi):
            poly.material_index = index
        mesh.update()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        if uv:
            layer = mesh.uv_layers.new(name='Screen meters')
            for poly in mesh.polygons:
                vertices = [mesh.vertices[i].co for i in poly.vertices]
                origin = vertices[0]
                u = (vertices[1] - origin).normalized()
                v = poly.normal.cross(u).normalized()
                for loop_index in poly.loop_indices:
                    point = mesh.vertices[mesh.loops[loop_index].vertex_index].co - origin
                    layer.data[loop_index].uv = (point.dot(u), point.dot(v))
        if smooth:
            for poly in mesh.polygons:
                poly.use_smooth = True
        obj = bpy.data.objects.new('Pool | ' + name, mesh)
        obj[OWNER] = True
        obj.matrix_world = ANCHOR.copy()
        GROUPS[group].objects.link(obj)
        if bevel:
            modifier = obj.modifiers.new('soft manufactured edges', 'BEVEL')
            modifier.width = bevel * FT
            modifier.segments = 2
        return obj


def box(name, lo, hi, mat, group='Equipment and fittings', bevel=0.0):
    geo = Geo()
    geo.box(*lo, *hi)
    return geo.finish(name, mat, group, bevel)


def bar(geo, a, b, width, depth=None):
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    up = Vector((0, 0, 1))
    u = up - axis * axis.dot(up)
    if u.length < 1e-6:
        u = Vector((1, 0, 0))
    u.normalize()
    v = axis.cross(u).normalized()
    u *= width / 2
    v *= (depth if depth is not None else width) / 2
    geo.prism([a - u - v, a + u - v, a + u + v, a - u + v], b - a)


def cylinder(geo, a, b, radius, segments=24, index=0):
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    u = axis.cross(ref).normalized()
    v = axis.cross(u).normalized()
    ring = [a + radius * (u * math.cos(i * 2 * math.pi / segments) +
                         v * math.sin(i * 2 * math.pi / segments)) for i in range(segments)]
    geo.prism(ring, b - a, index)


def offset_polygon(poly, distance):
    # Mitered offset of a CCW orthogonal polygon, also valid at its concave corner.
    result = []
    for i, p in enumerate(poly):
        prev, nxt = poly[i - 1], poly[(i + 1) % len(poly)]
        d0 = Vector((p[0] - prev[0], p[1] - prev[1])).normalized()
        d1 = Vector((nxt[0] - p[0], nxt[1] - p[1])).normalized()
        n0, n1 = Vector((d0.y, -d0.x)), Vector((d1.y, -d1.x))
        bisector = n0 + n1
        scale = distance / bisector.dot(n0)
        result.append(tuple(Vector(p) + bisector * scale))
    return result


def floor_z(x):
    t = max(0.0, min(1.0, (x - 13.0) / 14.0))
    return WATER_Z - (SHALLOW_DEPTH + (DEEP_DEPTH - SHALLOW_DEPTH) * t)


def subtract_rect(rect, hole):
    x0, y0, x1, y1 = rect
    a, b, c, d = hole
    a, b, c, d = max(x0, a), max(y0, b), min(x1, c), min(y1, d)
    if a >= c or b >= d:
        return [rect]
    candidates = [(x0, y0, a, y1), (c, y0, x1, y1),
                  (a, y0, c, b), (a, d, c, y1)]
    return [r for r in candidates if r[2] - r[0] > 1e-6 and r[3] - r[1] > 1e-6]


# ------------------------- basin / slope / benches ----------------------------
outer = offset_polygon(OUTLINE, SHELL_T)
geo = Geo()
for x0, x1, y0, y1 in ((6, 13, 15, 27), (13, 27, 15, 27),
                       (27, 30, 15, 27), (6, 13, 11.5, 15)):
    geo.prism([(x0, y0, floor_z(x0)), (x1, y0, floor_z(x1)),
               (x1, y1, floor_z(x1)), (x0, y1, floor_z(x0))], (0, 0, -SHELL_T))
geo.finish('continuous sloping pebble floor - 3 to 5 feet', M['pebble'], 'Basin')
geo = Geo()
for i, a in enumerate(OUTLINE):
    b, oa, ob = OUTLINE[(i + 1) % len(OUTLINE)], outer[i], outer[(i + 1) % len(outer)]
    ring = [(a[0], a[1], -0.17), (b[0], b[1], -0.17),
            (ob[0], ob[1], -0.17), (oa[0], oa[1], -0.17)]
    bottom = [(p[0], p[1], floor_z(p[0]) - SHELL_T) for p in ring]
    geo.loft(bottom, ring)
geo.finish('six inch perimeter shell', M['pebble'], 'Basin')

# Entry treads occupy only the 7 x 3.5 ft projecting bay.
for i, (ya, yb, top) in enumerate(((11.5, 13.0, -0.85),
                                  (13.0, 14.0, -1.70), (14.0, 15.0, -2.55))):
    box('entry tread %d - 7 ft wide' % (i + 1), (6, ya, floor_z(6)),
        (13, yb, top), M['pebble'], 'Basin', 0.018)
    box('blue step nosing %d' % (i + 1), (6.025, yb - 0.08, top + 0.003),
        (12.975, yb - 0.01, top + 0.012), TILES[2], 'Basin')
seat_z = WATER_Z - 1.45
box('full width deep end bench', (28.5, 15, floor_z(30)), (30, 27, seat_z),
    M['pebble'], 'Basin', 0.025)
geo = Geo()
geo.prism([(6, 24, seat_z), (9, 27, seat_z), (6, 27, seat_z)],
          (0, 0, floor_z(6) - seat_z))
geo.finish('triangular shallow corner bench', M['pebble'], 'Basin', 0.018)


def lapis_glaze():
    # NPT Gneiss Lapis Blue: directional dark seams under a mottled glossy glaze.
    mat = material('Gneiss | Lapis Blue waterline', (0.21, 0.30, 0.46))
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.29
    bsdf.inputs['Coat Weight'].default_value = 0.24
    bsdf.inputs['Coat Roughness'].default_value = 0.19
    uv = nodes.new('ShaderNodeTexCoord')
    uv.location = (-1450, 200)

    def mineral(stretch, scale, distortion, y):
        mapping = nodes.new('ShaderNodeVectorMath')
        mapping.operation = 'MULTIPLY'
        mapping.location = (-1230, y)
        mapping.inputs[1].default_value = (1, stretch, 1)
        links.new(uv.outputs['UV'], mapping.inputs[0])
        tex = nodes.new('ShaderNodeTexNoise')
        tex.location = (-1020, y)
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = 6
        tex.inputs['Roughness'].default_value = 0.66
        tex.inputs['Distortion'].default_value = distortion
        links.new(mapping.outputs[0], tex.inputs['Vector'])
        return tex.outputs['Fac']

    def palette(source, stops, y):
        r = nodes.new('ShaderNodeValToRGB')
        r.location = (-760, y)
        links.new(source, r.inputs[0])
        elements = r.color_ramp.elements
        elements.remove(elements[1])
        for i, (pos, rgb) in enumerate(stops):
            e = elements.new(pos) if i else elements[0]
            e.position = pos
            e.color = color(tuple(v / 255 for v in rgb))
        return r.outputs[0]

    veins = mineral(6.5, 1.15, 0.32, 500)
    flecks = mineral(1.25, 15.0, 0.70, 0)
    matrix = palette(flecks, [(0.28, (31, 46, 76)), (0.46, (57, 80, 122)),
                              (0.57, (77, 104, 151)), (0.68, (131, 156, 196))], 0)
    bands = palette(veins, [(0.30, (255, 255, 255)), (0.49, (233, 237, 245)),
                            (0.57, (200, 210, 227)), (0.605, (128, 143, 158)),
                            (0.67, (105, 121, 140))], 500)
    blend = nodes.new('ShaderNodeMixRGB')
    blend.location = (-410, 380)
    blend.blend_type = 'MULTIPLY'
    blend.inputs[0].default_value = 1.0
    links.new(matrix, blend.inputs[1])
    links.new(bands, blend.inputs[2])
    links.new(blend.outputs[0], bsdf.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.location = (-400, -100)
    bump.inputs['Strength'].default_value = 0.18
    bump.inputs['Distance'].default_value = 0.00025
    links.new(flecks, bump.inputs['Height'])
    links.new(bump.outputs[0], bsdf.inputs['Normal'])
    return mat


LAPIS = lapis_glaze()


def tile_strip(name, a, b, low, high, group='Basin'):
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    axis = (b - a).normalized()
    inside = Vector((-axis.y, axis.x, 0))
    length = (b - a).length
    g = Geo()
    rng = random.Random(SEED + sum(map(ord, name)))
    # Fit one or two nominal six-inch courses without a sliver below the cap.
    course_height = (high - low) / max(1, round((high - low) / 0.5))
    u = 0.0
    while u < length - 1e-6:
        end = min(u + 0.5, length)
        z = low
        while z < high - 1e-6:
            top = min(z + course_height, high)
            p = a + axis * (u + 0.005) + inside * 0.012
            q = a + axis * (end - 0.005) + inside * 0.012
            if end - u > 0.01 and top - z > 0.01:
                g.prism([(p.x, p.y, z + 0.005), (q.x, q.y, z + 0.005),
                         (q.x, q.y, top - 0.005), (p.x, p.y, top - 0.005)],
                        -inside * 0.018)
            z = top
        u = end
    obj = g.finish(name, LAPIS, group, bevel=0.0035)
    mesh = obj.data
    uv = mesh.uv_layers.new(name='Lapis grain')
    # Project in wall-local feet so the veins wrap the eased edges. Sample a
    # different patch of stone on each tile, with occasional quarter turns.
    patches = {}
    for poly in mesh.polygons:
        # Give each waterfall course its own pattern, including the upper spillway row.
        column = math.floor((poly.center / FT - a).dot(axis) * 2)
        row = math.floor((poly.center.z / FT - low) / course_height)
        tile = (column, row)
        if tile not in patches:
            angle = rng.uniform(0.45, 0.83) + rng.choice((0, 0, 0, math.pi / 2))
            patches[tile] = (math.cos(angle), math.sin(angle), rng.random() * 40, rng.random() * 40)
        c, s, du, dv = patches[tile]
        for loop in poly.loop_indices:
            p = mesh.vertices[mesh.loops[loop].vertex_index].co / FT - a
            x, z = p.dot(axis) * 2 - column, (p.z - low) / course_height - row
            uv.data[loop].uv = (du + c * x - s * z, dv + s * x + c * z)
    return obj


for i, a in enumerate(OUTLINE):
    b = OUTLINE[(i + 1) % len(OUTLINE)]
    tile_strip('six inch waterline tiles %d' % (i + 1), a, b, -0.67, -0.17)


# -------------------- continuous segmented bullnose coping --------------------
# Profile distances measured outward from water outline; rounded inner nose.
profile = [(-0.055, -0.10), (-0.045, -0.055), (-0.020, -0.025),
           (0.020, -0.006), (0.055, 0.0), (COPING_W, 0.0),
           (COPING_W, -0.17), (0.01, -0.17), (-0.035, -0.145)]
rings = [offset_polygon(OUTLINE, d) for d, z in profile]
trim_rng = random.Random(SEED + 72)


def trim_tone():
    return trim_rng.choices(range(len(PAVERS)), (1, 2, 3, 3, 3, 2, 1))[0]

geo = Geo()
for i, a in enumerate(OUTLINE):
    j = (i + 1) % len(OUTLINE)
    b = OUTLINE[j]
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    # Stop the rear coping at square cuts against the raised tiers. Preserve
    # the original miter at each pool corner, not at the feature ends.
    if a[1] == b[1] == 27.0:
        for corner, stop in ((i, FEATURES[-1][1]), (j, FEATURES[0][0])):
            start = [(ring[corner][0], ring[corner][1], z)
                     for ring, (_, z) in zip(rings, profile)]
            count = max(1, round(abs(OUTLINE[corner][0] - stop) / 0.75))
            for k in range(count):
                ends = []
                for t in ((k + 0.005) / count, (k + 0.995) / count):
                    ends.append([(x + (stop - x) * t, y, z) for x, y, z in start])
                geo.loft(*ends, index=trim_tone())
        continue
    # Square intermediate cuts; only the corner units receive a miter.
    axis = Vector(b) - Vector(a)
    axis.normalize()
    left = max((Vector(r[i]) - Vector(a)).dot(axis) for r in rings)
    right = min((Vector(r[j]) - Vector(a)).dot(axis) for r in rings)
    count = max(1, round((right - left) / 0.75))
    for k in range(count):
        ends = []
        for cut, gap in ((k, 0.004), (k + 1, -0.004)):
            section = []
            for ring, (_, z) in zip(rings, profile):
                point = Vector(ring[i if cut == 0 else j])
                if 0 < cut < count:
                    u = left + (right - left) * cut / count
                    point += axis * (u - (point - Vector(a)).dot(axis))
                section.append((*(point + axis * gap), z))
            ends.append(section)
        geo.loft(ends[0], ends[1], trim_tone())
geo.finish('Glacier | mitered single bullnose coping stones', PAVERS, 'Deck and coping', 0.006)


# ------------------------------- paver terrace --------------------------------
# Rectangular subtraction creates the stepped hole without boolean modifiers.
# Continue the deck bed and paving beneath the rear lanai.
HOLES = [(6 - COPING_W, 15 - COPING_W, 30 + COPING_W, 27 + COPING_W),
         (6 - COPING_W, 11.5 - COPING_W, 13 + COPING_W, 15)]
HOLES += [(a, 27, b, 30) for a, b, height in FEATURES]


def deck_regions(rect):
    parts = [rect]
    for hole in HOLES:
        parts = [piece for r in parts for piece in subtract_rect(r, hole)]
    return parts


geo = Geo()
for x0, y0, x1, y1 in deck_regions((0, 0, DECK_W, DECK_D)):
    geo.box(x0, y0, -1.0, x1, y1, -0.203)
geo.finish('deck bed with open basin and feature cutouts', M['joint'], 'Deck and coping')

# Tremron PV21330: 9 inch courses, shuffled 6/9/12 inch lengths, 60 mm thick.
# Alternate the starter cuts to break up aligned cross joints.
geo, sand = Geo(), Geo()
rng = random.Random(SEED)
for row in range(math.ceil(DECK_W / 0.75) + 1):
    x = row * 0.75 - 0.45
    y = -rng.choice((0.125, 0.375)) if row % 2 else 0.0
    lengths = []
    while y < DECK_D:
        if not lengths:
            lengths = [0.5, 0.75, 1.0] * 2
            rng.shuffle(lengths)
        end = y + lengths.pop()
        rect = (max(0, x), max(0, y), min(DECK_W, x + 0.75), min(DECK_D, end))
        tone = rng.choices(range(len(PAVERS)), (1, 2, 3, 3, 3, 2, 1))[0]
        top = rng.uniform(-0.008, -0.004)
        for x0, y0, x1, y1 in deck_regions(rect):
            if min(x1 - x0, y1 - y0) < 0.02:
                continue
            gap = rng.uniform(0.004, 0.006)
            geo.box(x0 + gap, y0 + gap, -0.203, x1 - gap, y1 - gap, top, tone)
            # Recess joint fill below the eased shoulders, leaving solid sides exposed.
            for a, b in ((x0, x0 + gap), (x1 - gap, x1)):
                sand.box(a, y0, -0.203, b, y1, -0.029)
            for a, b in ((y0, y0 + gap), (y1 - gap, y1)):
                sand.box(x0 + gap, a, -0.203, x1 - gap, b, -0.029)
        y = end
sand.finish('recessed joint sand', M['joint'], 'Deck and coping')
paving = geo.finish('Mega Olde Towne | Glacier', PAVERS, 'Deck and coping', 0.019)
paving.modifiers[0].segments = 4
# Small access landings at the two enclosure doors, as indicated by plan tabs.
for side, x0, x1, y0 in (('left', -3, 0, 0.8), ('right', 33, 36, 8.8)):
    box(side + ' screen door landing', (x0, y0, -1.0), (x1, y0 + 4, -0.01),
        M['coping'], 'Deck and coping', 0.025)


# ---------------------- raised blue waterfall feature -------------------------
for index, (a, b, height) in enumerate(FEATURES):
    # The waterfall cutout omits the deck bed; continue its footing below grade.
    box('waterfall footing %d' % index, (a, 27.08, -1.0), (b, 30, -0.18),
        M['concrete'], 'Waterfall feature')
    box('raised feature tier %d' % (index + 1), (a, 27.08, -0.18), (b, 30, height - 0.13),
        M['concrete'], 'Waterfall feature')
    # Recess the footing behind the basin wall; back the raised tiles only
    # above the existing waterline course, never coplanar with the lining.
    box('feature tile backing %d' % index, (a, 27.002, -.169),
        (b, 27.08, height-.13), M['concrete'], 'Waterfall feature')
    # Expose concrete at the rear; tile only the pool face and returns.
    tile_strip('feature front ceramic %d' % index, (b, 27), (a, 27),
               -0.17, height - 0.13, 'Waterfall feature')

    tile_strip('feature left ceramic %d' % index, (a, 27), (a, 30),
               -0.17, height - 0.13, 'Waterfall feature')
    tile_strip('feature right ceramic %d' % index, (b, 30), (b, 27),
               -0.17, height - 0.13, 'Waterfall feature')
    g = Geo()
    # Four 9-inch courses. Retain the original front and rear cap overhangs.
    limits = (26.94, 27.75, 28.5, 29.25, 30.045)
    for ya, yb in zip(limits, limits[1:]):
        lengths = [6, 9, 12] * 2 if b - a == 4.5 else [6, 9, 12] * 3 + [6, 9]
        trim_rng.shuffle(lengths)
        x = a
        for inches in lengths:
            end = x + inches / 12
            g.box(x + 0.005, ya + 0.005, height - 0.13,
                  end - 0.005, yb - 0.005, height, trim_tone())
            x = end
        assert abs(x - b) < 1e-6
    cap = g.finish('Glacier | waterfall cap at +%d inches' % round(height * 12),
                   PAVERS, 'Waterfall feature', 0.019)
    cap.modifiers[0].segments = 4
box('36 inch sheer descent dark outlet', (16.5, 26.975, 0.72), (19.5, 27.035, 0.79),
    M['black'], 'Waterfall feature')
box('36 inch spillway lip', (16.5, 26.90, 0.715), (19.5, 27.04, 0.733),
    M['steel'], 'Waterfall feature')


# ----------------------- fittings and bench lighting -------------------------
for i, (x, y, nx, ny) in enumerate(((17, 15, 0, 1), (26, 15, 0, 1),
                                   (10, 27, 0, -1), (26, 27, 0, -1))):
    z = WATER_Z - 1.2
    g = Geo()
    cylinder(g, (x, y, z), (x + nx * 0.065, y + ny * 0.065, z), 0.10)
    g.finish('return fitting %d of 4' % (i + 1), M['pvc'], 'Equipment and fittings')
    g = Geo()
    cylinder(g, (x + nx * 0.066, y + ny * 0.066, z),
             (x + nx * 0.076, y + ny * 0.076, z), 0.038)
    g.finish('return nozzle %d' % (i + 1), M['black'], 'Equipment and fittings')
# Plan symbol sits on the bench front. Mounting height is inferred.
light_z = seat_z - 0.9
g = Geo()
cylinder(g, (28.5, BENCH_CENTER_Y, light_z), (28.44, BENCH_CENTER_Y, light_z), 0.105)
g.finish('24W nicheless fixture rim', M['steel'], 'Equipment and fittings')
g = Geo()
cylinder(g, (28.44, BENCH_CENTER_Y, light_z), (28.432, BENCH_CENTER_Y, light_z), 0.082)
g.finish('nicheless color light lens', M['lens'], 'Equipment and fittings')
if POOL_LIGHT_POWER > 0:
    lens_shader = M['lens'].node_tree.nodes['Principled BSDF']
    lens_shader.inputs['Emission Color'].default_value = (*POOL_LIGHT_RGB, 1.0)
    lens_shader.inputs['Emission Strength'].default_value = 0.65 * POOL_LIGHT_POWER
    # Start just clear of the lens, aimed down the pool toward the shallow floor.
    lamp = bpy.data.lights.new('Pool | bench wash', 'SPOT')
    lamp[OWNER] = True
    lamp.energy = POOL_LIGHT_POWER
    lamp.color = POOL_LIGHT_RGB
    lamp.spot_size = math.radians(132)
    lamp.spot_blend = 0.86
    lamp.shadow_soft_size = 0.021
    fixture = bpy.data.objects.new(lamp.name, lamp)
    fixture[OWNER] = True
    GROUPS['Equipment and fittings'].objects.link(fixture)
    origin = Vector((28.35, BENCH_CENTER_Y, light_z))
    aim = Vector((12, BENCH_CENTER_Y, floor_z(12))) - origin
    fixture.matrix_world = ANCHOR @ Matrix.Translation(origin * FT) @ aim.to_track_quat('-Z', 'Y').to_matrix().to_4x4()

# One main drain, following the sloped floor rather than floating above it.
g = Geo()
# Approximate the rectangular symbol; the actual cover is not specified.
x0, size, drain_length = 24.45, 0.75, 3.0
y0 = BENCH_CENTER_Y - drain_length / 2
g.prism([(x0, y0, floor_z(x0) + 0.035), (x0 + size, y0, floor_z(x0 + size) + 0.035),
         (x0 + size, y0 + drain_length, floor_z(x0 + size) + 0.035),
         (x0, y0 + drain_length, floor_z(x0) + 0.035)], (0, 0, -0.025))
g.finish('single main drain cover', M['pvc'], 'Equipment and fittings')
g = Geo()
for i in range(8):
    y = y0 + (i + 0.5) * drain_length / 8 - 0.011
    g.face([(x0 + 0.06, y, floor_z(x0 + 0.06) + 0.038),
            (x0 + size - 0.06, y, floor_z(x0 + size - 0.06) + 0.038),
            (x0 + size - 0.06, y + 0.022, floor_z(x0 + size - 0.06) + 0.038),
            (x0 + 0.06, y + 0.022, floor_z(x0 + 0.06) + 0.038)])
g.finish('drain cover slots', M['black'], 'Equipment and fittings')
box('skimmer dark throat', (23.5, 15.014, -0.60), (24.5, 15.03, -0.23), M['black'])
box('skimmer lower weir', (23.54, 15.031, -0.60), (24.46, 15.055, -0.48), M['pvc'])
box('skimmer deck access lid', (23.64, 13.92, -0.005), (24.36, 14.62, 0.008), M['coping'], bevel=0.015)

# 43 linear feet of deck channel; exact routing is an appearance assumption.
DRAIN_PATH = [(0.4, 0.2), (0.4, 10.2), (32.6, 10.2), (32.6, 11.0)]
assert abs(sum(math.dist(a, b) for a, b in zip(DRAIN_PATH[:-1], DRAIN_PATH[1:])) - 43) < 1e-6
g, slots = Geo(), Geo()
for a, b in zip(DRAIN_PATH[:-1], DRAIN_PATH[1:]):
    bar(g, (*a, -0.025), (*b, -0.025), 0.08, 0.20)
    av, bv = Vector(a), Vector(b)
    axis = (bv - av).normalized()
    normal = Vector((-axis.y, axis.x))
    count = max(1, int((bv - av).length / 0.10))
    for i in range(count):
        p = av + (bv - av) * (i + 0.5) / count
        ends = (p - normal * 0.07, p + normal * 0.07)
        bar(slots, (*ends[0], 0.018), (*ends[1], 0.018), 0.008, 0.023)
g.finish('43 ft deck drainage grate', M['pvc'], 'Deck and coping')
slots.finish('deck drainage grate slots', M['black'], 'Deck and coping')


# ---------------------- closed, gently rippled water --------------------------
def ripple_z(x, y):
    z = WATER_Z + 0.004 * math.sin(x * 3.2 + y * 1.9) + 0.003 * math.cos(y * 4.5 - x)
    if BUILD_WATER and BUILD_WATERFALL:
        r = math.hypot(x - 18, (y - 26.42) * 1.25)
        z += 0.014 * math.sin(r * 15) * math.exp(-r * 1.4)
    return z


def closed_grid_volume():
    g = Geo()
    keys = {}
    def vertex(x, y):
        key = (round(x, 6), round(y, 6))
        if key not in keys:
            keys[key] = len(g.v)
            g.v.append((x, y, ripple_z(x, y)))
        return keys[key]
    for x0, x1, y0, y1 in ((6, 30, 15, 27), (6, 13, 11.5, 15)):
        nx, ny = round((x1 - x0) * 4), round((y1 - y0) * 4)
        for j in range(ny):
            for i in range(nx):
                x, y = x0 + i * 0.25, y0 + j * 0.25
                g.f.append((vertex(x, y), vertex(x + 0.25, y),
                            vertex(x + 0.25, y + 0.25), vertex(x, y + 0.25)))
    top_faces = list(g.f)
    n = len(g.v)
    g.v.extend((x, y, floor_z(x) + 0.012) for x, y, z in list(g.v))
    edges = {}
    for face in top_faces:
        for a, b in zip(face, face[1:] + face[:1]):
            key = tuple(sorted((a, b)))
            if key in edges:
                edges[key] = None
            else:
                edges[key] = (a, b)
        g.f.append(tuple(i + n for i in reversed(face)))
    for edge in edges.values():
        if edge is not None:
            a, b = edge
            g.f.append((b, a, a + n, b + n))
    g.mi = [0] * len(g.f)
    return g.finish('continuous water volume with entry bay and local ripples', M['water'], 'Water', smooth=True)


if BUILD_WATER:
    closed_grid_volume()

if BUILD_WATER and BUILD_WATERFALL:
    g = Geo()
    nx, ny = 28, 24
    for j in range(ny + 1):
        t = j / ny
        for i in range(nx + 1):
            u = i / nx
            x = 18 + (u - 0.5) * (3.0 - 0.16 * t)
            y = 26.90 - 0.49 * t + 0.008 * math.sin(u * 36) * t
            z = 0.735 - (0.735 - WATER_Z) * t * t
            g.v.append((x, y, z))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            g.f.append((a, a + 1, a + nx + 2, a + nx + 1))
    faces = list(g.f)
    n = len(g.v)
    g.v.extend((x, y + 0.012, z) for x, y, z in list(g.v))
    edges = {}
    for face in faces:
        for a, b in zip(face, face[1:] + face[:1]):
            key = tuple(sorted((a, b)))
            edges[key] = None if key in edges else (a, b)
        g.f.append(tuple(i + n for i in reversed(face)))
    for edge in edges.values():
        if edge is not None:
            a, b = edge
            g.f.append((b, a, a + n, b + n))
    g.mi = [0] * len(g.f)
    g.finish('36 inch static sheer descent water sheet', M['sheet'], 'Water', smooth=True)
    # Small restrained impact flecks, not an opaque painted splash disk.
    g = Geo()
    rng = random.Random(SEED + 1)
    for i in range(45):
        x = 16.63 + rng.random() * 2.74
        y = 26.30 + rng.random() * 0.20
        length = rng.uniform(0.025, 0.075)
        cylinder(g, (x, y, WATER_Z + 0.018), (x + length, y + 0.025, WATER_Z + 0.022), 0.009, 8)
    g.finish('fine waterfall impact aeration', M['foam'], 'Water')


# ------------------------- bronze mansard screen cage -------------------------
def screen_quad(geo, points):
    geo.face(points)


def divisions(start, end, count):
    return [start + (end - start) * k / count for k in range(count + 1)]


def screened_wall(name, a, b, stations, door=None, tiers=()):
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    # Main posts carry rafters. Door jambs stop at the header; changes in
    # cap height need only a short return below the uninterrupted chair rail.
    def base(u):
        return next((h for x0, x1, h in tiers if x0 < u < x1), 0.0)
    frame, mesh = Geo(), Geo()
    def p(u, z):
        q = a + axis * u
        return (q.x, q.y, z)
    for u in stations:
        if name != 'rear wall' and u == stations[-1]:
            continue  # shared corner post belongs to rear wall
        bar(frame, p(u, base(u)), p(u, CAGE_EAVE), 0.14, 0.14)
    for u0, u1 in zip(stations, stations[1:]):
        has_door = door and u0 <= door[0] and door[1] <= u1 + 1e-6
        header = 7.0 if has_door else 3.2
        screen_quad(mesh, [p(u0, header), p(u1, header), p(u1, CAGE_EAVE), p(u0, CAGE_EAVE)])
        if has_door:
            bar(frame, p(u0, header), p(u1, header), 0.11, 0.11)
            for u in door:
                if u0 + 0.01 < u < u1 - 0.01:
                    bar(frame, p(u, 0), p(u, header), 0.11, 0.11)
        spans = [(u0, door[0]), (door[1], u1)] if has_door else [(u0, u1)]
        for lo, hi in spans:
            if hi - lo < 0.01:
                continue
            bar(frame, p(lo, 3.2), p(hi, 3.2), 0.085, 0.085)
            if has_door:
                screen_quad(mesh, [p(lo, 3.2), p(hi, 3.2), p(hi, header), p(lo, header)])
            steps = sorted({v for x, y, h in tiers for v in (x, y) if lo < v < hi})
            for u in steps:
                low, high = base(u - 0.01), base(u + 0.01)
                post = u + (0.043 if low > high else -0.043)
                bar(frame, p(post, min(low, high)), p(post, max(low, high) + 0.085), 0.085, 0.085)
            for l, r in zip([lo] + steps, steps + [hi]):
                sill = base((l + r) / 2) + 0.0425
                bar(frame, p(l, sill), p(r, sill), 0.085, 0.085)
                screen_quad(mesh, [p(l, sill), p(r, sill), p(r, 3.2), p(l, 3.2)])
        if has_door:
            u0, u1 = door
            # Closed physical screen door with latch and lower kick plate.
            for u in (u0 + 0.08, u1 - 0.08):
                bar(frame, p(u, 0.10), p(u, 6.93), 0.08, 0.08)
            for z in (0.13, 1.0, 3.35, 6.90):
                bar(frame, p(u0 + 0.08, z), p(u1 - 0.08, z), 0.08, 0.08)
            screen_quad(mesh, [p(u0 + 0.12, 1.05), p(u1 - 0.12, 1.05),
                               p(u1 - 0.12, 6.86), p(u0 + 0.12, 6.86)])
            screen_quad(frame, [p(u0 + 0.12, 0.16), p(u1 - 0.12, 0.16),
                                p(u1 - 0.12, 0.96), p(u0 + 0.12, 0.96)])
            bar(frame, p(u1 - 0.24, 3.3), p(u1 - 0.24, 3.65), 0.09, 0.14)
    frame.finish(name + ' bronze frame and door', M['bronze'], 'Screen enclosure')
    mesh.finish(name + ' open weave', M['screen'], 'Screen enclosure', uv=True)


if BUILD_SCREEN_ENCLOSURE:
    # Share one grid among posts, pitched panels and the two legs of the
    # crown. The re-entrant corner is fixed by the house fascia clearance.
    roof_x = LANAI_X - (0.26 + 0.05) / FT - 0.08
    wall_start = LANAI_Y + (0.25 + 0.0525) / FT + 0.08
    inset = CAGE_INSET
    # The short lanai returns absorb the difference in pitch at the notch.
    # Exactly five 6.6 ft bays across the back and five 6 ft bays on the left.
    xs = divisions(0, DECK_W, 5)
    ys = divisions(0, DECK_D, 5)
    bend_x, bend_y = xs[2], ys[2]
    screened_wall('left side', (0, 0), (0, DECK_D), ys, (1.0, 4.0))
    # Keep the full 36-inch opening. The small fascia setback is taken up
    # above the header; the rest of the right wall has three equal bays.
    right = [0.0] + divisions(3.0, DECK_D - wall_start, 3)
    screened_wall('right side', (DECK_W, wall_start), (DECK_W, DECK_D), right, (0.0, 3.0))
    screened_wall('rear wall', (0, DECK_D), (DECK_W, DECK_D), xs, tiers=FEATURES)
    # Close the existing open lanai flank with added screen infill only.
    # No house column, slab, soffit or roof is edited or duplicated.
    flank_frame, flank_mesh = Geo(), Geo()
    flank_top = (3.025 - 0.18) / FT
    flank = divisions(0, wall_start, 2)
    for y in flank[:-1]:
        bar(flank_frame, (33, y, 0), (33, y, flank_top), 0.10, 0.10)
    for ya, yb in zip(flank, flank[1:]):
        for z in (0.08, 3.2, flank_top - 0.04):
            bar(flank_frame, (33, ya, z), (33, yb, z), 0.075, 0.075)
        screen_quad(flank_mesh, [(33, ya + 0.05, 0.10), (33, yb - 0.05, 0.10),
                                 (33, yb - 0.05, flank_top - 0.05),
                                 (33, ya + 0.05, flank_top - 0.05)])
    flank_frame.finish('added lanai flank screen frame', M['bronze'], 'Screen enclosure')
    flank_mesh.finish('added lanai flank screen mesh', M['screen'], 'Screen enclosure', uv=True)
    # Only hips and the valley run diagonally. All common rafters continue
    # straight across the crown, with no doubled rails along shared edges.
    frame, mesh = Geo(), Geo()
    z = CAGE_EAVE + CAGE_RISE
    # Keep the house ledger level below the upstairs windows. The return
    # sits outside the sloped lanai fascia, not on its rising roof line.
    W, D, h = DECK_W, DECK_D, CAGE_EAVE
    X = [inset] + xs[1:-1] + [W - inset]
    Y = [inset] + ys[1:-1] + [D - inset]
    outer = [(0, 0, h), (roof_x, 0, h), (roof_x, wall_start, h),
             (W, wall_start, h), (W, D, h), (0, D, h)]
    crown = [(inset, inset, z), (bend_x, inset, z), (bend_x, bend_y, z),
             (W - inset, bend_y, z), (W - inset, D - inset, z), (inset, D - inset, z)]
    stations = [X[1:2], Y[1:2], X[3:-1], Y[3:-1], X[-2:0:-1], Y[-2:0:-1]]
    for i, cuts in enumerate(stations):
        j = (i + 1) % len(outer)
        a, b, c, d = outer[i], outer[j], crown[i], crown[j]
        bar(frame, a, b, 0.16, 0.16)
        bar(frame, c, d, 0.15, 0.15)
        bar(frame, a, c, 0.15, 0.15)
        dim = i % 2
        def at(start, end, value):
            t = (value - start[dim]) / (end[dim] - start[dim])
            return Vector(start).lerp(Vector(end), t)
        prev, inner = a, c
        for value in cuts:
            eave_cut = wall_start + right[ys.index(value) - 1] if i == 3 else value
            e, f = at(a, b, eave_cut), at(c, d, value)
            bar(frame, e, f, 0.14, 0.12)
            screen_quad(mesh, [prev, e, f, inner])
            prev, inner = e, f
        screen_quad(mesh, [prev, b, d, inner])
    for x in X[1:-1]:
        bar(frame, (x, inset if x < bend_x else bend_y, z), (x, D - inset, z), 0.18, 0.12)
    for y in Y[1:-1]:
        bar(frame, (inset, y, z), (bend_x if y <= bend_y else W - inset, y, z), 0.10, 0.10)
    for x0, x1 in zip(X, X[1:]):
        for y0, y1 in zip(Y, Y[1:]):
            if x0 < bend_x or y0 >= bend_y:
                screen_quad(mesh, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
    frame.finish('L shaped mansard roof framing', M['bronze'], 'Screen enclosure')
    mesh.finish('mansard roof open screen panels', M['screen'], 'Screen enclosure', uv=True)


# ----------------------- removable child barrier / gate ----------------------
if BUILD_CHILD_BARRIER:
    # Follows the jog shown between the steps and lanai; gate location inferred.
    path = [(0, 11.5), (2, 9.5), (15.3, 9.5), (15.3, 12.2), (31, 12.2), (33, 13.7)]
    frame, mesh = Geo(), Geo()
    for segment, (a, b) in enumerate(zip(path[:-1], path[1:])):
        av, bv = Vector(a), Vector(b)
        length = (bv - av).length
        n = max(1, math.ceil(length / 3))
        cuts = [i / n for i in range(n + 1)]
        if segment == 1:
            cuts = sorted(set([t for t in cuts if not 0.35 < t < 0.35 + 3 / length] +
                              [0.35, 0.35 + 3 / length]))
        for t in cuts:
            p = av + (bv - av) * t
            cylinder(frame, (p.x, p.y, 0.01), (p.x, p.y, BARRIER_H), 0.038, 12)
        for ta, tb in zip(cuts[:-1], cuts[1:]):
            a0, b0 = av + (bv - av) * ta, av + (bv - av) * tb
            for z in (0.08, BARRIER_H - 0.04):
                bar(frame, (*a0, z), (*b0, z), 0.035, 0.035)
            screen_quad(mesh, [(*a0, 0.10), (*b0, 0.10),
                               (*b0, BARRIER_H - 0.05), (*a0, BARRIER_H - 0.05)])
            if segment == 1 and abs(ta - 0.35) < 1e-6:
                bar(frame, (*a0, 0.05), (*a0, BARRIER_H), 0.07, 0.07)
                bar(frame, (*b0, 0.05), (*b0, BARRIER_H + 0.35), 0.07, 0.07)
    frame.finish('removable barrier posts and 3 ft gate', M['bronze'], 'Child barrier')
    mesh.finish('removable barrier open mesh', M['screen'], 'Child barrier', uv=True)


# --------------------- equipment: appearance-only assembly --------------------
if BUILD_EQUIPMENT:
    # Pad starts about 6.3 ft from the rear wall, scaled from the plan.
    # Keep the assembly in its original local coordinates and translate once.
    equipment_group = GROUPS['Equipment and fittings']
    fittings = set(equipment_group.objects)
    pad_setback = 6.3
    box('3 x 8 ft equipment pad', (33.35, -10.0, -0.43), (36.35, -2.0, -0.10),
        M['concrete'], bevel=0.02)
    box('variable speed pump mounting foot', (33.65, -4.9, -0.10), (35.1, -3.0, 0.10), M['black'])
    g = Geo()
    cylinder(g, (34.35, -4.85, 0.57), (34.35, -3.65, 0.57), 0.41)
    cylinder(g, (34.35, -3.4, 0.12), (34.35, -3.4, 1.0), 0.39)
    g.finish('Jandy FloPro style pump - approximate casing', M['equipment'], 'Equipment and fittings')
    box('pump controller', (33.96, -4.65, 0.84), (34.74, -3.96, 1.15), M['equipment'], bevel=0.05)
    box('pump display', (34.04, -4.55, 1.15), (34.66, -4.07, 1.17), M['black'])
    g = Geo()
    cylinder(g, (34.65, -7.4, -0.1), (34.65, -7.4, 2.55), 0.70, 40)
    cylinder(g, (34.65, -7.4, 2.55), (34.65, -7.4, 2.77), 0.61, 40)
    g.finish('cartridge filter tank - approximate', M['filter'], 'Equipment and fittings', 0.04)
    g = Geo()
    cylinder(g, (34.65, -7.4, 1.31), (34.65, -7.4, 1.40), 0.724, 40)
    g.finish('filter tank clamp band', M['black'], 'Equipment and fittings')
    pipes = Geo()
    for points in (((34.35, -3.4, 1.0), (34.35, -2.8, 1.0), (35.6, -2.8, 1.0), (35.6, -2.8, -0.1)),
                   ((34.35, -4.8, 0.55), (35.6, -4.8, 0.55), (35.6, -6.5, 0.55), (34.65, -6.5, 0.55), (34.65, -6.75, 0.55)),
                   ((34.65, -8.1, 0.55), (34.65, -8.9, 0.55), (35.6, -8.9, 0.55), (35.6, -8.9, -0.1))):
        for a, b in zip(points[:-1], points[1:]):
            cylinder(pipes, a, b, 0.087, 16)
    pipes.finish('illustrative equipment pipework - not a plumbing design', M['pvc'], 'Equipment and fittings')
    g = Geo()
    cylinder(g, (34.78, -8.9, 0.55), (35.42, -8.9, 0.55), 0.145, 24)
    g.finish('Jandy salt cell style housing - approximate', M['equipment'], 'Equipment and fittings')
    box('salt controller and mechanical timer cabinet', (33.16, -6.25, 1.55),
        (33.35, -5.15, 2.65), M['equipment'], bevel=0.025)

    pad_frame = ANCHOR @ Matrix.Translation((0, (2.0 - pad_setback) * FT, 0))
    for obj in set(equipment_group.objects) - fittings:
        obj.matrix_world = pad_frame.copy()

bpy.context.view_layer.update()
print('Honor pool added. House objects and materials were not modified.')
print('Pool outline: %.1f sf / %.1f ft perimeter. Plan orientation: garage R.' % (AREA, PERIMETER))
print('Screen cage and child barrier switches are at the top of honor_pool.py.')
