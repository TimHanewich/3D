"""Refractive pool water and a static sheer-descent waterfall for pool.py.

Run pool.py first. Coordinates and the transform come from its basin; no scene,
lighting, camera or pool objects are changed. Rerunning replaces only this
script's collection. Designed for Cycles; the waterfall is a sculpted still,
not a fluid simulation. Dimensions below are in feet unless noted otherwise.
"""
import math
import random
import bpy
from mathutils import Matrix

FT = 0.3048
WATER_Z = -0.45
COLLECTION = 'HONOR_POOL_WATER'
OWNER = 'honor_pool_water_generated'

pool = bpy.data.collections.get('HONOR_POOL')
if pool is None:
    raise RuntimeError('Build pool.py before pool_water.py.')
floor = next((o for o in pool.all_objects if o.type == 'MESH' and
              o.name.startswith('Pool | continuous sloping pebble floor')), None)
if floor is None:
    raise RuntimeError('Could not find the pool basin made by pool.py.')
anchor = floor.matrix_world.copy()
# Guard against old pool builds that still contain their own water.
old_water = bpy.data.collections.get('Pool | Water')
if old_water and any(o.type == 'MESH' for o in old_water.objects):
    raise RuntimeError('Rebuild pool.py to remove the old water before adding pool_water.py.')

old = bpy.data.collections.get(COLLECTION)
if old:
    def descendants(c):
        return [c] + [d for child in c.children for d in descendants(child)]
    groups = descendants(old)
    if any(not c.get(OWNER) for c in groups) or any(not o.get(OWNER) for o in old.all_objects):
        raise RuntimeError('HONOR_POOL_WATER contains unowned data; rename it first.')
    for obj in list(old.all_objects):
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if isinstance(data, bpy.types.Mesh) and data.users == 0:
            bpy.data.meshes.remove(data)
    for group in reversed(groups):
        bpy.data.collections.remove(group)
for mat in list(bpy.data.materials):
    if mat.get(OWNER) and mat.users == 0:
        bpy.data.materials.remove(mat)
root = bpy.data.collections.new(COLLECTION)
root[OWNER] = True
bpy.context.scene.collection.children.link(root)


def water_material(name, roughness, bump_strength, bump_distance):
    mat = bpy.data.materials.new(name)
    mat[OWNER] = True
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (0.96, 0.995, 1.0, 1)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['IOR'].default_value = 1.333
    bsdf.inputs['Transmission Weight'].default_value = 1.0
    tex = nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 22.0
    tex.inputs['Detail'].default_value = 3.0
    tex.inputs['Roughness'].default_value = 0.55
    coords = nodes.new('ShaderNodeTexCoord')
    links.new(coords.outputs['Object'], tex.inputs['Vector'])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = bump_strength
    bump.inputs['Distance'].default_value = bump_distance
    links.new(tex.outputs['Fac'], bump.inputs['Height'])
    links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat

water = water_material('Pool water | clear rippled surface', 0.035, 0.16, 0.003)
sheet_mat = water_material('Pool water | falling sheet', 0.045, 0.20, 0.0015)
# Fine, vertically stretched aeration catches light even against dark tile.
# Mix it with the refractive sheet rather than painting an opaque white curtain.
nodes, links = sheet_mat.node_tree.nodes, sheet_mat.node_tree.links
output = nodes.get('Material Output')
clear = nodes.get('Principled BSDF')
coord = nodes.new('ShaderNodeTexCoord')
stretch = nodes.new('ShaderNodeVectorMath')
stretch.operation = 'MULTIPLY'
stretch.inputs[1].default_value = (32.0, 1.0, 2.5)
links.new(coord.outputs['Object'], stretch.inputs[0])
noise = nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 1.0
noise.inputs['Detail'].default_value = 3.0
links.new(stretch.outputs[0], noise.inputs['Vector'])
ramp = nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.32
ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1)
ramp.color_ramp.elements[1].position = 0.68
ramp.color_ramp.elements[1].color = (0.55, 0.55, 0.55, 1)
links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
aerated = nodes.new('ShaderNodeBsdfPrincipled')
aerated.inputs['Base Color'].default_value = (0.62, 0.85, 0.88, 1)
aerated.inputs['Roughness'].default_value = 0.24
aerated.inputs['Transmission Weight'].default_value = 0.3
mix = nodes.new('ShaderNodeMixShader')
links.new(ramp.outputs['Color'], mix.inputs[0])
links.new(clear.outputs[0], mix.inputs[1])
links.new(aerated.outputs[0], mix.inputs[2])
links.new(mix.outputs[0], output.inputs['Surface'])
foam = bpy.data.materials.new('Pool water | aerated highlights')
foam[OWNER] = True
foam.use_nodes = True
p = foam.node_tree.nodes.get('Principled BSDF')
p.inputs['Base Color'].default_value = (0.82, 0.94, 0.95, 1)
p.inputs['Roughness'].default_value = 0.3
p.inputs['Transmission Weight'].default_value = 0.3


