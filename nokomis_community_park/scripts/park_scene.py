"""Nokomis Community Park | hand-traced Blender blockout (Blender 3.6 / 4.x).
Run in Blender's Text Editor. Creates a separate scene; never clears your work.
Plan coordinates below are pixels in the supplied 1274 x 668 overhead view:
right = +X, up = +Y. Heights are metres. No images or add-ons required.
"""
import bpy
import math as m
import random
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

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
    # glTF exports the Principled shader inputs, not the viewport swatch.
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Roughness'].default_value = .8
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
def paved_union(outlines,z,mat):
    # Split at path crossings, then keep each covered triangle just once.
    # Work in map pixels; flat() handles scale and the map's reversed Y axis.
    verts=[]; faces=[]
    for outline in outlines:
        start=len(verts)
        verts.extend(Vector(p) for p in outline)
        faces.append(tuple(range(start,len(verts))))
    coords,_,triangles,_,_,sources=delaunay_2d_cdt(verts,[],faces,1,1e-6)
    for tri,covered in zip(triangles,sources):
        if covered: flat([tuple(coords[i]) for i in tri],z,mat)

def strip(pts,width,z,mat,outlines=None):
    # Joined ribbon with mitered bends (width in map pixels).
    sides=[]
    for i,(x,y) in enumerate(pts):
        norms=[]
        for j in (i-1,i):
            if 0<=j<len(pts)-1:
                a,b=pts[j]; c,d=pts[j+1]; L=m.hypot(c-a,d-b); norms.append(((b-d)/L,(c-a)/L))
        u=sum(n[0] for n in norms); v=sum(n[1] for n in norms); k=width/(2*(u*norms[0][0]+v*norms[0][1]))
        sides.append(((x+k*u,y+k*v),(x-k*u,y-k*v)))
    for (a,b),(c,d) in zip(sides,sides[1:]):
        if outlines is None: flat([a,b,d,c],z,mat)
        else: outlines.append([a,b,d,c])

# Continuous ground: smooth, shallow swale through the south half of the lawn.
# Feather the relief before reaching the perimeter paths, which lie at datum.
def gauss(x,y,a,b,w,d): return m.exp(-((x-a)/w)**2-((y-b)/d)**2)
def height(x,y):
    # Broad, nearly level basin with a distinct mown bank.
    if not (430<x<811 and 120<y<560): return 0.0
    inside=False; dist=144.0
    for a,b,u,v,L in basin_edges:
        if (b>y)!=(b+v>y) and x<a+(y-b)*u/v: inside=not inside
        dx=x-a; dy=y-b
        f=max(0,min(1,(dx*u+dy*v)/L))
        dist=min(dist,(dx-f*u)**2+(dy-f*v)**2)
    if not inside: return 0.0
    t=m.sqrt(dist)/12
    return -(.42+.46*gauss(x,y,680,405,134,103))*t*t*(3-2*t)

# Upper bank traced from annotated 960 x 734 image, relative to pavilion.
rim=[(618,78),(617,56),(623,49),(640,50),(656,61),(675,120),(687,163),(694,218),(708,268),(720,337),(740,398),(745,442),(742,458),(730,471),(690,491),(680,502),(674,528),(666,543),(644,565),(634,567),(628,556),(621,514),(612,490),(583,479),(570,481),(551,497),(548,507),(553,549),(571,574),(572,592),(566,612),(540,609),(505,584),(480,552),(463,522),(449,512),(429,511),(381,520),(337,534),(295,541),(273,538),(254,524),(251,510),(255,495),(273,475),(288,464),(308,463),(359,481),(384,481),(430,474),(468,474),(482,467),(490,444),(486,416),(481,402),(466,379),(451,374),(440,357),(445,346),(458,337),(488,326),(540,324),(640,326),(662,322),(649,280),(645,250),(644,182),(630,132)]
basin=[(474+.74*(a-304),311+.76*(b-292)) for a,b in rim]
basin_edges=[(a,b,c-a,d-b,(c-a)**2+(d-b)**2) for (a,b),(c,d) in zip(basin,basin[1:]+basin[:1])]
xs=list(range(-40,1321,3)); ys=list(range(-366,733,3)); colors=[]
turf_rng=random.Random(342)
for y in ys:
    for x in xs:
        V.append(point(x,y,height(x,y)))
        dry=gauss(x,y,680,397,106,63); fleck=.022*m.sin(.048*x+.4*m.sin(.05*y))+.012*rng.uniform(-1,1)
        wet=max(0,-height(x,y)); bare=max(0,turf_rng.random()-.72)*(1+dry)
        straw=gauss(x,y,596,-34,145,144)*(.75+.25*m.sin(.19*x+.8*m.sin(.17*y)))
        colors.extend((.36-.17*wet+fleck+bare*.4+.13*straw,.34-.045*wet+fleck+bare*.26+.014*straw,.14-.07*wet+bare*.42+.09*straw,1))
n=len(xs)
for j in range(len(ys)-1):
    for i in range(n-1):
        k=j*n+i; F.append((k,k+n,k+n+1,k+1)); I.append(grass)
ground=flush('01 | Lawn and shallow swale'); attr=ground.data.color_attributes.new(name='Turf',type='FLOAT_COLOR',domain='POINT'); attr.data.foreach_set('color',colors)
# A direct color attribute keeps the lawn variation exportable as glTF vertex colors.
nodes=materials[grass].node_tree.nodes; links=materials[grass].node_tree.links
vc=nodes.new('ShaderNodeVertexColor'); vc.layer_name='Turf'
links.new(vc.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])

