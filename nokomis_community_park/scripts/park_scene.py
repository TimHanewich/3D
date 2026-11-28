"""Nokomis Community Park | hand-traced Blender blockout (Blender 3.6 / 4.x).
Run in Blender's Text Editor. Creates a separate scene; never clears your work.
Plan coordinates below are pixels in the supplied 1274 x 668 overhead view:
right = +X, up = +Y. Heights are metres. No images or add-ons required.
"""
import bpy
import math as m
import random
from mathutils import Vector

S = 0.32  # metres / map pixel, estimated from the parking bays; not surveyed
rng = random.Random(41)
scene = bpy.data.scenes.new('Nokomis | field study')
if bpy.context.window:
    bpy.context.window.scene = scene
scene.unit_settings.system = 'METRIC'
materials = []
def paint(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    materials.append(mat)
    return len(materials)-1

grass = paint('Mown turf', (.23,.29,.10))
sand = paint('Sand and leaf litter', (.38,.31,.19))
walk = paint('Sun-bleached concrete', (.69,.65,.54))
road = paint('Asphalt', (.13,.14,.15))
white = paint('Chalk and pale metal', (.85,.83,.76))
steel = paint('Forest green steel', (.055,.105,.085))
wood = paint('Weathered timber', (.25,.15,.075))
roof = paint('Galvanized roof', (.64,.68,.68))
clay = paint('Clay tile', (.43,.20,.12))
blue = paint('Court blue', (.14,.20,.32))
courtgreen = paint('Court surround', (.17,.29,.24))
water = paint('Tidal water', (.10,.25,.27))
soil = paint('Garden soil', (.14,.095,.055))
leaves = [paint('Canopy %d'%i,c) for i,c in enumerate([(.09,.19,.075),(.14,.25,.10),(.20,.29,.115),(.105,.23,.135)])]
# Batch by feature: trees and paint stripes need not be thousands of objects.
V,F,I=[],[],[]
def point(x,y,z): return ((x-580)*S,(320-y)*S,z)
def piece(v,f,mat):
    n=len(V); V.extend(point(*p) for p in v)
    F.extend(tuple(n+i for i in face) for face in f); I.extend([mat]*len(f))
def flush(name):
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(V,[],F); mesh.update()
    obj=bpy.data.objects.new(name,mesh); scene.collection.objects.link(obj)
    used=sorted(set(I)); slots={k:j for j,k in enumerate(used)}
    for k in used: mesh.materials.append(materials[k])
    mesh.polygons.foreach_set('material_index',[slots[k] for k in I]); V.clear(); F.clear(); I.clear()
    return obj

def flat(pts,z,mat):
    # In map coordinates clockwise outlines have downward normals in Blender.
    area=sum(x*b-y*a for (x,y),(a,b) in zip(pts,pts[1:]+pts[:1]))
    if area>0: pts=pts[::-1]
    piece([(x,y,z) for x,y in pts],[tuple(range(len(pts)))],mat)
def rect(x,y,w,d,z,mat): flat([(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)],z,mat)
def box(x,y,w,d,z,h,mat):
    p=[(x-w/2,y+d/2),(x+w/2,y+d/2),(x+w/2,y-d/2),(x-w/2,y-d/2)]
    piece([(a,b,t) for t in (z,z+h) for a,b in p],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],mat)
def strip(pts,width,z,mat):
    # Joined ribbon with mitered bends (width in map pixels).
    sides=[]
    for i,(x,y) in enumerate(pts):
        norms=[]
        for j in (i-1,i):
            if 0<=j<len(pts)-1:
                a,b=pts[j]; c,d=pts[j+1]; L=m.hypot(c-a,d-b); norms.append(((b-d)/L,(c-a)/L))
        u=sum(n[0] for n in norms); v=sum(n[1] for n in norms); k=width/(2*(u*norms[0][0]+v*norms[0][1]))
        sides.append(((x+k*u,y+k*v),(x-k*u,y-k*v)))
    for (a,b),(c,d) in zip(sides,sides[1:]): flat([a,b,d,c],z,mat)

