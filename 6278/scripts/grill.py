"""Run after pool.py. Monument Mesa four-burner, closed, parked for storage.
Photo dimensions in inches. Interior, rear and small fittings are inferred.
Move to a suitable open-air location per the grill manual before operating.
"""
import math
import bpy
from mathutils import Matrix, Vector

# Deck feet, yaw degrees (90 faces across the deck toward the pool).
PARK = (1.65, 16.0, 90)
INCH = .0254
NAME = 'HONOR_GRILL'
TAG = 'honor_grill_generated'
pool = bpy.data.collections.get('HONOR_POOL')
bed = next((o for o in pool.all_objects if o.name.startswith('Pool | deck bed with open basin')), None) if pool else None
if bed is None:
    raise RuntimeError('Run pool.py first.')
old = bpy.data.collections.get(NAME)
if old and (not old.get(TAG) or old.children or any(not ob.get(TAG) for ob in old.objects)):
    raise RuntimeError('Rename the existing grill collection before rebuilding.')

# One mesh, no modifiers or textures. X across shelves; front is -Y.
steel, trim, shadow, black, glass, red = range(6)
verts, faces, slots = [], [], []
def face(ids, m):
    faces.append(tuple(ids))
    slots.append(m)


def prism(points, offset, m):
    k, n = len(verts), len(points)
    d = Vector(offset)
    ring = [Vector(p) for p in points]
    if (ring[1]-ring[0]).cross(ring[2]-ring[0]).dot(d) < 0:
        ring.reverse()
    verts.extend(ring + [p+d for p in ring])
    face(reversed(range(k, k+n)), m)
    face(range(k+n, k+2*n), m)
    for i in range(n):
        a, b = k+i, k+(i+1)%n
        face((a, b, b+n, a+n), m)


def box(x, y, z, w, depth, height, m=steel):
    prism([(x+i*w/2, y+j*depth/2, z-height/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))], (0,0,height), m)


def section(x0, x1, yz, m):
    prism([(x0,y,z) for y,z in yz], (x1-x0,0,0), m)


def rod(p, axis, r, m, count=16):
    a = Vector(axis).normalized()
    # Align horizontal axles so the lowest caster vertex sits on the paver.
    u = Vector((0,0,r)) if abs(a.z)<1e-8 else a.orthogonal().normalized()*r
    v = a.cross(u)
    prism([Vector(p)+math.cos(t*math.tau/count)*u+math.sin(t*math.tau/count)*v
           for t in range(count)], axis, m)


# Twin casters and plinth.
for x in (-11.25,11.25):
    for y in (-6.35,8.7):
        box(x,y,2.14,1.08,1.46,1.82,black)
        for dx in (-1.05,.42):
            rod((x+dx,y,1.36),(.63,0,0),1.36,black,12)
box(0,1,3.85,24.5,19.8,1.7)
box(0,1.45,16.2,24.16,18.9,23,shadow)
for side in (-1,1):
    box(side*12.09,1.48,16.2,.18,18.94,22.8)
    box(side*6.14,-8.46,16.2,12.18,.94,22.78)
    # Split pull with rounded outer ends and a recessed shadow.
    for radius,y,depth,m in ((1.78,-8.95,.07,shadow),(.96,-9.03,.75,trim)):
        pts = [(side*.15,y,21.3-radius)]
        for i in range(9):
            t = math.pi*i/8
            pts.append((side*(7.08+radius*math.sin(t)),y,21.3-radius*math.cos(t)))
        pts.append((side*.15,y,21.3+radius))
        prism(pts,(0,-depth,0),m)
    box(side*4,-9,21.3,7,.18,.9,shadow)
    for z in (6.2,7.1,25.35,26.25):
        for j in range(10):
            # One dark quad per slot rather than hidden box faces.
            k = len(verts)
            verts.extend(Vector((side*12.19,-6.45+j*1.73+dy,z+dz)) for dy,dz in
                         ((-.57,-.095),(.57,-.095),(.57,.095),(-.57,.095)))
            face(range(k,k+4) if side>0 else range(k+3,k-1,-1),shadow)