flat([(958,732),(962,620),(975,552),(1005,502),(1050,464),(1115,433),(1200,404),(1320,380),(1320,732)],.025,water)
strip([(774,-36),(801,104),(836,281),(875,463),(903,588),(935,732)],13,.05,road)
strip([(988,-36),(1007,83),(1025,199),(1053,292),(1103,347)],17,.05,road)
strip([(39,-36),(23,91),(1,225),(-25,282)],15,.05,road)
flat([(14,363),(82,270),(126,245),(391,245),(391,400),(258,400),(254,369),(96,367)],.07,road)
for y,start,stop in [(254,175,377),(302,125,357),(344,111,359),(385,265,350)]:
    for x in range(start,stop,8):
        rect(x,y,.6,15,.085,white)
        # Preserve the original random sequence for buildings and vegetation.
        if rng.random()<.21: rng.randrange(4)
for x in (135,202,276,341): rect(x,299,13,26,.10,courtgreen)
# Narrow west parking lane, angled stalls and links to the street.
flat([(37,27),(82,34),(57,229),(52,241),(39,253),(9,257),(12,230)],.07,road)
strip([(28,54),(48,57),(66,64)],13,.072,road)
strip([(-6,240),(14,242),(34,242)],15,.073,road)
for j in range(20):
    x=36-j*1.15; y=44+j*9
    strip([(x,y),(x+14,y+8)],.52,.086,white)
strip([(82,34),(57,229),(52,241),(39,253)],1.3,.102,walk)
flush('02 | Water, roads and west parking')
paths=[([(55,235),(151,235),(161,236),(174,241),(184,242),(355,241),(374,244),(393,254),(458,287),(465,300)],6), ([(153,164),(151,211),(150,259)],5), ([(181,164),(320,184),(321,199),(325,208),(335,216),(356,226),(374,244)],7), ([(333,-21),(322,57),(316,96),(317,108),(320,117),(327,126),(331,136),(333,151),(332,164)],7), ([(331,132),(344,130),(370,130),(421,126),(522,118),(624,116),(742,106),(801,102)],7), ([(742,106),(761,210),(780,309),(802,407),(820,479),(839,554),(841,574),(832,590),(806,600)],6), ([(901,581),(850,593),(800,602),(684,605),(573,604),(491,595),(420,583)],6), ([(391,250),(393,368),(388,402),(399,473),(409,534),(419,604),(428,631),(452,650),(468,659)],6), ([(393,364),(408,362),(450,337),(470,324)],7), ([(808,438),(789,443),(771,455),(757,475),(750,499),(756,509),(771,513),(797,506),(823,492)],5)]
shell=paint('Compacted shell',(.78,.72,.61))
walk_outlines=[]
for i,(pts,w) in enumerate(paths):
    if i not in (5,6,7,9):
        strip(pts,w,.12,walk,walk_outlines); continue
    prev=None
    for (x,y),(a,b) in zip(pts,pts[1:]):
        L=m.hypot(a-x,b-y); count=m.ceil(L/2)
        for j in range(0 if prev is None else 1,count+1):
            p=x+(a-x)*j/count; q=y+(b-y)*j/count
            edge=[]
            for side in (-1,1):
                k=side*(w*.5+turf_rng.uniform(-.28,.28))/L
                u=p+(y-b)*k; v=q+(a-x)*k
                edge.append((u,v,height(u,v)+.035))
            if prev: piece(prev+edge,[(0,1,3,2)],shell)
            prev=edge
# West aerial: paths tied to the existing court fences and parking rows.
west_walks=[
    (5,[(99,235),(115,235),(118,239),(104,258)]),
    (6,[(190,164),(197,120),(196,105),(193,99),(194,94),(205,87),(210,77),(211,66),(216,57),(224,-25),(228,-34),(334,-23),(364,-19)]),
    (5,[(209,66),(219,76),(318,86)]),
    (5,[(210,71),(204,64),(176,58),(148,55)]),
    (7,[(325,36),(355,41),(380,46),(395,51),(391,60),(385,107),(381,118),(375,125),(365,130)]),
    (6,[(355,3),(351,41)]),
    (5,[(333,151),(340,141),(353,130)]),
    (5,[(318,183),(321,162),(332,159)])]
for width,line in west_walks: strip(line,width,.12,walk,walk_outlines)
for outline in [
    [(329,-24),(364,-20),(356,42),(320,37)],
    [(385,109),(453,116),(454,127),(365,133),(378,121)],
    [(322,119),(336,127),(353,129),(330,151)],
    [(172,104),(198,107),(201,119),(193,171),(168,168)],
    [(316,201),(323,157),(360,161),(357,209)],
    [(162,238),(183,240),(183,259),(174,259),(174,246)]]:
    walk_outlines.append(outline)
strip([(355,3),(359,-76),(473,-65)],5,.12,walk,walk_outlines)
paved_union(walk_outlines,.12,walk)
# Fitness pavilion: 1.6 m concrete spur from the angled walk to the slab.
# Match the south edge of the 7 px walk and rise gently to the apron.
def walk_edge(x): return 118-(x-522)/51+3.5*m.hypot(1,1/51)
piece([(578.5,140,.16),(583.5,140,.16),
       (583.5,walk_edge(583.5),.12),(578.5,walk_edge(578.5),.12)],[(0,1,2,3)],walk)
