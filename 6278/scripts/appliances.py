"""6278 kitchen appliances. Run independently in Blender, in any order with honor.py.
Photo-based approximations, not manufacturer installation dimensions. Keep the
optional refrigerator in honor.py disabled when using the French-door model.
Local dimensions in inches: u right as seen from the aisle, f toward viewer,
h above finished floor. Station coordinates are in the house's plan meters.
"""
import math
import bpy
import bmesh
from mathutils import Vector

RIGHT_HAND_GARAGE = True
HOUSE_WIDTH = 10.06
FLOOR = 0.198
INCH = 0.0254
NAME = '6278 | Kitchen appliances'
TAG = 'kitchen_6278_appliance'
old = bpy.data.collections.get(NAME)
if old is not None:
    if not old.get(TAG):
        raise RuntimeError('Rename the unrelated collection ' + NAME)
    for ob in list(old.objects):
        if not ob.get(TAG):
            raise RuntimeError('Move unrelated objects out of ' + NAME)
    for ob in list(old.objects):
        mesh = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
    bpy.data.collections.remove(old)
for m in list(bpy.data.materials):
    if m.get(TAG) and not m.users:
        bpy.data.materials.remove(m)
col = bpy.data.collections.new(NAME)
col[TAG] = True
bpy.context.scene.collection.children.link(col)


def finish(label, rgb, metal=0.0, rough=.42):
    m = bpy.data.materials.new('6278 | ' + label)
    m[TAG] = True
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    inputs = m.node_tree.nodes.get('Principled BSDF').inputs
    inputs['Base Color'].default_value = m.diffuse_color
    inputs['Metallic'].default_value = metal
    inputs['Roughness'].default_value = rough
    return m


steel = finish('Satin stainless', (.49, .51, .53), .42, .36)
edge = finish('Handle silver', (.64, .66, .68), .5, .29)
black = finish('Black enamel', (.012, .014, .017), .12, .34)
glass = finish('Smoked oven glass', (.023, .028, .032), .18, .19)
iron = finish('Cast iron', (.047, .05, .054), .17, .59)
shadow = finish('Recess', (.005, .007, .008))
letters = finish('Control legends', (.68, .7, .69))
clock = finish('Clock', (.63, .87, .54))