# Continuous ground: smooth, shallow swale through the south half of the lawn.
# Feather the relief before reaching the perimeter paths, which lie at datum.
def gauss(x,y,a,b,w,d): return m.exp(-((x-a)/w)**2-((y-b)/d)**2)
def height(x,y): return -1.05*gauss(x,y,660,392,76,52)
xs=list(range(-40,1321,8)); ys=list(range(-36,733,8)); colors=[]
for y in ys:
    for x in xs:
        V.append(point(x,y,height(x,y)))
        dry=gauss(x,y,680,397,106,63); fleck=.022*m.sin(.048*x+.4*m.sin(.05*y))+.012*rng.uniform(-1,1)
        colors.extend((.215+.19*dry+fleck,.265+.072*dry+fleck,.087+.082*dry+fleck,1))
n=len(xs)
for j in range(len(ys)-1):
    for i in range(n-1):
        k=j*n+i; F.append((k,k+n,k+n+1,k+1)); I.append(grass)
ground=flush('01 | Lawn and shallow swale'); attr=ground.data.color_attributes.new(name='Turf',type='FLOAT_COLOR',domain='POINT'); attr.data.foreach_set('color',colors)
mat=materials[grass]; mat.use_nodes=True; nodes=mat.node_tree.nodes; links=mat.node_tree.links
vc=nodes.new('ShaderNodeVertexColor'); vc.layer_name='Turf'; bs=nodes.get('Principled BSDF'); links.new(vc.outputs['Color'],bs.inputs['Base Color'])
noise=nodes.new('ShaderNodeTexNoise'); tex=nodes.new('ShaderNodeTexCoord'); links.new(tex.outputs['Object'],noise.inputs['Vector']); noise.inputs['Scale'].default_value=8
bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.15; bump.inputs['Distance'].default_value=.035; links.new(noise.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs['Normal'],bs.inputs['Normal'])

flat([(958,732),(962,620),(975,552),(1005,502),(1050,464),(1115,433),(1200,404),(1320,380),(1320,732)],.025,water)
strip([(774,-36),(801,104),(836,281),(875,463),(903,588),(935,732)],13,.05,road)
strip([(988,-36),(1007,83),(1025,199),(1053,292),(1103,347)],17,.05,road)
strip([(39,-36),(23,91),(1,225),(-25,282)],15,.05,road)
flat([(14,363),(82,270),(126,245),(391,245),(391,400),(258,400),(254,369),(96,367)],.07,road)
for y,start,stop in [(254,175,377),(302,125,357),(344,111,359),(385,265,350)]:
    for x in range(start,stop,8):
        rect(x,y,.6,15,.085,white)
        if rng.random()<.21: box(x+4,y,5,12,.09,1.25,rng.choice([roof,white,steel,clay]))
for x in (135,202,276,341): rect(x,299,13,26,.10,courtgreen)
flush('02 | Water, roads and west parking')
paths=[([(70,237),(151,237),(179,243),(357,243),(387,253),(458,288),(465,300)],6), ([(158,156),(157,202),(155,259)],5), ([(161,163),(253,178),(325,188),(329,207),(349,224),(380,239)],6), ([(322,57),(316,97),(320,117),(334,135),(344,162)],5), ([(327,136),(421,126),(522,118),(624,116),(742,106),(801,102)],7), ([(742,106),(761,210),(780,309),(802,407),(820,479),(839,554),(841,574),(832,590),(806,600)],6), ([(901,581),(850,593),(800,602),(684,605),(573,604),(491,595),(420,583)],6), ([(391,250),(393,368),(388,402),(399,473),(409,534),(419,604),(428,631),(452,650),(468,659)],6), ([(393,364),(408,362),(450,337),(470,324)],7), ([(808,438),(789,443),(771,455),(757,475),(750,499),(756,509),(771,513),(797,506),(823,492)],5)]
for pts,w in paths: strip(pts,w,.12,walk)
flush('03 | Perimeter walks and pavilion spurs')