flush('03 | Perimeter walks and pavilion spurs')

def shelter(x,y,w,d,eave,closed=False,top=roof,sports=False,single=False):
    # Open shelters get their full concrete apron in section 08 only.
    if closed: rect(x,y,w+4,d+4,.16,walk)
    if closed: box(x,y,w-3,d-3,.16,eave-.16,walk)
    else:
        for xx in (-w*.42,w*.42):
            for yy in ((-d*.43,d*.43) if single else (-d*.43,0,d*.43)): box(x+xx,y+yy,.8,.8,.16,eave-.16,wood if single else steel)
        for yy in (() if sports else (0,) if single else (-d*.25,d*.25)):
            for dx in (-1,-.333,.333,1): box(x+dx,y+yy,.64,7,.85,.06,wood)
            for dx in (-2.5,2.5): box(x+dx,y+yy,1,7,.43,.1,wood)
            for dy in (-2,2):
                b=y+yy+dy; box(x,b,6,.32,.34,.09,wood); box(x,b,2.8,.32,.76,.09,wood)
                for side in (-1,1):
                    verts=[(x+side*d+u,b+v,z) for d,z in [(2,.16),(.75,.78)] for u,v in [(-.2,.15),(.2,.15),(.2,-.15),(-.2,-.15)]]
                    piece(verts,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],wood)
    p=[(x-w/2,y+d/2,eave),(x+w/2,y+d/2,eave),(x+w/2,y-d/2,eave),(x-w/2,y-d/2,eave),(x,y+d/2,eave+w*S*.17),(x,y-d/2,eave+w*S*.17)]
    slopes=[(0,4,5,3),(4,1,2,5)]
    if not single:
        piece(p,slopes+[(0,1,4),(3,5,2)],top)
        return
    # GoPro view from the slab: open gables, timber decking and exposed rafters.
    piece(p,slopes,top)
    ridge=eave+w*S*.17
    def pitched(a,b,za,zb,cy,depth,thick):
        verts=[(u,cy+off,z-drop) for drop in (thick,0) for u,off,z in
               [(a,depth/2,za),(b,depth/2,zb),(b,-depth/2,zb),(a,-depth/2,za)]]
        piece(verts,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],wood)
    for a,b,za,zb in [(x-w/2,x,eave,ridge),(x,x+w/2,ridge,eave)]:
        pitched(a,b,za-.01,zb-.01,y,d,.045)
        for j in range(9):
            pitched(a,b,za-.055,zb-.055,y+(d-.24)*(j/8-.5),.24,.14)
    box(x,y,.32,d,ridge-.29,.23,wood)
    for side in (-1,1):
        box(x+side*w*.42,y,.55,d,eave-.22,.17,wood)
        box(x,y+side*d*.43,w-.6,.42,eave-.24,.18,wood)
fitness_pavilion=(581,152,13,14,2.4)  # West of the workout bars
shelter(*fitness_pavilion,single=True)
shelter(474,311,24,48,2.65); shelter(501,68,53,78,3.8, sports=True); shelter(700,91,13,19,2.4); shelter(779,486,17,22,2.5)
# West buildings: footprints traced from the overhead, elevations estimated.
stucco=paint('Warm stucco',(.72,.66,.51))
slate=paint('Pewter roof',(.36,.39,.42))
glass=paint('Shaded glazing',(.065,.125,.15))
def west_building(x,y,w,d,e,rise,angle,top):
    start=len(V)
    box(x,y,w-3,d-3,0,e,stucco)
    box(x,y,w,d,e-.14,.14,white)
    a,b=w/2,d/2; u=max(0,a-b); v=max(0,b-a)
    corners=[(x-a,y+b,e),(x+a,y+b,e),(x+a,y-b,e),(x-a,y-b,e)]
    if a==b:
        piece(corners+[(x,y,e+rise)],[(i,(i+1)%4,4) for i in range(4)],top)
    else:
        faces=[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)] if u else [(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)]
        piece(corners+[(x-u,y+v,e+rise),(x+u,y-v,e+rise)],faces,top)
    for side in (-1,1):
        for f in (-.28,.28):
            box(x+f*w,y+side*(b-1.5),5,.24,1.03,1.16,glass)
            box(x+side*(a-1.5),y+f*d,.24,5,1.03,1.16,glass)
    for dx,dy in [(a-1.5,0),(0,b-1.5)]:
        box(x+dx,y+dy,.32 if dx else 5,5 if dx else .32,.13,2.26,steel)
    # Rotate just this wing about its own centre, in map coordinates.
    ox,oy,_=point(x,y,0); c,s=m.cos(angle),m.sin(angle)
    for i in range(start,len(V)):
        px,py,z=V[i]; dx=px-ox; dy=py-oy
        V[i]=(ox+c*dx+s*dy,oy-s*dx+c*dy,z)
west_building(126,131,43,93,4.2,2.15,.14,slate)
west_building(157,135,69,67,3.96,2.85,.14,roof)
west_building(340,188,35,33,2.96,1.48,.13,roof)
west_building(342,168,27,15,2.78,.72,.13,slate)
# Playground west of tennis: edged play surface and peaked fabric shades.
play=[(125,-41),(209,-52),(220,-37),(208,62),(171,55),(115,28)]
flat(play,.08,paint('Play surface',(.46,.27,.18)))
strip(play+[play[0]],1,.105,wood)
shadecloth=paint('Blue grey shade cloth',(.23,.27,.40))
for x,y,r,h in [(205,-33,10,3.1),(173,5,14,3.6),(185,39,15,3.45),(133,-1,6,2.6)]:
    pts=[(x+r*m.cos(i*m.tau/3+.4),y+r*m.sin(i*m.tau/3+.4),h) for i in range(3)]
    for a,b,z in pts: box(a,b,.48,.48,.08,z-.08,steel)
    piece(pts+[(x,y,h+r*.09)],[(0,3,1),(1,3,2),(2,3,0)],shadecloth)