class Unit:
    def __init__(self, name, x, y, facing=1):
        self.name = name
        self.x, self.y, self.sign = x, y, facing
        self.v, self.faces, self.indices, self.mats = [], [], [], []

    def solid(self, ring, delta, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        k, n = len(self.v), len(ring)
        for shift in ((0, 0, 0), delta):
            for point in ring:
                u, f, h = Vector(point) + Vector(shift)
                x = self.x + self.sign * f * INCH
                self.v.append((HOUSE_WIDTH - x if RIGHT_HAND_GARAGE else x,
                               self.y - self.sign * u * INCH, FLOOR + h * INCH))
        self.faces.extend([tuple(range(k, k+n)), tuple(range(k+n, k+2*n))])
        for i in range(n):
            a, b = k+i, k+(i+1) % n
            self.faces.append((a, b, b+n, a+n))
        self.indices.extend([self.mats.index(mat)] * (n+2))

    def box(self, u, f, h, w, d, height, mat=steel):
        self.solid([(u+i*w/2, f+j*d/2, h-height/2) for i, j in
                    ((-1,-1), (1,-1), (1,1), (-1,1))], (0,0,height), mat)

    def disc(self, u, f, h, r, depth, mat, up=False, sides=20):
        ring = []
        for i in range(sides):
            t = math.tau*i/sides
            a, b = r*math.cos(t), r*math.sin(t)
            ring.append((u+a, f+b, h) if up else (u+a, f, h+b))
        self.solid(ring, (0,0,depth) if up else (0,depth,0), mat)

    def badge(self, u, f, h):
        self.disc(u, f, h, .59, .055, edge)
        self.disc(u, f+.055, h, .48, .025, iron)
        for x in (u-.16, u+.15):
            self.box(x-.1, f+.09, h, .04, .025, .37, edge)
            for z in (-.17,.17):
                self.box(x, f+.09, h+z, .21, .025, .04, edge)
        self.box(u-.085, f+.09, h-.06, .05,.025,.14, edge)
        self.box(u+.14, f+.09, h, .17,.025,.04, edge)

    def pull(self, u, f, h, length, width, vertical=False):
        # A single gently bowed extrusion, with two standoffs.
        def point(t, d):
            return (u-width/2, f+d, h+t) if vertical else (u+t, f+d, h-width/2)
        profile = [(length*(i/8-.5), 1.35+.46*(1-(i/4-1)**2)) for i in range(9)]
        self.solid([point(t,d) for t,d in profile] + [point(t,d-.48) for t,d in reversed(profile)],
                   (width,0,0) if vertical else (0,0,width), edge)
        for t in (-length/2+.56, length/2-.56):
            self.box(u if vertical else u+t, f+.56, h+t if vertical else h, .78,1.12,.78,iron)

    def digits(self, u, f, h, text):
        for i, digit in enumerate(text):
            x = u + (i-(len(text)-1)/2)*.44
            if digit == ':':
                for z in (-.09,.09):
                    self.box(x,f,h+z,.045,.02,.045,clock)
                continue
            for s in {'0':'abcdef','6':'acdefg','7':'abc','1':'bc','9':'abcdfg'}[digit]:
                j = 'abcdefg'.index(s)
                dx, dz = ((0,1),(1,.5),(1,-.5),(0,-1),(-1,-.5),(-1,.5),(0,0))[j]
                self.box(x+dx*.14,f,h+dz*.24,.04 if dx else .27,.02,.21 if dx else .04,clock)

    def save(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v, [], self.faces)
        for m in self.mats:
            mesh.materials.append(m)
        for p, i in zip(mesh.polygons, self.indices):
            p.material_index = i
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(self.name, mesh)
        obj[TAG] = True
        col.objects.link(obj)
        center = sum((Vector(v) for v in obj.bound_box), Vector()) / 8
        for v in mesh.vertices:
            v.co -= center
        obj.location = center
        mesh.update()
        print('APPL', self.name, len(mesh.polygons), 'faces')


# Range: five front knobs, two open cast grates and a center griddle.
r = Unit('GE | Gas range', .22, 14.99)
r.box(0,11.8,18,29.75,23.6,36,black)
r.box(0,24.5,3.45,29.75,1.8,6.5)
r.box(0,24.5,17.55,29.75,1.8,21.2,glass)
r.box(0,25.42,18.6,19.5,.06,11.6,shadow)
r.badge(0,25.4,9.35)
r.pull(0,25.4,27.65,29.55,1.35)
r.box(0,24.5,29.6,29.75,1.8,2.48)
for u in (-8.5,-4.4,-1.8,1.8,4.4,8.5):
    for z in (29.45,29.95):
        r.box(u,25.42,z,2.12,.06,.21,black)
r.box(0,24.5,33.35,29.75,1.8,4.9)
r.box(0,25.44,33.35,12,.12,3.35,black)
r.digits(0,25.52,33.85,'6:00')
for u in (-5,-3.9,-2.8,2.8,3.9,5):
    for z in (32.35,33,33.65,34.3):
        r.box(u,25.52,z,.41 if u<0 else .14,.02,.078,letters)
for u in (-13.28,-10.33,7.47,10.37,13.27):
    r.disc(u,25.4,33.38,1.25,.23,iron)
    r.disc(u,25.63,33.38,1.14,.83,edge)
    r.box(u,26.73,33.38,.38,.56,2.1,steel)
    r.box(u,27.02,34.14,.075,.04,.43,black)
    r.box(u,25.44,34.97,.14,.09,.24,black)
r.box(0,11.75,36.08,29.75,23.5,.16,glass)
r.box(0,1,36.58,29.7,2,.84,iron)
for i in range(6):
    r.box((i-2.5)*4.8,1,37.01,4.24,1.05,.05,shadow)
r.box(0,12.65,37.15,8.55,20.8,.45,iron)
for u in (-4.16,4.16):
    r.box(u,12.65,37.5,.23,20.8,.28,iron)
for u in (-9.56,9.56):
    for y in (7.6,17.75):
        r.disc(u,y,36.16,2.69,.39,steel,True)
        r.disc(u,y,36.55,2.43,.33,black,True)
        for i in range(6):
            t = i*math.tau/6
            a,b = math.cos(t),math.sin(t)
            r.solid([(u+a*l-b*w,y+b*l+a*w,37.21) for l,w in
                     ((1.48,-.14),(5,-.14),(5,.14),(1.48,.14))],(0,0,.44),iron)
    for x in (u-4.98,u+4.98):
        r.box(x,12.65,36.91,.34,20.8,1.5,iron)
    for i in range(9):
        y=2.5+i*2.54
        for sign in (-1,1):
            r.box(u+sign*3.56,y,37.43,2.7,.31,.44,iron)
    for y in (2.5,12.65,22.8):
        r.box(u,y,37.43,9.65,.32,.44,iron)
r.save()

# Microwave: right-hand keypad and handle as viewed from the kitchen.
m = Unit('GE | Over-range microwave', .215, 14.99)
top = 1.955/INCH-.08
h = top-8.15
m.box(0,7.65,h,29.75,15.3,16.3,iron)
m.box(0,15.94,h,29.75,1.28,16.3)
m.box(-2.08,16.61,h-.28,24.06,.08,10.52,glass)
m.box(-2.62,16.67,h-.9,18.25,.06,5.8,black)
m.box(10.04,16.62,h,.115,.12,16.3,shadow)
m.box(12.12,16.62,h-.28,3.99,.1,10.52,iron)
m.box(12.12,16.71,h+3.65,3.16,.09,1.36,shadow)
m.digits(12.12,16.77,h+3.65,'7:19')
m.badge(0,16.58,h+6.58)
m.pull(9.03,16.65,h-.26,10.47,1.04,True)
for row in range(10):
    for i in range(3):
        m.box(12.12+(i-1)*1.08,16.69,h+2.24-row*.77,.24 if row in (2,3,4) else .61,.024,.087,letters)
for z in (1.87,.98,-1.42,-2.96,-3.76):
    m.box(12.12,16.69,h+z,3.28,.02,.033,steel)
m.save()

# Island opening is slightly narrower at the end cheek than nominal 24 inches.
d = Unit('GE | Dishwasher', 1.961, (13.30+14.51-24*INCH)/2, -1)
d.box(0,-12.1,17.06,23.45,21.8,34.12,iron)
d.box(0,-.6,18.44,23.45,1.2,31.36)
d.box(0,.02,33.47,.61,.06,.16,black)
d.pull(0,0,31.9,21.95,1.21)
d.badge(0,0,7.9)
d.save()

# French doors with a real recessed water/ice pocket and bottom freezer.
f = Unit('GE | French-door refrigerator', .223, 14.99-91*INCH)
f.box(0,13,35,35.65,26,70,iron)
f.box(0,27.48,11.72,35.65,2.96,22.88)
f.pull(0,28.96,20.51,30.4,1.45)
f.box(8.97,27.48,46.91,17.71,2.96,46.14)
for a,b,l,t in ((-17.825,-.115,23.84,29.2),(-17.825,-.115,40.24,69.98),
                (-17.825,-14.12,29.2,40.24),(-4.36,-.115,29.2,40.24)):
    f.box((a+b)/2,27.48,(l+t)/2,b-a,2.96,t-l)
f.box(-9.24,26.09,34.72,9.76,.18,11.04,iron)
f.box(-9.24,27.53,29.36,9.74,2.98,.32,black)
f.box(-9.24,27.5,39.7,9.74,2.8,1.04,iron)
f.box(-9.24,26.76,35.99,2.04,.5,6.44,steel)
f.box(-9.24,29.01,42.93,9.76,.14,5.38,steel)
for x in (-12.2,-9.24,-6.28):
    for z in (41.5,42.53,43.56):
        f.box(x,29.1,z,1.05,.05,.095,iron)
for x in (-1.44,1.44):
    f.pull(x,28.96,47.03,39.42,1.45,True)
f.badge(13,28.96,66.66)
f.save()
bpy.context.view_layer.update()