def mesh_object(name, vertices, faces, material, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x * FT, y * FT, z * FT) for x, y, z in vertices], [], faces)
    mesh.materials.append(material)
    mesh.update()
    for face in mesh.polygons:
        face.use_smooth = smooth
    obj = bpy.data.objects.new(name, mesh)
    obj[OWNER] = True
    obj.matrix_world = anchor.copy()
    root.objects.link(obj)
    return obj


def height(x, y):
    # Broad, low-amplitude wind ripples plus concentric spillway impact waves.
    z = WATER_Z + 0.019 * math.sin(2.1*x + 1.3*y) + 0.012 * math.sin(3.8*y - 1.4*x)
    dx, dy = x - 18.0, (y - 26.39) * 1.15
    r = math.hypot(dx * 0.8, dy)
    z += 0.045 * math.sin(9.5*r) * math.exp(-0.8*r)
    return z

# Shared vertices across the seam of the L-shaped footprint. An open surface
# avoids burying the submerged steps and benches in intersecting water solids.
vertices, faces, indices = [], [], {}
def vertex(x, y):
    key = (round(x, 5), round(y, 5))
    if key not in indices:
        indices[key] = len(vertices)
        vertices.append((x, y, height(x, y)))
    return indices[key]
for x0, x1, y0, y1 in ((6, 30, 15, 27), (6, 13, 11.5, 15)):
    nx, ny = round((x1-x0)*8), round((y1-y0)*8)
    for j in range(ny):
        for i in range(nx):
            x, y = x0+i/8, y0+j/8
            faces.append((vertex(x,y), vertex(x+0.125,y),
                          vertex(x+0.125,y+0.125), vertex(x,y+0.125)))
mesh_object('Pool water | rippled L-shaped surface', vertices, faces, water)

# Continuous 36-inch sheet, emerging at the lip and curving into the pool.
vertices, faces = [], []
nx, ny = 96, 64
for j in range(ny+1):
    t = j/ny
    for i in range(nx+1):
        u = i/nx
        x = 16.5 + 3*u
        y = 26.90 - 0.51*t + 0.009 * math.sin(u*55 + t*4) * t
        z = 0.735 - (0.735-WATER_Z+0.025)*t*t
        z += 0.006 * math.sin(u*71 + t*9) * t
        vertices.append((x,y,z))
for j in range(ny):
    for i in range(nx):
        a = j*(nx+1)+i
        faces.append((a, a+nx+1, a+nx+2, a+1))
fall = mesh_object('Pool water | 36 inch sheer descent', vertices, faces, sheet_mat)
solid = fall.modifiers.new('Thin continuous falling sheet', 'SOLIDIFY')
solid.thickness = 0.004
solid.offset = 0.0

# Tiny broken highlights, not a solid white stripe, at the point of impact.
rng = random.Random(3951)
vertices, faces = [], []
for i in range(90):
    x = rng.uniform(16.56, 19.44)
    y = rng.gauss(26.38, 0.08)
    z = height(x, y) + 0.007
    rx, ry = rng.uniform(0.012, 0.045), rng.uniform(0.008, 0.022)
    start = len(vertices)
    for k in range(8):
        angle = 2*math.pi*k/8
        vertices.append((x+rx*math.cos(angle), y+ry*math.sin(angle), z))
    faces.append(tuple(start+k for k in range(8)))
mesh_object('Pool water | delicate impact bubbles', vertices, faces, foam, False)
bpy.context.view_layer.update()
print('Pool water added: refractive surface and static sheer descent. Use Cycles for best results.')