# Narrow covered seating between the court banks.
for x in (337,348):
    for y in (-9,23): box(x,y,.55,.55,.13,2.29,steel)
    box(x,7,1.3,29,.54,.09,wood)
box(342.5,7,15,36,2.42,.17,slate)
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
mulch=paint('Fitness wood chips',(.235,.145,.085))
rect(622,144,43,34,.10,mulch)
flush('05 | Courts, garden plots and workout bars')

# Low-poly branching silhouettes; leave the central flight lawn unobstructed.
def limb(p,q,r,s):
    a,b=Vector(point(*p)),Vector(point(*q)); axis=(b-a).normalized(); u=axis.cross(Vector((0,1,0))).normalized(); v=axis.cross(u); k=len(V)
    for ctr,rad in ((a,r),(b,s)):
        for i in range(6):
            t=i*m.tau/6; V.append(tuple(ctr+rad*(m.cos(t)*u+m.sin(t)*v)))
    for i in range(6): F.append((k+i,k+(i+1)%6,k+6+(i+1)%6,k+6+i)); I.append(wood)
def crown(x,y,z,r,mat,flatten=1):
    verts=[]; faces=[]; steps=9
    for zz,rr in [(-.85,.36),(-.37,.92),(.16,1),(.63,.69),(.84,.20)]:
        for i in range(steps):
            a=-i*m.tau/steps; f=r*rr*rng.uniform(.83,1.15); verts.append((x+f*m.cos(a),y+f*m.sin(a),z+r*S*flatten*(zz+rng.uniform(-.08,.08))))
    for j in range(4):
        for i in range(steps):
            a=j*steps+i; b=j*steps+(i+1)%steps; faces.append((a,b,b+steps,a+steps))
    faces.extend([tuple(reversed(range(steps))),tuple(range(36,45))]); piece(verts,faces,mat)
# Photo-study trees. Horizontal offsets below are metres, not map pixels.
bark=paint('Fissured grey bark',(.18,.135,.105))
def field_tree(x,y,h,r,pine=False,sparse=False):
    global rng
    saved=rng; rng=random.Random(round(x*113+y*701))
    rand=rng.uniform
    def step(p,a,d,dz): return (p[0]+d*m.cos(a)/S,p[1]+d*m.sin(a)/S,p[2]+dz)
    def branch(p,q,w,t):
        start=len(I); limb(p,q,w,t); I[start:]=[bark]*(len(I)-start)
    base=(x,y,height(x,y)-.04); a=rand(0,m.tau)
    w=h*(.021 if pine else .033)
    foot=step(base,a,.03,.54); branch(base,foot,w*1.55,w)
    fork=step(foot,a,h*.034,h*(.43 if pine else .17)-.54)
    branch(foot,fork,w,w*.84)
    leader=fork
    for j in range(5):
        tip=step(leader,a+rand(-1.4,1.4),rand(.15,.53),h*(.098 if pine else .143))
        branch(leader,tip,w*(.84-.15*j),w*(.69-.15*j))
        for k in range(2 if pine else 3):
            angle=a+j*2.4+k*2.98+rand(-.3,.3)
            reach=r*rand(.65,1.05)*(1-.14*max(0,j-2))
            rise=h*(rand(.01,.09) if pine else rand(.18,.34))*(1-j*.17)
            elbow=step(leader,angle+.27,reach*.42,rise*.61)
            end=step(elbow,angle-.21,reach*.35,rise*.39)
            branch(leader,elbow,w*(.45-.07*j),.068); branch(elbow,end,.073,.038)
            for n in range(5):
                p=elbow if n==0 else end
                b=angle+rand(-1.35,1.35); bare=rng.random()<(.44 if sparse else .13)
                q=step(p,b,rand(.13,.32)*reach,rand(-.85,.1) if bare else rand(.16,.72))
                branch(p,q,.042,.017)
                for side in (-1,1):
                    t=step(q,b+side*.82,rand(.23,.65),rand(-.28,.45)); branch(q,t,.019,.006)
                    if not bare:
                        size=rand(.34,.71) if pine else rand(.48,.94)
                        crown(*t,size/S,rng.choice(leaves),.61)
        leader=tip
    rng=saved

def tree(x,y,h,span):
    if (x,y) in [(570,41),(670,42),(596,149),(615,169)]:
        field_tree(x,y,14 if x==570 else 10.5,5.3 if x==570 else 6.2,x==570,x==670)
        return
    z=height(x,y); limb((x,y,z),(x+1,y,z+h*.64),h*.043,h*.023); shade=rng.choice(leaves)
    for i in range(3):
        a=i*m.tau/3+rng.uniform(-.35,.35); dx=span*.47*m.cos(a); dy=span*.47*m.sin(a); t=z+h*rng.uniform(.63,.84)
        limb((x+.6,y,z+h*.38),(x+dx,y+dy,t),h*.026,.07); crown(x+dx,y+dy,t,span*rng.uniform(.60,.82),shade)