def shelter(x,y,w,d,eave,closed=False,top=roof):
    rect(x,y,w+4,d+4,.16,walk)
    if closed: box(x,y,w-3,d-3,.16,eave-.16,walk)
    else:
        for xx in (-w*.42,w*.42):
            for yy in (-d*.43,0,d*.43): box(x+xx,y+yy,.8,.8,.16,eave-.16,steel)
        for yy in (-d*.25,d*.25):
            box(x,y+yy,3,7,.76,.11,wood)
            for dx in (-2.5,2.5): box(x+dx,y+yy,1,7,.43,.1,wood)
            for dy in (-2,2): box(x,y+yy+dy,4,.8,.16,.60,steel)
    p=[(x-w/2,y+d/2,eave),(x+w/2,y+d/2,eave),(x+w/2,y-d/2,eave),(x-w/2,y-d/2,eave),(x,y+d/2,eave+w*S*.17),(x,y-d/2,eave+w*S*.17)]
    piece(p,[(0,4,5,3),(4,1,2,5),(0,1,4),(3,5,2)],top)
shelter(474,311,24,48,2.65); shelter(501,68,53,78,3.8); shelter(700,91,13,19,2.4); shelter(779,486,17,22,2.5)
shelter(155,138,78,80,4,True); shelter(346,184,31,35,2.8,True)
for x,y in [(894,16),(947,75),(955,170),(940,242),(944,315),(1004,414),(1085,133),(1110,194),(1132,333),(1210,119),(1238,217)]: shelter(x,y,35,43,3,True,rng.choice([roof,clay,white]))
flush('04 | Picnic shelters, park buildings and neighborhood')
# Court coordinates have a slight skew relative to the image edges.
def court(x,y,w,d):
    def xy(a,b): return (x+a-.10*b,y+b+.10*a)
    flat([xy(a*w,b*d) for a,b in [(-.62,-.64),(.62,-.64),(.62,.64),(-.62,.64)]],.10,courtgreen)
    corners=[xy(a*w,b*d) for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]; flat(corners,.12,blue)
    for i in range(4): strip([corners[i],corners[(i+1)%4]],.6,.14,white)
    for b in (-.27,.27): strip([xy(-w*.5,b*d),xy(w*.5,b*d)],.55,.14,white)
    strip([xy(0,-d*.27),xy(0,d*.27)],.55,.14,white)
    a,b=xy(-w*.56,0),xy(w*.56,0); piece([(*a,.20),(*b,.20),(*b,1.04),(*a,1.04)],[(0,1,2,3)],steel)
for x in (249,295): court(x,27,34,74)
for x,y in [(380,18),(412,20),(444,23),(408,86),(441,90)]: court(x,y,21,40)
rect(311,456,108,107,.07,soil)
for x in range(268,359,13):
    for y in range(413,506,15):
        box(x,y,9,11,.08,.23,wood); rect(x,y,7.5,9.5,.32,rng.choice([soil]+leaves))
rect(622,144,43,34,.10,sand)
for x in (609,620,631):
    for y in (138,149): box(x,y,.8,.8,.12,2.15,steel)
    box(x,143.5,.7,12,2.22,.08,steel)
flush('05 | Courts, garden plots and workout bars')

# Low-poly branching silhouettes; leave the central flight lawn unobstructed.
def limb(p,q,r,s):
    a,b=Vector(point(*p)),Vector(point(*q)); axis=(b-a).normalized(); u=axis.cross(Vector((0,1,0))).normalized(); v=axis.cross(u); k=len(V)
    for ctr,rad in ((a,r),(b,s)):
        for i in range(6):
            t=i*m.tau/6; V.append(tuple(ctr+rad*(m.cos(t)*u+m.sin(t)*v)))
    for i in range(6): F.append((k+i,k+(i+1)%6,k+6+(i+1)%6,k+6+i)); I.append(wood)
