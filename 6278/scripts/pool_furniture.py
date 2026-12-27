"""Run after honor.py and pool.py. Two linked teak chaises, no scene overrides.
Product dimensions in inches; positions in deck feet (head-end center, yaw).
Yaw zero faces the pool (+Y). Recline, joinery and finish estimated from photos.
"""
import math
import bpy
from mathutils import Matrix, Vector

PLACEMENTS = [(9.65, 2.25, 0), (13.45, 2.25, 0)]
RECLINE = 39.0  # degrees above flat; set to 0 for sunbathing
LENGTH, WIDTH, SEAT, HEIGHT = 78.75, 25.75, 47.25, 13.0
PAD = 1.5
TOP = HEIGHT - PAD
INCH, FT = 0.0254, 0.3048
NAME = 'HONOR_POOL_FURNITURE'
TAG = 'honor_chaise_generated'

pool = bpy.data.collections.get('HONOR_POOL')
bed = next((o for o in pool.all_objects if o.name.startswith('Pool | deck bed with open basin')), None) if pool else None
if bed is None:
    raise RuntimeError('Run pool.py before pool_furniture.py.')
anchor = bed.matrix_world.copy()
old = bpy.data.collections.get(NAME)
if old and (not old.get(TAG) or old.children or any(not o.get(TAG) for o in old.objects)):
    raise RuntimeError('Furniture collection contains unrelated data; rename it first.')

# Local X runs from foot to head. Batch all parts into one mesh per design.
verts, faces, indices, soft = [], [], [], []
def face(ids, mat, smooth=False):
    faces.append(tuple(ids))
    indices.append(mat)
    soft.append(smooth)


def solid(rings, mat, smooth=False):
    n = len(rings[0])
    for j, ring in enumerate(rings):
        k = len(verts)
        verts.extend(tuple(v * INCH for v in p) for p in ring)
        if not j:
            face(reversed(range(k, k + n)), mat)
        else:
            for i in range(n):
                a, b = k + i, k + (i + 1) % n
                face((a-n, b-n, b, a), mat, smooth)
    face(range(k, k+n), mat)


def identity(x, y, z):
    return x, y, z


angle = math.radians(RECLINE)
c, s = math.cos(angle), math.sin(angle)
def back(x, y, z):
    return SEAT + x*c - z*s, y, TOP + x*s + z*c


def board(x, y, z, length, width, thick, mat=0, space=identity, lean=0):
    solid([[space(x + dx + shift, y + dy, h) for dx, dy in
            ((0, 0), (length, 0), (length, width), (0, width))]
           for h, shift in ((z, 0), (z+thick, lean))], mat)


def brace(a, b, width, depth):
    a, b = Vector(a), Vector(b)
    u = Vector((0, width/2, 0))
    v = (b-a).normalized().cross(u.normalized()) * depth/2
    solid([[p-u-v, p+u-v, p+u+v, p-u+v] for p in (a, b)], 0)


def cushion(start, end, space):
    # Five rounded perimeter loops give a tailored edge without subdivision.
    rings = []
    for h, inset in ((0, .35), (.21, .045), (.73, 0), (1.26, .04), (PAD, .36)):
        ring = []
        for i, (x, y) in enumerate(((end-.8, WIDTH/2-.8), (start+.8, WIDTH/2-.8),
                                    (start+.8, .8-WIDTH/2), (end-.8, .8-WIDTH/2))):
            for j in range(4):
                t = (i + j/3) * math.pi/2
                r = .8-inset
                ring.append(space(x+r*math.cos(t), y+r*math.sin(t), h))
        rings.append(ring)
    solid(rings, 2, True)


half = WIDTH/2
for side in (-1, 1):
    y = side*(half-.75)
    board(0, y-.65, TOP-2.8, 65, 1.3, 2.8)
    board(65, y-.65, TOP-2.8, LENGTH-65, 1.3, 1.35)
    # Raked legs cut level at both ends.
    board(7, y-.72, 0, 2.55, 1.44, TOP-.3, lean=5.6)
    board(68, y-.72, 0, 2.55, 1.44, TOP-.3, lean=-5.6)
    board(.12, side*10.8-.6, -1.35, LENGTH-SEAT-.12, 1.2, 1.35, space=back)
    brace(back(17, side*9.55, -1.05), (69, side*9.55, TOP-1.68), 1.2, 1.26)
    for x in (66, 69, 72):
        board(x, side*10.8-.65, TOP-2.7, 1.4, 1.3, .95, 1)
board(0, -half+1.4, TOP-2.8, 1.25, WIDTH-2.8, 2.8)
board(LENGTH-1, -half+1.4, TOP-2.8, 1, WIDTH-2.8, 1.35)
board(68.45, -10.2, TOP-2.26, 1.15, 20.4, 1.18)
for i in range(11):
    board(1.35+i*4.15, -half+1.4, TOP-.72, 3.88, WIDTH-2.8, .72, i%2)
for i in range(9):
    board(.18+i*3.48, -10.2, -.66, 3.23, 20.4, .66, i%2, back)
board(.2, -.6, -1.34, 31, 1.2, .68, space=back)
cushion(0, SEAT-.08, lambda x, y, z: (x, y, TOP+z))
cushion(.08 + PAD*math.tan(angle/2), LENGTH-SEAT, back)

mesh = bpy.data.meshes.new('Chaise | shared frame and upholstery')
mesh.from_pydata(verts, [], faces)
mesh.update()
for label, rgb in [('Honey teak', (.39, .205, .073)), ('Teak slats', (.32, .159, .051)),
                   ('Ivory cushion', (.89, .855, .77))]:
    mat = bpy.data.materials.new('Chaise | ' + label)
    mat[TAG] = True
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = mat.diffuse_color
    mesh.materials.append(mat)
for poly, idx, smooth in zip(mesh.polygons, indices, soft):
    poly.material_index = idx
    poly.use_smooth = smooth

if old:
    for obj in list(old.objects):
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if not data.users:
            bpy.data.meshes.remove(data)
    bpy.data.collections.remove(old)
    for mat in list(bpy.data.materials):
        if mat.get(TAG) and not mat.users:
            bpy.data.materials.remove(mat)
collection = bpy.data.collections.new(NAME)
collection[TAG] = True
bpy.context.scene.collection.children.link(collection)
for i, (x, y, yaw) in enumerate(PLACEMENTS, 1):
    chair = bpy.data.objects.new('Pool chaise %02d' % i, mesh)
    chair[TAG] = True
    collection.objects.link(chair)
    chair.matrix_world = (anchor @ Matrix.Translation((x*FT, y*FT, -.006*FT))
                          @ Matrix.Rotation(math.radians(yaw-90), 4, 'Z')
                          @ Matrix.Translation((-LENGTH*INCH, 0, 0)))
bpy.context.view_layer.update()
print('Pool chaises:', len(collection.objects), 'shared faces:', len(mesh.polygons))