for x,y,r in [(487,364,22),(515,365,14),(573,395,20),(538,472,19),(579,481,18),(680,467,24),(688,500,16),(765,526,16),(799,539,18),(596,149,20),(615,169,13),(364,153,13),(209,186,10),(570,41,15),(670,42,15)]: tree(x,y,r*.39,r)
for y in range(-24,721,14):
    for off in (-19,19): tree(780+.207*y+off+rng.uniform(-5,5),y+rng.uniform(-5,5),rng.uniform(5,10),rng.uniform(10,18))
for cx,cy,w,d,num in [(160,453,160,88,26),(310,536,135,50,16),(610,613,108,30,15),(94,50,18,136,22),(51,392,110,33,16),(1100,410,140,40,10),(470,515,90,24,6)]:
    for _ in range(num): tree(cx+rng.uniform(-w/2,w/2),cy+rng.uniform(-d/2,d/2),rng.uniform(5,10),rng.uniform(11,21))
# West shade trees, keeping the building entrances and paved routes clear.
for x,y,h,r in [(80,135,9,14),(76,154,8,13),(123,54,10,19),(143,68,9,16),
                (160,-12,10,16),(202,180,6,9),(196,199,5,7),(131,219,6,8),
                (78,249,6,9),(348,58,8,13),(360,107,5,7),(377,158,7,11)]:
    tree(x,y,h,r)
flush('06 | Oak islands and perimeter canopy')

# Coastal detail pass. Coordinates remain in the original tracing frame.
rng=random.Random(812)
shore=[(40,732),(168,679),(255,686),(398,705),(486,692),(632,709),(760,696),(868,666),(936,732)]
flat(shore,.022,water)
rect(640,1326,3000,1188,.022,water)
strip([(935,732),(979,934),(1030,1160)],15,.06,road)
strip([(468,659),(476,681),(481,710)],5,.19,wood)
for j in range(110):
    x=rng.uniform(175,865)
    if abs(x-478)<14: continue
    y=next(b+(x-a)*(d-b)/(c-a) for (a,b),(c,d) in zip(shore,shore[1:]) if a<=x<c)
    tree(x,y-rng.uniform(1,21),rng.uniform(3,6),rng.uniform(8,16))