# Sloping console, folded side shelves and air slots.
section(-12.4,12.4,[(-9.6,27.7),(-9.6,29),(-5.6,34.2),(11,34.2),(11,27.7)],steel)
for side in (-1,1):
    x = side*19.45
    box(x,1.5,33.93,14.1,18,.54,trim)
    box(x,-7.28,32.21,14.1,.44,2.96)
    box(side*26,1.72,32.21,1,17.56,2.96)
    for j in range(3):
        box(side*(12.85+j*.38),1.6,34.21,.14,14,.03,shadow)

normal = Vector((0,-5.2,4)).normalized()
for x in (-9,-3,0,3,9):
    p = Vector((x,-7.6,31.6))
    scale = .48 if x == 0 else 1
    for start,end,r,m in ((-.08,.22,1.49,trim),(.22,.38,1.35,shadow),(.38,1.06,1.17,red if x==9 else black),(1.06,1.25,1.15,trim),(1.25,1.32,.97,steel)):
        rod(p+start*normal,normal*(end-start),r*scale,m)
    if x:
        rod(p+normal*1.33+Vector((0,.13,.169)),(0,.4,.52),.053,black,6)

# Rounded side cheeks wrap the glazed hood. The glass is a flat tint.
box(0,2,34.36,24,16,.32,black)
hood = [(-6.35,34.52),(-6.35,37),(-3.5,43),(-2.5,44.4),(-1,45.24),(.6,45.5),(6.5,45.5),(8.6,45),(10,43.7),(10.8,41.3),(10.8,34.52)]
section(-12.25,12.25,hood,steel)
section(-11.08,11.08,[(-6.15,37.55),(-3.74,42.62),(-3.6,42.62),(-6,37.55)],glass)
box(0,-6.39,37.03,22.16,.11,.5,trim)
for x in (-9.25,9.25):
    box(x,-8.06,35.95,.85,3.55,1.04,shadow)
rod((-9.78,-10.25,35.95),(19.56,0,0),.75,trim)
# Thermometer, needle and dark maker plate.
a = Vector((0,-.78,.63)).normalized()
p = Vector((0,-2.74,44.04))
rod(p-a*.4,a*.88,1.18,trim,20)
rod(p+a*.48,a*.05,.91,black,20)
rod(p+a*.55,(.48,.35,.43),.065,red,6)
section(5.3,8.96,[(-3.42,43.53),(-2.54,44.67),(-2.32,44.55),(-3.2,43.41)],black)

bounds = [max(v[i] for v in verts)-min(v[i] for v in verts) for i in range(3)]
assert all(abs(v-target)<.001 for v,target in zip(bounds,(53,22,45.5))), bounds
if old:
    for obj in list(old.objects):
        data = obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        if isinstance(data,bpy.types.Mesh) and not data.users:
            bpy.data.meshes.remove(data)
    bpy.data.collections.remove(old)
    for mat in list(bpy.data.materials):
        if mat.get(TAG) and not mat.users:
            bpy.data.materials.remove(mat)
group = bpy.data.collections.new(NAME)
group[TAG] = True
bpy.context.scene.collection.children.link(group)
mesh = bpy.data.meshes.new('Mesa | closed grill')
mesh.from_pydata([v*INCH for v in verts],[],faces)
for label,rgb in [('Stainless',(.57,.565,.55)),('Bright trim',(.79,.78,.75)),('Inset',(.19,.19,.2)),('Graphite',(.024,.023,.026)),('Smoke',(.105,.12,.14)),('Indicator',(.72,.018,.025))]:
    mat = bpy.data.materials.new('Grill | '+label)
    mat[TAG] = True
    mat.use_nodes = True
    mat.diffuse_color = (*rgb,1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = mat.diffuse_color
    mesh.materials.append(mat)
for poly,m in zip(mesh.polygons,slots):
    poly.material_index = m
mesh.update()
grill = bpy.data.objects.new('Monument Mesa | 53 x 22 x 45.5 in',mesh)
grill[TAG] = True
group.objects.link(grill)
x,y,yaw = PARK
grill.matrix_world = bed.matrix_world @ Matrix.Translation((x*.3048,y*.3048,-.006*.3048)) @ Matrix.Rotation(math.radians(yaw),4,'Z')
bpy.context.view_layer.update()
print('Grill bounds in inches:',bounds,'faces:',len(faces))
