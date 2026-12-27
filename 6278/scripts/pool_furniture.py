"""Standalone Blender script. Two chaises and a six-seat lanai dining set.
Dining center in deck feet; long edge parallel to the sliding doors.
Product dimensions in inches; positions in deck feet (head-end center, yaw).
Yaw zero faces the pool (+Y). Recline, joinery and finish estimated from photos.
"""
import math
import bpy
from mathutils import Matrix, Vector

PLACEMENTS = [(7.8, 2.5, -21), (2.5, 3.1, -21)]
DINING_CENTER = (23.9, 4.9)
RECLINE = 39.0  # degrees above flat; set to 0 for sunbathing
LENGTH, WIDTH, SEAT, HEIGHT = 78.75, 25.75, 47.25, 13.0
PAD = 1.5
TOP = HEIGHT - PAD
INCH, FT = 0.0254, 0.3048
NAME = 'HONOR_POOL_FURNITURE'
TAG = 'honor_chaise_generated'

# Default 33 ft deck centered on the 10.06 m house, at rear slab height.
anchor = Matrix.Translation(((10.06 - 33 * FT) / 2, 17.04, 0.18))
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
print('Pool chaises:', len(PLACEMENTS), 'shared faces:', len(mesh.polygons))

# Covered lanai: slab top is the foundation datum, not the lower paver face.
# Reuse the chaise palette, mesh builders and collection ownership rules.
dining_frame = anchor @ Matrix.Translation((*[v*FT for v in DINING_CENTER], 0))


def finish_dining(label, dimensions, group='Dining'):
    actual = tuple((max(axis)-min(axis))/INCH for axis in zip(*verts))
    assert all(abs(a-b) < .001 for a, b in zip(actual, dimensions)), actual
    data = bpy.data.meshes.new(group + ' | ' + label)
    data.from_pydata(verts, [], faces)
    for material in mesh.materials:
        data.materials.append(material)
    for poly, idx, smooth in zip(data.polygons, indices, soft):
        poly.material_index = idx
        poly.use_smooth = smooth
    data.update()
    print(group, label, 'inches:', actual, 'faces:', len(data.polygons))
    return data


# Poolside teak table: square posts, framed slatted top and low shelf.
verts, faces, indices, soft = [], [], [], []
for side in (-1, 1):
    for end in (-1, 1):
        board(side*8.5-1, end*8.5-1, 0, 2, 2, 18)
    for z in (3.75, 16):
        board(-7.5, side*8.5-.5, z, 15, 1, 2)
        board(side*8.5-.5, -7.5, z, 1, 15, 2)
    board(side*9-1, -10, 18, 2, 20, 1)
    board(-8, side*9-1, 18, 16, 2, 1)
for i in range(8):
    board(-7.94+i*2, -8, 18, 1.88, 16, 1, int(i in (2, 5)))
    board(-7.44+i*1.875, -9, 5.75, 1.755, 18, .75, i%2)
side_mesh = finish_dining('Two-tier teak table', (20, 20, 19), 'Pool')
side_table = bpy.data.objects.new('Pool | Chaise side table', side_mesh)
side_table[TAG] = True
collection.objects.link(side_table)
# Center between head ends, then move poolward to the backrest hinges.
(x1, y1, yaw1), (x2, y2, yaw2) = PLACEMENTS
midpoint = ((x1+x2)*FT/2, (y1+y2)*FT/2, -.006*FT)
side_table.matrix_world = (anchor @ Matrix.Translation(midpoint)
                           @ Matrix.Rotation(math.radians((yaw1+yaw2)/2), 4, 'Z')
                           @ Matrix.Translation((0, (LENGTH-SEAT)*INCH, 0)))
bevel = side_table.modifiers.new('Soft teak edges', 'BEVEL')
bevel.width = .06*INCH
bevel.segments = 3


def place_dining(label, data, x=0, y=0, yaw=0):
    obj = bpy.data.objects.new('Lanai | ' + label, data)
    obj[TAG] = True
    collection.objects.link(obj)
    obj.matrix_world = (dining_frame @ Matrix.Translation((x*INCH, y*INCH, 0))
                        @ Matrix.Rotation(math.radians(yaw), 4, 'Z'))


# Framed transverse slats, thin apron and two rectangular sled bases.
verts, faces, indices, soft = [], [], [], []
for side in (-1, 1):
    board(-34.5, side*16.25-1.5, 27.5, 69, 3, 2)
    board(side*33-1.5, -14.75, 27.5, 3, 29.5, 2)
    x = side*30.75-1.1
    board(x, -15.75, 0, 2.2, 31.5, 2.1)
    for y in (-15.75, 13.65):
        board(x, y, 2.1, 2.2, 2.1, 25.4)
    board(-31.5, side*13.5-.65, 27.5, 63, 1.3, .98, 1)
for i in range(18):
    board(-31.44+i*3.5, -14.73, 28.48, 3.38, 29.46, 1.02, int(i%5 in (1, 4)))
table = finish_dining('slatted table', (69, 35.5, 29.5))
place_dining('Dining table', table)

# Armchair faces -Y. The front posts taper and the rear posts bend at seat level.
verts, faces, indices, soft = [], [], [], []
for side in (-1, 1):
    x = side*10.6
    for levels in (((0, -11.15, 1.45), (15.8, -11, 1.75), (24.1, -11, 1.75)),
                   ((0, 11.1, 1.55), (15.8, 8, 1.8), (35.5, 10.8, 1.8))):
        solid([[(x+dx*w, y+dy*w, z) for dx, dy in
                ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
               for z, y, w in levels], 0)
    board(x-.9, -11.875, 24.1, 1.8, 21.1, 1.1)
    board(x-.82, -10.2, 13.2, 1.64, 17.8, 2.6)
board(-9.7, -11.4, 13.2, 19.4, 20.45, 2.6)
# Reuse the rounded cushion profile with a deeper seat pad.
cushion(-9.62, 9.62, lambda x, y, z: (x, y*20.2/WIDTH-1.18, 15.8+z*2/PAD))
# Four shallow bowed boards following the rake of the back posts.
for i in range(4):
    base = 21.45 + i*3.6
    rings = []
    for step in range(-3, 4):
        t = step/3
        rings.append([(9.75*t, 8+(z-15.8)*2.8/19.7+.67*(1-t*t)+dy, z)
                      for dy, z in ((-.4, base), (.4, base), (.4, base+3.23), (-.4, base+3.23))])
    solid(rings, int(i == 1))
armchair = finish_dining('shared armchair', (23, 23.75, 35.5))
# End seats stop just outside the sled rails. Side arms tuck below the apron.
for i, (x, y, yaw) in enumerate(((-14.5, 24, 0), (14.5, 24, 0),
                                 (-14.5, -24, 180), (14.5, -24, 180),
                                 (-47, 0, 90), (47, 0, -90)), 1):
    place_dining('Dining chair %02d' % i, armchair, x, y, yaw)
bpy.context.view_layer.update()