flush('07 | Southern inlet, launch and shoreline scrub')
# Ribbed pavilion roofs and extended concrete aprons.
court_w,court_d=44,76
def sports_slab(x,y,w,d):
    # Frame the court instead of hiding a full concrete face below it.
    def corners(width,depth,z):
        return [(x+i*width/2,y+j*depth/2,z) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
    verts=corners(w,d,-.02)+corners(w,d,.16)+corners(court_w,court_d,.16)+corners(court_w,court_d,.17)
    faces=[(3,2,1,0)]
    for i in range(4):
        j=(i+1)%4
        faces.extend([(i,j,j+4,i+4),(i+4,j+4,j+8,i+8),(i+8,j+8,j+12,i+12)])
    piece(verts,faces,walk)
for x,y,w,d,e in [(474,311,24,48,2.65),(501,68,53,78,3.8),(700,91,13,19,2.4),(779,486,17,22,2.5),fitness_pavilion]:
    if (x,y)==(501,68): sports_slab(x,y,w+4,d+10)
    else: box(x,y,w+4,d+10,-.02,.18,walk)
    box(x,y,.45,d,e+w*S*.17,.065,white)
    for j in range(int(d)):
        b=y-d/2+j+.5
        for side in (-1,1):
            a=x+side*w/2
            piece([(a,b-.05,e+.025),(a,b+.05,e+.025),(x,b+.05,e+w*S*.17+.025),(x,b-.05,e+w*S*.17+.025)],[(0,1,2,3) if side<0 else (3,2,1,0)],white)
flush('08 | Pavilion seams and slabs')
# Skip the former grass patch's random draws so the surrounding scrub stays put.
for _ in range(12500):
    rng.random(); rng.random(); rng.random(); rng.random(); rng.randrange(3)
# Multiscale colour breakup, with separate fine relief for hard surfaces.
# Photo study: approximate landscape and furniture placements.
for x,y in [(784,141),(790,168),(797,195),(804,222),(810,249),(816,276),(822,303),(830,333),(839,365),(846,399)]:
    for j in range(8):
        crown(x+rng.uniform(-5,6),y+rng.uniform(-14,14),1.1,rng.uniform(4,7),rng.choice(leaves))
for x,y in [(761,89),(769,97),(775,87),(781,100),(789,92),(803,184),(817,258),(835,340),(845,397)]:
    h=rng.uniform(4,7); limb((x,y,0),(x+1,y,h),.26,.18)
    for j in range(24):
        a=j*2.4; u=m.cos(a); v=m.sin(a); dz=rng.uniform(-1.8,1.6)
        piece([(x+1,y,h),(x+1+4*u-v,y+4*v+u,h+.6+dz*.45),(x+1+7*u,y+7*v,h+dz),(x+1+4*u+v,y+4*v-u,h+.6+dz*.45)],[(0,1,2,3)],rng.choice(leaves))
for x,y in [(756,226),(762,260),(770,296),(777,330),(785,365),(793,400)]:
    z=height(x,y); limb((x,y,z),(x,y,z+2.5),.055,.025); crown(x,y,z+2.45,2.8,leaves[2])
flush('10 | Palms, scrub and young trees')
for j in range(21):
    y=394+j*8; x=396+(y-394)*.14
    box(x,y,.42,.42,0,1,wood)
    if j<20:
        for z in (.25,.72):
            for k in range(8): box(x+.14*(k+.5),y+k+.5,.22,1.04,z,.14,wood)
flush('11 | Two-rail timber fence')
# GoPro study, facing the north path. Dimensions and spacing estimated.
def tube(p,q,r,mat=steel):
    a,b=Vector(point(*p)),Vector(point(*q)); axis=(b-a).normalized()
    u=axis.orthogonal().normalized(); v=axis.cross(u); k=len(V)
    for ctr in (a,b):
        for i in range(10):
            t=i*m.tau/10; V.append(tuple(ctr+r*(m.cos(t)*u+m.sin(t)*v)))
    faces=[tuple(reversed(range(10))),tuple(range(10,20))]
    for i in range(10):
        j=(i+1)%10; faces.append((i,j,j+10,i+10))
    F.extend(tuple(k+i for i in face) for face in faces); I.extend([mat]*len(faces))
def upright(x,y,h):
    tube((x,y,.10),(x,y,h),.064)
    tube((x,y,h-.075),(x,y,h+.01),.069)
# Overhead monkey bars and lower parallel rails.
for x in (606,610):
    for y in (130,141): upright(x,y,2.68)
    tube((x,130,2.30),(x,141,2.30),.036)
    for y in (147,156): upright(x,y,1.16)
    tube((x,147,1.16),(x,156,1.16),.036)
for j in range(11):
    y=130+j*1.1; tube((606,y,2.30),(610,y,2.30),.023)
# Upright ladder, stepped pull-up bars and low stretch rails.
for x in (619,622): upright(x,142,2.73)
for j in range(8):
    z=.42+j*.29; tube((619,142,z),(622,142,z),.021)
for x in (630,635,640): upright(x,138,2.81)
for x,z in [(630,1.78),(635,2.38),(635,1.02)]:
    tube((x,138,z),(x+5,138,z),.024)
for x,h in [(615,1.12),(620,.83),(625,.58)]:
    for xx in (x,x+4): upright(xx,130,h)
    tube((x,130,h-.15),(x+4,130,h-.15),.026)
# Three pale instruction panels with simplified printed graphics.
ink=paint('Fitness panel print',(.03,.045,.065))
for x,y in [(624,155),(630,153),(636,155)]:
    for xx in (x-2,x+2): upright(xx,y,1.67)
    box(x,y,4,.12,.43,1.14,white)
    box(x,y+.07,2.95,.03,1.45,.045,ink)
    for j in range(5):
        z=.54+j*.18; box(x-1.32,y+.07,.39,.03,z,.105,ink)
        for k in range(2): box(x+.28,y+.07,2.25-.48*k,.03,z+.07*k,.016,ink)
# Timber bench alongside the path, facing the meadow.
for x in (604,609):
    box(x,121,.5,1.3,0,.46,wood); box(x,121.7,.35,.35,.35,.66,wood)
box(606.5,121,6.5,1.35,.46,.08,wood)
for z in (.64,.83): box(606.5,121.55,6.5,.23,z,.17,wood)
for x in (680,685): box(x,123,.46,.46,0,2.15,wood)
box(682.5,123,5,.45,.85,1.2,wood); box(682.5,123.25,4.5,.12,.95,1,blue); box(682.5,123,6,2,2.15,.1,roof)
flush('12 | Fitness ladders and trail board')
# North study: register the new overhead to the pavilion and east walk.
rng=random.Random(162)
def north(u,v): return 501+1.25*(u-489),68+1.30*(v-324)
strip([(706,-366),(744,-181),(774,-36)],13,.05,road)
strip([(951,-366),(988,-36)],17,.05,road)
strip([(15,-366),(51,-200),(39,-36)],15,.05,road)
rect(607,-280,175,89,.055,walk)
for x,y,w,d in [(645,-202,65,33),(599,-336,104,43),(284,-240,78,32),(410,-249,58,29)]:
    box(x,y,w,d,0,4.7,walk); box(x,y,w+3,d+3,4.7,.22,roof)
    for j in (-1,0,1): box(x+j*w*.28,y+d/2,11,.4,.08,3.4,steel)
for j in range(7):
    x=533+j*13; y=-272+5*(j%3)
    box(x,y,9,32,.68,2.8,white); box(x,y,7,27,.32,.36,steel)
    for side in (-4,4): box(x+side,y-10,1.3,6,.06,.8,road)
flush('13 | North service yard and approach roads')
# Missing upper bank of three pickleball courts.
for x,y in [(386,-39),(418,-37),(450,-34)]: court(x,y,21,40)
for x,y in [(363,-69),(470,-59),(352,49),(459,59)]:
    limb((x,y,0),(x,y,8),.115,.075); box(x,y,4,1.4,8,.25,steel)
    box(x,y,3.8,1.3,7.91,.09,white)
# North path is included in the continuous pavement above.
# Chamfered east apron and exposed rafters on the long shelter.
# Meet the sports slab at its east edge (501 + 57/2), without overlap.
flat([(529.5,25.2),(533,28),(537,40),(537,96),(532,111),(529.5,111.625)],.16,walk)
# Slope from the south slab edge to the north edge of the 7 px walk.
def north_walk_edge(x): return 118+(522-x)*8/101-3.5*m.hypot(1,8/101)
piece([(498,112,.16),(498,north_walk_edge(498),.12),
       (504,north_walk_edge(504),.12),(504,112,.16)],[(0,1,2,3)],walk)
for y in (34.46,51,68,85,101.54): box(501,y,46,.65,3.55,.25,steel)
for x in (478.74,523.26): box(x,68,.8,70,3.52,.28,steel)
box(526,73,2,2,.16,.78,wood); box(526,73,2.2,2.2,.94,.08,steel)
flush('14 | North courts, lighting and picnic apron')
# Keep the meadow open between isolated shade trees and the edge scrub.
for u,v,h,r in [(299,194,9,16),(340,194,8,15),(389,197,10,15),(441,182,10,16),(470,201,8,13),(502,252,7,12),(560,178,6,11),(571,208,7,12),(631,226,9,14),(600,275,10,19),(645,305,8,14),(618,330,7,12)]:
    x,y=north(u,v)
    if u==502:
        # Crooked pine immediately beyond the north gable.
        field_tree(x,y,12.7,4.2,True,True)
    elif u==600:
        field_tree(x,y,11.8,6.7,False,True)
        field_tree(x-8,y-3,9.6,4.1,False,True)
    elif u==571:
        for j in range(7):
            a=j*2.4; p=(x+3*m.cos(a),y+3*m.sin(a),2.45+.35*m.sin(j))
            limb((x+m.cos(a),y+m.sin(a),0),p,.062,.024); crown(*p,3.6,leaves[j%4])
    else:
        field_tree(x,y,h+2.3,r*S,u<500,u in (560,645))
    flat([(x+rng.uniform(3,5)*m.cos(i*m.tau/13),y+rng.uniform(3,5)*m.sin(i*m.tau/13)) for i in range(13)],.016,sand)
for a,b,c,d in [(279,158,377,164),(377,164,406,127),(406,127,493,134),(544,144,647,147),(649,151,689,313)]:
    count=m.ceil(m.hypot(c-a,d-b)/5)
    for j in range(count):
        t=j/count; x,y=north(a+t*(c-a),b+t*(d-b))
        crown(x+rng.uniform(-3,3),y+rng.uniform(-4,4),1.1,rng.uniform(4,8),rng.choice(leaves))
        if j%4==0: tree(x,y,rng.uniform(5,10),rng.uniform(10,17))
for y in range(-350,-32,17): tree(800+.205*y,y,rng.uniform(6,11),rng.uniform(12,19))
flush('15 | Northern meadow, windbreak and roadside grove')

# Walk-through study. Fence runs estimated from slab corners and scrub line.
black=paint('Vinyl coated wire',(.018,.024,.022))
zinc=paint('Galvanized wire',(.42,.48,.45))
red=paint('Safety red',(.72,.035,.015))
def fence(a,b,h,mat):
    x,y=a; dx=b[0]-x; dy=b[1]-y; length=m.hypot(dx,dy)
    def at(t,z): return (x+dx*t/length,y+dy*t/length,z)
    bays=m.ceil(length*S/3)
    for i in range(bays+1):
        u,v,_=at(length*i/bays,0); box(u,v,.21,.21,0,h+.05,mat)
    # Open diamond lattice, clipped to the rails. One quad per diagonal.
    def wire(t,z,u,w,r):
        piece([at(t,z-r),at(u,w-r),at(u,w+r),at(t,z+r)],[(0,1,2,3)],mat)
    for z in (.15,h): wire(0,z,length,z,.024)
    rise=(h-.15)/S
    for i in range(-m.ceil(rise/.45),m.ceil(length/.45)):
        t=i*.45; lo=max(0,t); hi=min(length,t+rise)
        if hi<=lo: continue
        for z,k in ((.15,S),(h,-S)):
            wire(lo,z+k*(lo-t),hi,z+k*(hi-t),.003)
def enclosure(corners):
    for a,b in zip(corners,corners[1:]+corners[:1]): fence(a,b,3.1,black)
enclosure([(228,-27),(326,-17),(316,81),(218,71)])
enclosure([(373,-69),(469,-60),(457,54),(361,45)])
enclosure([(396,56),(459,62),(453,120),(390,114)])
for x,y in [(463,0),(456,91),(321,32)]:
    for side in (-1,1): box(x-.2*side,y+2*side,.25,.25,.13,2.35,black)
    for z in (.18,2.45): box(x,y,.32,4.3,z,.06,black)
    box(x+.25,y+1.75,1,.28,1.1,.08,zinc)
flush('16 | Black court enclosures and gate frames')
for run in [[(237,-156),(361,-148),(397,-197),(516,-187)],[(563,-172),(563,-161),(701,-156),(707,-210)]]:
    for a,b in zip(run,run[1:]): fence(a,b,1.95,zinc)
box(628,-182,7,4,0,1.35,blue); box(628,-182,7.3,4.2,1.35,.12,black)
for z,w,h in [(0,.85,.12),(.12,.54,.53),(.65,.73,.1),(.75,.42,.08)]: box(339,-145,w,w,z,h,red)
box(339,-145,1.1,.4,.45,.14,red)
flush('17 | North boundary, blue bin and hydrant')

# Covered basketball floor; keep seating outside the sidelines.
rect(501,68,court_w,court_d,.17,courtgreen)
for x in (481,521): rect(x,68,.16,72,.18,white)
for y in (32,68,104): rect(501,y,40,.16,.18,white)
def ring(x,y,r,z,width,mat):
    strip([(x+r*m.cos(i*m.tau/48),y+r*m.sin(i*m.tau/48)) for i in range(49)],width,z,mat)
ring(501,68,5,.18,.16,white)
for s in (-1,1):
    y=68+32*s
    box(501,y,5.6,.18,3.04,1.06,white); box(501,y,.3,.3,4.1,.58,steel)
    ring(501,y-.85*s,.72,3.22,.09,red)
    for x in (495,507): rect(x,68+28*s,.16,16,.18,white)
    rect(501,68+20*s,12,.16,.18,white); ring(501,68+20*s,6,.18,.16,white)
for x in (478.74,523.26):
    for y in (51,85): box(x,y,.8,.8,.16,3.42,steel)
    for y in (34.46,68,101.54): box(x+(.56 if x>501 else -.56),y,.29,.29,.16,3.65,white)
box(531,80,2.5,7,.88,.08,wood)
for s in (-1,1):
    box(531+2*s,80,.9,7,.58,.08,wood)
    box(527,89+2*s,.25,.25,.16,.82,zinc)
    for y in (78,82):
        limb((531+2*s,y,.16),(531+.6*s,y,.89),.065,.065)
        box(531,y,5,.3,.49,.09,wood)
box(526.4,89,1.4,6,.57,.07,zinc); box(527,89,.2,6,.74,.25,zinc)
flush('18 | Covered basketball court and picnic seating')
for x,y,h in [(492,-37,12),(495,-35,8),(499,-36,13),(502,-34,11)]:
    limb((x,y,0),(x+1,y,h),.23,.095)
    if h==8:
        for j in range(28):
            a=j*2.4; u=m.cos(a); v=m.sin(a)
            piece([(x+1,y,h),(x+1+3*u-v,y+3*v+u,h+.7),(x+1+6*u,y+6*v,h+rng.uniform(-2,1)),(x+1+3*u+v,y+3*v-u,h+.7)],[(0,1,2,3)],leaves[j%4])
    else:
        for j in range(7):
            a=j*2.4; p=(x+1+7*m.cos(a),y+7*m.sin(a),h-3+j*.5)
            limb((x+.7,y,p[2]-1.4),p,.09,.035); crown(*p,4.6,leaves[0])
flush('19 | Court-side pine and palm cluster')
# Keep surface roughness as a plain value that glTF can export.
for idx,rough in [(bark,.94),(shell,.95),(wood,.88),(grass,.88),(water,.22),(road,.86),(walk,.77),(roof,.38)]+[(i,.81) for i in leaves]:
    shader=materials[idx].node_tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=rough
world=bpy.data.worlds.new('Coastal daylight'); scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(.53,.70,.90,1); bg.inputs[1].default_value=.65
light=bpy.data.lights.new('Late morning','SUN'); light.energy=3; light.angle=m.radians(5)
sun=bpy.data.objects.new('Late morning',light); scene.collection.objects.link(sun); sun.rotation_euler=(.55,-.48,-.4)
def camera(name,loc,target,lens):
    data=bpy.data.cameras.new(name); obj=bpy.data.objects.new(name,data); scene.collection.objects.link(obj); obj.location=loc; obj.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); data.lens=lens; data.clip_end=1200; return obj