def crown(x,y,z,r,mat):
    verts=[]; faces=[]; steps=9
    for zz,rr in [(-.85,.36),(-.37,.92),(.16,1),(.63,.69),(.84,.20)]:
        for i in range(steps):
            a=-i*m.tau/steps; f=r*rr*rng.uniform(.83,1.15); verts.append((x+f*m.cos(a),y+f*m.sin(a),z+r*S*(zz+rng.uniform(-.08,.08))))
    for j in range(4):
        for i in range(steps):
            a=j*steps+i; b=j*steps+(i+1)%steps; faces.append((a,b,b+steps,a+steps))
    faces.extend([tuple(reversed(range(steps))),tuple(range(36,45))]); piece(verts,faces,mat)
def tree(x,y,h,span):
    z=height(x,y); limb((x,y,z),(x+1,y,z+h*.64),h*.043,h*.023); shade=rng.choice(leaves)
    for i in range(3):
        a=i*m.tau/3+rng.uniform(-.35,.35); dx=span*.47*m.cos(a); dy=span*.47*m.sin(a); t=z+h*rng.uniform(.63,.84)
        limb((x+.6,y,z+h*.38),(x+dx,y+dy,t),h*.026,.07); crown(x+dx,y+dy,t,span*rng.uniform(.60,.82),shade)
for x,y,r in [(487,364,22),(515,365,14),(573,395,20),(538,472,19),(579,481,18),(680,467,24),(688,500,16),(765,526,16),(799,539,18),(596,149,20),(615,169,13),(364,153,13),(209,186,10),(570,41,15),(670,42,15)]: tree(x,y,r*.39,r)
for y in range(-24,721,14):
    for off in (-19,19): tree(780+.207*y+off+rng.uniform(-5,5),y+rng.uniform(-5,5),rng.uniform(5,10),rng.uniform(10,18))
for cx,cy,w,d,num in [(160,453,160,88,26),(310,536,135,50,16),(610,613,108,30,15),(78,69,68,150,22),(51,392,110,33,16),(1100,410,140,40,10),(470,515,90,24,6)]:
    for _ in range(num): tree(cx+rng.uniform(-w/2,w/2),cy+rng.uniform(-d/2,d/2),rng.uniform(5,10),rng.uniform(11,21))
flush('06 | Oak islands and perimeter canopy')

world=bpy.data.worlds.new('Coastal daylight'); scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(.53,.70,.90,1); bg.inputs[1].default_value=.65
light=bpy.data.lights.new('Late morning','SUN'); light.energy=3; light.angle=m.radians(5)
sun=bpy.data.objects.new('Late morning',light); scene.collection.objects.link(sun); sun.rotation_euler=(.55,-.48,-.4)
def camera(name,loc,target,lens):
    data=bpy.data.cameras.new(name); obj=bpy.data.objects.new(name,data); scene.collection.objects.link(obj); obj.location=loc; obj.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); data.lens=lens; data.clip_end=1200; return obj
plan=camera('Map | compare with overhead',point(637,334,260),point(637,334,0),40); plan.rotation_euler=(0,0,0); plan.data.type='ORTHO'; plan.data.ortho_scale=1274*S
camera('Field | picnic shelter to east walk',point(490,320,2.2),point(765,290,2),19)
scene.camera=camera('Overview | across south grove',point(695,1070,141),point(565,268,0),30)
scene.render.resolution_x=1528; scene.render.resolution_y=802; scene.render.resolution_percentage=100
scene.display.shading.color_type='MATERIAL'
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active; sp.clip_end=1500; sp.shading.color_type='MATERIAL'; sp.region_3d.view_perspective='CAMERA'; sp.overlay.show_overlays=False
print('Nokomis ready. Numpad 0: camera view. Numpad 7: top view. Save As to keep the model.')