plan=camera('Map | compare with overhead',point(637,334,260),point(637,334,0),40); plan.rotation_euler=(0,0,0); plan.data.type='ORTHO'; plan.data.ortho_scale=1274*S
camera('Field | picnic shelter to east walk',point(490,320,2.2),point(765,290,2),19)
scene.camera=camera('Overview | across south grove',point(695,1070,141),point(565,268,0),30)
camera('Verge | looking east',point(487.7,318,.28),point(760,310,1.5),15)
camera('Lawn | looking back at shelter',point(694,320,11),point(474,311,1),20)
camera('North | meadow from picnic apron',point(538,87,1.6),point(578,-144,3),17)
camera('North | looking back to courts',point(654,-136,21),point(459,47,1),22)
camera('North | GoPro picnic table',point(532,80,1.39),point(624,-60,2.9),15)
camera('North | GoPro low gable',point(529,36,.38),point(546,-80,3.1),16)
camera('North | GoPro reverse',point(595,-76,1.55),point(530,61,2.6),16)
west_plan=camera('West | paths and buildings',point(240,106,200),point(240,106,0),40)
west_plan.rotation_euler=(0,0,0); west_plan.data.type='ORTHO'; west_plan.data.ortho_scale=760*S
north_plan=camera('North | overhead',point(455,-72,200),point(455,-72,0),40)
north_plan.rotation_euler=(0,0,0); north_plan.data.type='ORTHO'; north_plan.data.ortho_scale=900*S
light.angle=m.radians(1.1)
wn=world.node_tree; sky=wn.nodes.new('ShaderNodeTexSky'); sky.sky_type='HOSEK_WILKIE'; sky.turbidity=3.2
sky.sun_direction=sun.rotation_euler.to_matrix() @ Vector((0,0,1))
wn.links.new(sky.outputs[0],bg.inputs[0])
scene.render.resolution_x=1528; scene.render.resolution_y=802; scene.render.resolution_percentage=100
scene.display.shading.color_type='MATERIAL'
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active; sp.clip_end=1500; sp.shading.color_type='MATERIAL'; sp.region_3d.view_perspective='CAMERA'; sp.overlay.show_overlays=False
print('Nokomis ready. Numpad 0: camera view. Numpad 7: top view. Save As to keep the model.')
