"""Vespa GTS study. Run in Blender's Text Editor. Park beside the BMW in the Honor garage.
Dimensions in side-elevation drawing units (x, transverse, down).
"""
import bpy as b
from math import sin,cos,pi,copysign
from mathutils import Vector
from mathutils import Matrix
GARAGE_CENTER=(7.59,8.75,.184)
PARKING_ANGLE=-48*pi/180  # Toward the overhead door and right wall.
LENGTH=1.98  # Nominal Vespa GTS overall length, metres.
name='HONOR_GARAGE_VESPA'
tag='honor_garage_vespa'
S=b.context.scene
old=b.data.collections.get(name)
if old is not None:
    if not old.get(tag): raise RuntimeError('Unowned collection: '+name)
    for part in list(old.objects):
        data=part.data
        b.data.objects.remove(part,do_unlink=True)
        if data and not data.users: b.data.batch_remove(ids=[data])
    b.data.collections.remove(old)
    for a in list(b.data.materials):
        if a.get(tag) and not a.users: b.data.materials.remove(a)
C=b.data.collections.new(name); C[tag]=True
S.collection.children.link(C)
U=.003
T=2*pi
def V(p): return Vector(((p[0]-366)*U,p[1]*U,(484-p[2])*U))
def group(n):
    global section
    section=n
def obj(n,data):
    o=b.data.objects.new(n,data); C.objects.link(o); o['section']=section; return o
def mat(n,c,m=0,r=.32,coat=0,grain=0):
    a=b.data.materials.new(n); a[tag]=True; a.use_nodes=True
    nodes=a.node_tree.nodes; link=a.node_tree.links; bs=nodes.get('Principled BSDF')
    col=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,); a.diffuse_color=col
    for k,v in [('Base Color',col),('Metallic',m),('Roughness',r),('Coat Weight',coat),('Coat Roughness',.13)]: bs.inputs[k].default_value=v
    if grain:
        tex=nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=grain
        bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.26; bump.inputs['Distance'].default_value=.00024
        link.new(nodes.new('ShaderNodeTexCoord').outputs['Object'],tex.inputs['Vector']); link.new(tex.outputs[0],bump.inputs['Height']); link.new(bump.outputs[0],bs.inputs['Normal'])
    return a
paint=mat('Sabbia pearl','c7bca5',.23,.26,.55); chrome=mat('Bright nickel','eff1f5',.97,.115); alloy=mat('Cast aluminium','aeacaa',.82,.27); steel=mat('Machined','878383',.86,.3); black=mat('Graphite','29282c',.25); gap=mat('Recess','100f13',0,.59); tyre=mat('Road rubber','222125',0,.55,0,630); hide=mat('Grained saddle','514e50',0,.54,0,900); welt=mat('Piping','696565',0,.46); red=mat('Ruby','ab0811',.27,.18,.65); amber=mat('Amber','ee8216',.2,.22,.6); ice=mat('Optics','dce4ed',.54,.16,.6); blue=mat('Enamel','184f91',.28,.2,.55); bronze=mat('Exhaust steel','796451',.81,.31)
def mesh(n,v,f,a,sub=0,bev=0):
    d=b.data.meshes.new(n); d.from_pydata([V(p) for p in v],[],f); d.update(); o=obj(n,d); d.materials.append(a)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(d); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(d); bm.free()
    for p in d.polygons: p.use_smooth=True
    if bev:
        mod=o.modifiers.new('Edge radii','BEVEL'); mod.width=bev*U; mod.segments=1; mod.limit_method='ANGLE'
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    if sub>=2: o.modifiers.new('Surface','SUBSURF').levels=1; o.modifiers[-1].render_levels=1
    return o
def skin(n,rows,a,sub=2,loop=False,bev=0):
    k=len(rows[0]); l=len(rows); f=[]
    for i in range(l if loop else l-1):
        for j in range(k):
            h=(j+1)%k; t=(i+1)%l; f.append((i*k+j,i*k+h,t*k+h,t*k+j))
    if not loop: f.extend([tuple(range(k)),tuple(range((l-1)*k,l*k))])
    return mesh(n,sum(rows,[]),f,a,sub,bev)
def line(n,p,r,a,smooth=True,closed=False):
    d=b.data.curves.new(n,'CURVE'); d.dimensions='3D'; d.bevel_depth=r*U; d.bevel_resolution=0 if r<1.5 else 1; d.resolution_u=2; d.use_fill_caps=True; d.materials.append(a)
    sp=d.splines.new('BEZIER' if smooth else 'POLY'); pts=sp.bezier_points if smooth else sp.points; pts.add(len(p)-1)
    for q,w in zip(pts,p):
        if smooth: q.co=V(w); q.handle_left_type=q.handle_right_type='AUTO'
        else: q.co=(*V(w),1)
    sp.use_cyclic_u=closed; return obj(n,d)
def rod(p,q,r,a,n='Fitting'): return line(n,[p,q],r,a,False)
def pw(x,e): return copysign(abs(x)**e,x)
def ring(e=1,N=18): return [(pw(cos(T*i/N),e),pw(sin(T*i/N),e)) for i in range(N)]
def loft(n,rows,a=paint,e=.72,axis=2):
    # station, start, end, half breadth, optional sweep at edge and lateral offset
    def row(t,x,X,w,s=0,y=0):
        return [((x+X)/2+(X-x)*u/2+s*v*v,y+w*v,t) if axis==2 else (t,y+w*v,(x+X)/2+(X-x)*u/2+s*v*v) for u,v in ring(e)]
    return skin(n,[row(*r) for r in rows],a)
def ball(n,p,r,a,e=1):
    x,y,z=p; i,j,k=r
    return skin(n,[[(x+i*u*pw(cos(t),e),y+j*v*pw(cos(t),e),z+k*pw(sin(t),e)) for u,v in ring(e,12)] for t in [(h-6)*pi/12.01 for h in range(13)]],a,1)
def panel(n,pts,y,Y,a,bv=1): return skin(n,[[(x,h,z) for x,z in pts] for h in (y,Y)],a,0,False,bv)
def lathe(n,x,y,z,profile,a,sub=1): return skin(n,[[(x+r*u,y+h,z+r*v) for u,v in ring(1,32)] for r,h in profile],a,sub,True)
def hoop(x,y,z,r,w,a): lathe('Bead',x,y,z,[(r+w*u,w*v) for u,v in ring(1,6)],a,0)
for x,z in [(603,403),(141,404)]:
    group('Front | cast wheel' if x>200 else 'Rear | cast wheel')
    lathe('120/70',x,0,z,[(59,-20),(62,-22),(70,-21),(78,-17),(81,-9),(81,9),(78,17),(70,21),(62,22),(59,20)],tyre,2)
    lathe('Rim',x,0,z,[(51,-20),(53,-22),(61,-22),(62,-20),(58,-18),(58,18),(62,20),(61,22),(53,22),(51,20),(54,16),(54,-16)],alloy)
    for i in range(44):
        for d in [-1,1]:
            pts=[]
            for h,r,off in [(0,80.7,0),(6,80.4,.047),(12,79.2,.061),(16,77,.086),(19,73,.14),(20,71,.15)]:
                t=T*i/44+off+d*.032; pts.append((x+r*cos(t),h*d,z+r*sin(t)))
            line('Chevron',pts,.82,gap)
    def hub(r,y,Y,a): rod((x,y,z),(x,Y,z),r,a,'Hub')
    hub(39,6,10,steel); hub(27,4,12,black); hub(16,-20,24,alloy); hub(9,-23,-19,chrome); hub(6,-24,-23,steel)
    for d in (-1,1):
        for r,w,h,a in [(56,1.5,21,chrome),(61,.65,21,steel),(65,.48,21.3,tyre),(69,.25,20.8,black),(36,.45,10.1,alloy)]: hoop(x,h*d,z,r,w,a)
        for i in range(5):
            t=T*i/5+pi/2
            def polar(r,h): return (x+r*cos(t)-h*sin(t),z+r*sin(t)+h*cos(t))
            for sign in (-1,1):
                panel('Split spoke',[polar(r,h*sign) for r,h in [(10,0),(19,1),(43,9),(55,9),(55,20),(47,16),(23,9),(10,9)]],d*9,d*20,alloy,2.3)
                line('Polished face',[(j,20*d,k) for j,k in [polar(r,h*sign) for r,h in [(14,4),(24,6),(46,13),(53,14)]]],1.1,chrome)
            j,k=polar(14,0); rod((j,19*d,k),(j,21*d,k),3,gap); rod((j,21*d,k),(j,22*d,k),2,chrome)
    for i in range(32):
        t=T*i/32; j=x+34*cos(t); k=z+34*sin(t); rod((j,5.8,k),(j,10.2,k),1.45,gap)
    ball('Caliper',(x-34,-1,z+5),(9,12,16),black,.54)
    for j in (-7,7): rod((x-34,-13,z+j),(x-34,-14,z+j),2,steel)
group('Monocoque')
loft('Undertray',[(330,153,365,56),(344,172,371,60),(358,229,383,61),(365,258,454,64),(354+18,266,531,64),(389,277,519,66),(414,289,491,61),(425,300,462,55),(425,310,449,50)],paint,.38)
loft('Rear shell',[(226,164,236,25),(232,123,295,50),(246,102,344,62),(273,74,373,66),(290,65,356,66),(322,48,354,67),(334,47,363,68),(343,83,365,64),(357,184,352,57),(365,254,333,50)],paint,.66)
# Nested pressings drawn from the rim of the side cowl toward the crown
outline=[(49,327),(68,289),(103,251),(150,232),(214,232),(272,244),(300,265),(314,307),(301,342),(277,375),(238,370),(158,356),(85,337)]
for d in (-1,1):
    skin('Side pressing',[[(186+(x-186)*s,d*y,306+(z-306)*s+dz) for x,z in outline] for s,y,dz in [(.96,22,0),(1.045,44,0),(1.025,61,0),(.94,73,0),(.78,87,-1),(.7,89,-2),(.45,91,-3),(.12,92,-3)]],paint)
    line('Panel separation',[(61,d*61,309),(97,d*79,318),(155,d*89,326),(221,d*90,334),(271,d*79,340),(302,d*61,342),(353,d*60,344),(365,d*46,340)],.56,black)
    for i in range(6):
        j=177-7*i; k=290+5.5*i; h=225-i*2.6
        rod((j,d*91,k),(h,d*91,k+(h-j)*.125),1.8,gap,'Cooling slot')
        rod((j,d*91,k+1.9),(h,d*91,k+(h-j)*.125+1.9),.47,alloy)
    panel('Intake',[(245,360),(257,350),(268,350),(258,357)],d*67,d*74,gap,.7)
    line('Passenger rail',[(192,d*47,236),(168,d*54,230),(117,d*43,224),(111,d*22,220),(112,0,220)],3,chrome)
    rod((123,d*40,224),(132,d*40,246),3,steel)
    ball('Footrest pocket',(325,d*64,378),(26,3,9),gap,.47); ball('Folding peg',(325,d*67,377),(24,3,7),chrome,.53)
    rod((335,d*61,409),(335,d*64,409),6,black)
    line('Service joint',[(318,d*65,342),(292,d*65,379),(317,d*61,424)],.42,black)
    panel('Tail indicator',[(78,310),(94,291),(106,291),(91,312)],d*74,d*78,ice,1)
loft('Dished two-up saddle',[(126,198,217,23),(130,190,226,49),(160,193,231,66),(211,193,235,72),(264,207,247,66),(309,210,265,59),(354,202,278,51),(375,219,281,43),(392,250,274,24),(388,264,270,12)],hide,.52,0)
for d in (-1,1):
    line('Saddle seam',[(130,d*38,198),(161,d*56,198),(214,d*62,200),(275,d*54,212),(309,d*50,214),(353,d*43,209),(378,d*37,230),(389,d*18,260)],.63,welt)
    line('Saddle base',[(136,d*37,224),(214,d*55,235),(265,d*52,248),(322,d*46,268),(374,d*29,279)],1.2,gap)
loft('Lamp bezel',[(257,94,111,24),(266,74,108,39),(302,56,73,40),(308,60,68,26)],chrome)
loft('Tail light',[(261,86,96,24),(267,74,95,36),(296,55,68,36),(303,60,64,25)],red)
panel('Plate carrier',[(67,313),(93,323),(51,381),(15,399)],-23,23,black,2)
for d in (-1,1): rod((37,d*24,380),(50,d*24,356),4,amber)
group('Powertrain')
ball('Motor',(210,0,393),(85,42,31),steel,.65)
for d in [-1,1]:
    rod((143,d*31,399),(194,d*31,332),9,steel)
    rod((153,d*34,363),(226,d*34,415),6,alloy)
    line('Spring',[(151+45*i/120+8*cos(i*.53),d*32+8*sin(i*.53),392-i*.53) for i in range(121)],1.6,black,False)
line('Header',[(315,-13,401),(290,-26,418),(249,-50,435),(211,-54,431)],6,bronze)
loft('Silencer',[(78,387,404,12,0,-54),(92,371,421,23,0,-54),(169,392,450,24,0,-54),(224,417,445,18,0,-54),(236,424,436,9,0,-54)],black,.61,0)
rod((76,-54,391),(91,-54,396),9,steel); rod((75,-54,391),(78,-54,392),7,gap)
skin('Heat shield',[[(144+(x-144)*s,y,407+(z-407)*s) for x,z in [(88,370),(181,392),(197,401),(209,423),(175,442),(153,438),(94,410)]] for s,y in [(1,-68),(1,-78),(.94,-82),(.68,-86),(.27,-87)]],chrome)
for i in range(3): rod((121+4*i,-87,401-5*i),(154+13*i,-87,414-4*i),1.65,black)
for x,z in [(106,403),(156,429),(177,397),(221,369),(276,402)]:
    rod((x,-67,z),(x,-84,z),3.6,steel); rod((x,-84,z),(x,-85,z),2.4,chrome); rod((x,-85,z),(x,-86,z),1,gap)
panel('Cooler',[(204,353),(257,360),(289,407),(228,422)],-27,-65,black,5)
panel('Core',[(212,361),(255,367),(280,403),(233,414)],-65,-67,gap,2)
for i in range(15): rod((216+i*2.7,-68,363+i*.42),(235+i*2.9,-68,411-i*.57),.54,steel)
for i in range(11): rod((216+i*2,-68,365+i*4.4),(255+i*2,-68,370+i*3.2),.45,steel)
group('Legshield and running boards')
loft('Apron',[(146,449,493,20),(154,437,510,53,-4),(176,448,529,79,-15),(208,465,552,87,-23),(257,475,590,91,-36),(273,475,599,92,-41),(285,473,564,91,-21),(313,464,545,85,-14),(354,451,533,75,-10),(380,425,523,69,-6),(397,431,494,64)],paint,.73)
loft('Floor',[(355,356,478,49),(362,345,482,62),(365,322,490,68),(388,300,497,68),(407,318,474,61)],paint,.35)
ball('Floor mat',(411,0,358),(55,58,5),black,.44)
for d in [-1,1]:
    for h in (15,34,53): line('Grip strip',[(366,h*d,355),(407,h*d,354),(450,h*d,355),(468,h*d,344)],1.1,steel)
    edge=[(282,d*60,390),(313,d*68,395),(405,d*68,401),(461,d*67,400),(485,d*69,385),(516,d*81,331),(536,d*92,278),(519,d*91,234),(490,d*82,179),(497,d*54,151)]
    line('Apron edging',edge,3.1,chrome)
    line('Shadow',[(x-2,y,z-3) for x,y,z in edge],.62,black)
    panel('Louver surround',[(486,215),(503,222),(525,261),(526,285),(519,299),(492,301),(497,268)],d*81,d*88,black,2)
    for i in range(4): line('Louver',[(490+i*3,d*89,219+i*3),(501+i*6,d*89,265),(495+i*6,d*89,298)],1,gap)
    for x,X,z in [(494,515,242),(497,526,275)]: rod((x,d*89,z),(X,d*89,z),1.6,paint)
    # flush trapezoidal clear indicators
    def lamp(u,v,h): return (517+24*v+13*u+h,d*(68-17*u),215+41*v+3*u)
    corners=[(0,0),(1,0),(1,1),(0,1)]
    skin('Indicator',[[lamp(u,v,h) for u,v in corners] for h in (-8,3)],ice,0,False,1)
    line('Reflector frame',[lamp(u,v,3) for u,v in corners],1.35,chrome,False,True)
    for i in range(7): rod(lamp(.15,.1+i*.13,3.3),lamp(.84,.1+i*.13,3.3),.85,chrome)
loft('Horn spine',[(146,477,498,9),(155,488,509,12),(223,539,570,13),(263,564,598,21),(273,564,596,22)],paint,.4)
for i in range(3):
    x=579+6*i; z=239+10*i
    line('Horn vent',[(x-2,-15,z),(x,0,z+2),(x-2,15,z)],2.8,gap); line('Lip',[(x-1,-16,z-2),(x+1,0,z),(x-1,16,z-2)],1.25,chrome)
ball('Piaggio',(512,0,163),(3,8,8),blue,.5)
group('Steering')
rod((479,0,160),(459,0,122),28,paint); rod((480,0,161),(483,0,167),29,black)
line('Trailing fork',[(536,20,276),(562,29,315),(568,29,390),(603,29,403)],11,steel)
rod((581,31,319),(596,31,397),7,black)
line('Coil',[(582+i*.1+10*cos(i*.55),31+10*sin(i*.55),324+i*.47) for i in range(134)],1.9,black,False)
# Arched mudguard, with open wheel well
rows=[]
for x,top,edge,w in [(501,351,376,21),(516,314,377,31),(539,285,358,36),(571,275,340,38),(605,279,335,38),(638,294,335,35),(669,327,339,24),(675,337,339,11)]:
    section=[(0,0),(.55,.04),(.86,.23),(1,.7),(1,1),(.94,1),(.91,.74),(.79,.3),(.5,.12),(0,.08)]
    rows.append([(x,w*y,top+(edge-top)*v) for y,v in section+[(-y,v) for y,v in section[-2:0:-1]]])
skin('Front fender',rows,paint)
loft('Fender crest',[(572,276,281,2),(605,276,285,7),(642,290,306,6),(651,302,312,1)],chrome,.65,0)
for d in [-1,1]:
    rod((432,51*d,127),(435,66*d,130),9,black,'Bar support'); rod((435,62*d,130),(431,72*d,130),9,chrome)
    # Cross-sections normal to each swept grip axis, including rolled ends.
    def handle(n,sections,a):
        return skin(n,[[(431-.325*(t-72)+.951*r*u+.024*r*v,d*(t+.309*r*u-.076*r*v),130+.08*(t-72)+.997*r*v) for u,v in ring(1,12)] for t,r in sections],a,1)
    handle('Grip',[(70,5),(71,7),(73,7),(74,6.4),(104,6.4),(105,6.7),(113,6.7),(114,6)],tyre)
    handle('Counterweight',[(113,5),(113.6,6.3),(114,6.5),(115,6.3),(119,4.2),(119.5,3.6),(119.5,1.5)],chrome)
    handle('Fastener',[(119,2),(119.7,2.1),(119.9,1.7)],black)
    handle('Knurl',[(74+1.5*i,6.37 if i%2 else 6.66) for i in range(21)],tyre)
    for j in (72,105,112.8): handle('Mould line',[(j-.4,6.4),(j,7.1),(j+.4,6.4)],black)
    ball('Pivot',(450,d*57,130),(9,12,6),black,.62)
    rod((452,d*61,122),(452,d*61,127),2.5,steel,'Lever bolt')
    line('Brake lever',[(450,57*d,130),(458,68*d,131),(455,80*d,130),(445,110*d,129)],1.64,chrome); ball('Tip',(445,d*110,129),(2.65,2.65,2.65),chrome)
    # All fittings share the bar casting's hard point. The post penetrates the wing.
    rod((439,d*51,127),(439,d*51,104),3.6,steel,'Mirror stud')
    loft('Mirror plinth',[(101,436,442,3,0,51*d),(104,433,445,5,0,51*d),(109,431,447,7,0,51*d),(119,428,450,9,0,51*d),(128,432,446,6,0,51*d)],paint)
    loft('Tapered gaiter',[(96,437,441,2,0,51*d),(97,435,443,4,0,51*d),(103,433,445,5,0,51*d),(105,433,445,5,0,51*d),(105,434,444,4,0,51*d)],tyre,.9)
    line('Mirror stalk',[(439,d*51,103),(439,d*51.5,95),(440,d*54,91),(444,d*86,70),(446,d*105,58)],1.42,chrome)
    skin('Stalk ferrule',[[(444+.105*t+r*u,d*(86+t+.53*r*v),70-.632*t+.846*r*v) for u,v in ring()] for t,r in [(-2,1.55),(-2,2),(-1,2.15),(12,3.35),(13,3.35),(13,1.65)]],chrome)
    ball('Swivel',(446,d*102,60),(4,4,4),steel)
    # Asymmetric mirror with a rolled rim and a nearly planar reflective face.
    def mirror_ring(scale,depth):
        return [(443+depth+.61*v+.08*u,d*(120+u+.31*v),53-v-.212*u+.009*u*v) for a,c in ring(.68,48) for u,v in [(a*19.9*scale,c*12.6*scale)]]
    skin('Mirror shell',[mirror_ring(s,h) for s,h in [(.14,8),(.66,6.8),(.92,4),(1,1),(1,-1),(.988,-1.7),(.945,-1.7),(.94,-.8),(.4,-.8)]],chrome)
    skin('Mirror silvering',[mirror_ring(s,h) for s,h in [(.94,-1),(.948,-1.43),(.93,-1.6),(.6,-1.82),(.2,-1.92)]],chrome)
def lampRing(r): return [(503+u*r*.34,v*r,111+u*r*.94) for u,v in ring(1,32)]
line('Headlamp rim',lampRing(29),4.6,chrome,False,True); line('Lens seal',lampRing(25),1.4,black,False,True)
skin('Reflector',[[(x+h,y,z) for x,y,z in lampRing(r)] for r,h in [(26,-9),(26,0),(22,1),(12,3),(2,4)]],ice,1)
for i in range(-4,5):
    y=i*5; k=(570-y*y)**.5
    rod((505-.34*k,y,111-.94*k),(505+.34*k,y,111+.94*k),.72,chrome)
for j in (-6,5): rod((508+j*.34,-22,111+j),(508+j*.34,22,111+j),1.5,chrome)
ball('Projector',(509,0,110),(5,9,8),chrome)
# Fit raised trim to the evaluated compound curves, not the control cage.
from mathutils.bvhtree import BVHTree
group('Insignia')
def badge(text,p,size,rot,a):
    f=b.data.curves.new(text,'FONT'); f.resolution_u=3; f.body=text; f.size=size*U; f.shear=.32; f.extrude=.0009; f.bevel_depth=0; f.materials.append(a)
    o=obj(text,f); o.location=V(p); o.rotation_euler=rot
badge('GTS',(108,-89,316),10,(pi/2,.11,0),chrome)
badge('Vespa',(500,-62,193),14,(pi/2,.15,.91),steel)
badge('P',(515,-4,167),11,(pi/2,0,pi/2),ice)
line('Apron crown',[(497,-54,151),(491,0,146),(497,54,151)],2.8,chrome)
for d in (-1,1):
    line('Stand',[(346,d*24,413),(321,d*31,441),(308,d*34,481),(296,d*34,481)],3.7,black)
    ball('Pad',(301,d*34,481),(10,6,3),black,.45)
rod((346,-32,415),(346,32,415),5,steel)
b.context.view_layer.update()
graph=b.context.evaluated_depsgraph_get()
def surface(names):
    return [BVHTree.FromObject(o,graph) for o in C.objects if o.name.split('.')[0] in names]
rear=surface(['Side pressing','Rear shell','Undertray','Floor']); front=surface(['Apron','Horn spine']); seat=surface(['Dished two-up saddle'])
def project(v,trees,axis,offset):
    p=v.to_3d(); d=1 if axis==0 or v[1]>0 else -1; p[axis]=d*2
    ray=Vector((0,0,0)); ray[axis]=-d
    hits=[t.ray_cast(p,ray)[0] for t in trees]; hits=[q[axis]*d for q in hits if q is not None]
    if hits: v[axis]=d*(max(hits)+offset*U)
for o in list(C.objects):
    name=o.name.split('.')[0]; part=o.users_collection[0].name
    if o.type=='FONT':
        if name=='Vespa': project(o.location,front,0,4)
        if name=='GTS': project(o.location,rear,1,2)
        continue
    if name=='Piaggio': o.location.x=5*U
    if name=='Headlamp rim' or name=='Lens seal' or name=='Reflector' or name=='Projector': o.location.x=7*U
    if o.type=='MESH':
        for vert in o.data.vertices:
            v=vert.co
            if name=='Indicator': project(v,front,0,2 if vert.index>=4 else -4)
            if name=='Louver surround': project(v,front,1,3 if vert.index>=7 else -7)
            if name in ['Tail indicator','Intake']: project(v,rear,1,2 if vert.index>=4 else -4)
        continue
    if o.type!='CURVE': continue
    sp=o.data.splines[0]; pts=sp.bezier_points if sp.type=='BEZIER' else sp.points
    x=pts[0].co.x/U+366; z=484-pts[0].co.z/U
    if part=='Steering' and name=='Fitting' and x>490 and z<150: o.location.x=9*U
    for pt in pts:
        v=pt.co
        if name in ['Panel separation','Service joint','Cooling slot'] or (part=='Monocoque' and name=='Fitting' and 288<z<325): project(v,rear,1,.85)
        if name=='Saddle seam': project(v,seat,1,.15)
        if name=='Louver' or (part.startswith('Legshield') and name=='Fitting' and x<510): project(v,front,1,4.1)
        if name in ['Reflector frame','Horn vent','Lip'] or (part.startswith('Legshield') and name=='Fitting' and x>510): project(v,front,0,2.6 if name!='Horn vent' else 1)
        if name in ['Apron edging','Shadow'] and 484-v.z/U<350: project(v,front,1,1)
# Tapered bucket bridges the tilted lens plane and the headset casting.
group('Lamp bucket')
# The one-piece handlebar fairing below terminates inside this collar.
skin('Chrome collar',[[(x+shift,y,z) for x,y,z in lampRing(r)] for shift,r in [(-3,32),(-2,33),(6,33),(8,32),(8,29)]],chrome)
for o in list(C.objects):
    name=o.name.split('.')[0]
    if name=='Louver surround':
        for v in o.data.vertices:
            v.co.y=(95 if v.index>=7 else 72)*U*(1 if v.co.y>0 else -1)
    if name=='Louver' or (name=='Fitting' and o.users_collection[0].name.startswith('Legshield') and o.data.splines[0].points[0].co.x<150*U):
        sp=o.data.splines[0]
        for pt in (sp.bezier_points if sp.type=='BEZIER' else sp.points): pt.co.y=(96 if name=='Louver' else 98)*U*(1 if pt.co.y>0 else -1)
    if name in ['Panel separation','Service joint']:
        sp=o.data.splines[0]; sp.bezier_points[0].handle_left_type='AUTO'
        pts=[p.co.copy() for p in sp.bezier_points]; path=[]
        for a,q in zip(pts,pts[1:]):
            for i in range(4):
                p=a.lerp(q,i/4); project(p,rear,1,.18); path.append((366+p.x/U,p.y/U,484-p.z/U))
        b.data.objects.remove(o,do_unlink=True); line('Coachwork seam',path,.45,black,False)
    if name=='Apron crown':
        for pt in o.data.splines[0].bezier_points: pt.co.z-=5*U
    if name=='Apron edging':
        pt=o.data.splines[0].bezier_points[-1]; pt.co=V((497,54 if pt.co.y>0 else -54,156))
    if name=='P': o.location.x+=6*U
    if name=='Projector': o.location.x-=3*U
# Cockpit coordinates: right, up the dial, outward toward rider.
group('Cockpit | fascia')
def D(u,v,h=0): return (428+.8*v-.6*h,-u,107-.6*v-.8*h)
def bezel(n,path,layers,a,loop=False):
    return skin(n,[[D(x*s,y*s,h) for x,y in path] for s,h in layers],a,2,loop)
def stroke(pts,z,r,a,n='Dial print',smooth=False,closed=False):
    return line(n,[D(x,y,z) for x,y in pts],r,a,smooth,closed)
def plate(n,x,y,w,h,z,a,th=.5,e=.34):
    return skin(n,[[D(x+w*u*s/2,y+h*v*s/2,t) for u,v in ring(e,32)] for s,t in [(.95,z-th),(1,z-th*.76),(1,z-.12),(.96,z),(.76,z),(.2,z)]],a,1)
def printD(txt,x,y,size,h,a,slant=0):
    f=b.data.curves.new('Legend','FONT'); f.body=txt; f.size=size*U; f.align_x='CENTER'; f.align_y='CENTER'; f.shear=slant; f.extrude=U*.012; f.materials.append(a)
    o=obj('Dial | '+txt,f); o.location=V(D(x,y,h)); o.rotation_euler=(.643501109,0,-pi/2)
def lit(n,color,strength):
    a=mat(n,color,0,.36); bs=a.node_tree.nodes.get('Principled BSDF'); bs.inputs['Emission Color'].default_value=a.diffuse_color; bs.inputs['Emission Strength'].default_value=strength; return a
ink=mat('Satin anthracite','151723',0,.49); lcd=mat('Negative LCD','071425',0,.34); gloss=mat('Piano black','090912',.24,.17,.45)
white=lit('Ivory screenprint','e0ebff',.65); cyan=lit('Ice blue LED','8ee6ff',2.4); scarlet=lit('Vermilion','f41430',1.1); tell=lit('Warning','ff7303',2.2)
# Symmetric shield with flared shoulders
half=[(0,18),(8,17.5),(15,14),(22,7),(27,1),(27,-2),(26,-5),(21,-6),(16,-13),(13,-16),(9,-17),(0,-17.6)]
outline=half+[(-x,y) for x,y in half[-2:0:-1]]
# Corresponding half sections run from crown to keel. One uninterrupted
# surface from the instrument lip across the wings to the headlight collar.
def both(row): return row+[(x,-y,z) for x,y,z in row[-2:0:-1]]
def rim(s,h): return both([D(s*u,s*v,h) for u,v in half])
wing=both([D(u,v,h) for u,v,h in [(0,26,-2),(12,25,-2),(22,18,-2),(32,8,-2),(43,4,-2),(51,2,-3),(56,0,-4),(60,-19,-5),(58,-25,-5),(38,-26,-3),(19,-26,-2),(0,-27,-2)]])
shoulder=both([(464,0,80),(464,-15,82),(462,-24,91),(457,-32,104),(453,-42,107),(451,-52,109),(448,-60,115),(446,-63,134),(444,-58,144),(445,-40,144),(449,-23,149),(452,0,152)])
throat=both([(481,0,79),(481,-13,81),(481,-23,87),(481,-30,98),(480,-33,108),(477,-35,115),(474,-36,122),(472,-35,132),(473,-31,139),(476,-22,145),(479,-12,148),(481,0,149)])
def bridge(row,end,f): return [tuple(i*(1-f)+j*f for i,j in zip(a,c)) for a,c in zip(row,end)]
def nose(x,r):
    return both([(x-.34*r*cos(t),-r*sin(t),111-.94*r*cos(t)) for t in [i*pi/11 for i in range(12)]])
rows=[rim(.3,-1),rim(.89,-1),rim(.98,.6),rim(1.04,1.1),rim(1.1,.57),bridge(rim(1.1,.57),wing,.48),wing,bridge(wing,shoulder,.37),shoulder,bridge(shoulder,throat,.27),throat,nose(493,33),nose(500,32.7),nose(502,32.4),nose(502,28),nose(501,9)]
casting=skin('Headset | continuous casting',rows,paint,3)
# Limit curve of the cubic subdivision surface at the cover split.
def seam_point(k,t):
    w=[(1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3]
    return tuple(sum(m*w[j]*rows[6+i][(k+j-1)%len(wing)][axis] for i,m in enumerate((1,4,1)) for j in range(4))/36 for axis in range(3))
line('Cowl parting line',[seam_point(k,i/10) for k in range(len(wing)) for i in range(10)],.153,steel,False,True)
bezel('Instrument chrome',outline,[(1.035,-2),(1.04,1.5),(1.013,2.7),(.976,3),(.937,2.6),(.925,1),(.91,-1)],chrome,True)
bezel('Inner seal',outline,[(.965,1),(.945,2.7),(.918,2.7),(.888,1.8),(.87,1.58),(.6,1.58),(.2,1.58)],gloss)
bezel('Speedometer background',outline,[(.9,1.45),(.89,1.68),(.73,1.68),(.25,1.68)],ink)
group('Cockpit | instruments')
def dial(i,r):
    t=(i/140-.5)*2.24; return (r*sin(t),-6.4+r*cos(t))
for i in range(0,141,10):
    major=i%10==0
    stroke([dial(i,19.4),dial(i,17.75 if major else 18.62)],1.79,.108 if major else .054,white)
stroke([dial(i,13.95) for i in range(0,141,5)],1.81,.18,scarlet)
stroke([(-7,-1.9),(-14.45,-.64)],1.98,.21,scarlet,'Needle'); stroke([(-7,-1.83),(-14.39,-.56)],2.1,.052,white)
window=[(0,-1.6),(9,-2.3),(17,-5),(15,-8),(11,-14),(7,-14.45),(0,-14.6),(-7,-14.45),(-11,-14),(-15,-8),(-17,-5),(-9,-2.3)]
bezel('LCD cavity',window,[(1.04,1.7),(1,1.87),(.94,1.87),(.6,1.87),(.25,1.87)],lcd)
# Clear cover: low-reflectance thin optical film over the dial
film=mat('Anti-reflection lens','b5cff7',.25,.18); nt=film.node_tree; mix=nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value=.045
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1]); nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
lens_cover=mesh('Instrument lens',[D(x*.916,y*.916,2.49) for x,y in outline],[tuple(range(len(outline)))],film)
# Solid mode ignores translucent shaders. Keep only the perimeter in that mode.
lens_cover.display_type='WIRE'; lens_cover.hide_select=True
group('Cockpit | controls')
control_plane=D
for d in [-1,1]:
    x=d*55
    def D(u,v,h=0):
        return control_plane(u-d*(v+11)*.21,v+d*(u-x)*.21,h-1)
    plate('Switch seal',x,-11,18.1,26,-1.1,gap,19,.4)
    plate('Switch block',x,-11,17,25,-1,chrome,17,.43)
    for v in [-5.5,-13,-19.8]: plate('Recess',x,v,10.7,5.8,-.48,steel,1)
    if d>0:
        plate('Lock rocker',x,-5.5,7.6,4.1,.65,black,1.9)
        plate('Lock symbol',x,-5.8,1.38,1,.78,white,.15)
        stroke([(x+.44*cos(t*pi/14),-5.31+.65*sin(t*pi/14)) for t in range(15)],.81,.09,white)
        plate('Keyhole',x,-5.8,.24,.46,.84,gap,.1)
        plate('Starter rocker',x,-13,7.7,4.55,.91,red,2.1)
        stroke([(x+1.62,-15),(x+1.62,-11)],.97,.08,gap)
        stroke([(x-.88+.82*cos(i*.21),-13+.82*sin(i*.21)) for i in range(3,28)],1,.11,white)
        stroke([(x-.88,-12.95),(x-.88,-11.9)],1,.1,white)
        printD('R',x+2.65,-13,1.34,1,white)
    else:
        for side in (-1,1):
            j=x+side*2.02
            plate('Beam switch',j,-5.5,3.85,4.4,.72,black,2)
            stroke([(j+.35+.59*cos(t*pi/12),-5.5+.68*sin(t*pi/12)) for t in range(-6,7)]+[(j+.35,-6.18)],.84,.07,white)
            for v in (-.38,0,.38): stroke([(j+.05,v-5.5),(j-.84,v-5.5+min(0,side)*.33)],.84,.075,white)
        plate('Turn switch',x,-13,3.8,4.75,1.55,tyre,2.8)
        for j in (-1,1): stroke([(x+3*j,-12.42),(x+3.78*j,-13),(x+3*j,-13.58)],.08,.11,gap)
    plate('Toggle',x,-20,6.6,4,.88,black,2)
    printD('ASR' if d>0 else 'SET',x,-19.42,1.03,.97,white)
    rod(D(x,-21,0),D(x+d*1.26,-24,3),1.11,tyre)
    plate('Thumb paddle',x+d*1.26,-24,6.7,2.35,4,tyre,2.5,.55)
D=control_plane
# Inner leg shield. Local coordinates: rider right, down, relief.
group('Cockpit | inner leg shield')
dial_plane=D
pebble=mat('Pebbled knee inserts','454347',0,.61,0,1250)
nt_pad=pebble.node_tree
nt_pad.nodes.get('Bump').inputs['Distance'].default_value=.00052
fleck=nt_pad.nodes.new('ShaderNodeValToRGB')
fleck.color_ramp.elements[0].position=.32; fleck.color_ramp.elements[0].color=(.018,.017,.019,1)
fleck.color_ramp.elements[1].position=.68; fleck.color_ramp.elements[1].color=(.043,.041,.045,1)
nt_pad.nodes.get('Noise Texture').inputs['Scale'].default_value=680
nt_pad.links.new(nt_pad.nodes.get('Noise Texture').outputs[0],fleck.inputs[0]); nt_pad.links.new(fleck.outputs[0],nt_pad.nodes.get('Principled BSDF').inputs['Base Color'])
loft('Steering column cover',[(121,419,459,18),(130,410,463,25),(143,410,468,26),(154,412,469,24),(156,413,468,23)],paint,.48)
loft('Head bearing seal',[(154,413,463,23),(155,412,465,23.4),(157,413,466,23),(159,415,463,22)],gap,.48)
def ease(t):
    t=max(0,min(1,t)); return t*t*(3-2*t)
def face(u,v,h=0):
    # Fluted shoulders flowing into the lid. Form the key well in the skin.
    r=((u-11)**2+(v-169)**2)**.5
    crown=9*ease((211-v)/38)*ease((29-abs(u))/13)
    well=5.6*ease((10.4-r)/3.8)
    return (421+.304*(v-156)+.0027*u*u-crown+well-h,-u,v)
# Closed shell; tightly sampled around the switch, broad rolled perimeter.
xs=[-67,-65,-62]+list(range(-58,-4,4))+[i*.5 for i in range(-8,51,4)]+list(range(26,60,4))+[62,65,67]
rows=[]
for v in [150,152,154,156]+[157+i*.5 for i in range(0,50,4)]+list(range(183,293,4))+[295,299,302]:
    row=[]
    for u in xs:
        w=u*(1-.115*ease((173-v)/23)-.09*ease((v-258)/44))
        roll=(13-6*ease((180-v)/24))*ease((abs(u)-58)/12)+12*ease((158-v)/9)+18*ease((v-288)/16)
        row.append(face(w,v,-roll))
    # Roll the upper return down and in under the apron instead of
    # carrying the full width of the liner forward to a square corner.
    blend=ease((211-v)/54)
    def shoulder(p,t):
        x,y,z=p
        edge=(abs(y)/67)**3
        top=ease((176-z)/23)
        # Leave the mounting face fixed; turn only the outer lip inward.
        lip=ease((abs(y)-55)/10)
        reach=476+.19*(v-150)-blend*(15+5*top+5*edge)
        taper=blend*(.032*lip+(.32+.06*top)*t*t+.11*edge*ease((159-z)/9))
        # Fade the face bevel out along the side wall to avoid a ridge.
        x-=blend*ease((158-z)/9)*ease((abs(y)-49)/10)*9
        return (x+(reach-x)*t,y*(1-taper),z)
    rim_row=[shoulder(p,0) for p in row]
    rows.append(rim_row+[shoulder(row[-1],t) for t in (.22,.48,.75)]+[shoulder(p,1) for p in row[::-1]]+[shoulder(row[0],t) for t in (.75,.48,.22)])
skin('Inner shield pressing',rows,paint,1)
# Layers use the same curved skin so the thin reveals stay even at the corners.
def inset(name,path,cx,cy,a,depth):
    def layer(f,h): return [face(cx+(x-cx)*f,cy+(y-cy)*f,h) for x,y in path]
    skin(name,[layer(f,h) for f,h in [(1,-2),(1,depth-.16),(.992,depth),(.95,depth),(.8,depth),(.6,depth),(.4,depth),(.2,depth),(.06,depth)]],a,2)
for d in (-1,1):
    path=[(d*x,y) for x,y in [(22,201),(22,190),(23,177),(26,165),(31,160),(39,158),(49,159),(55,164),(57,173),(58,196),(57,202),(54,204),(28,204),(23,204)]]
    inset('Insert seal',path,40*d,182,gap,.48)
    inset('Grained insert',[(40*d+(x-40*d)*.964,182+(y-182)*.974) for x,y in path],40*d,182,pebble,.83)
for f,a,h in [(1,gap,.51),(.986,paint,1.03)]:
    inset('Glovebox perimeter' if f==1 else 'Glovebox door',[(57*f*u,247+38*f*v) for u,v in ring(.23,96)],0,247,a,h)
# Turned switch parts are normal to the inclined console.
lid=[(56.55*x,247+37.7*y) for x,y in ring(.23,128)]
reveal=[]
for (x,y),(X,Y) in zip(lid,lid[1:]+lid[:1]):
    for j in range(16): reveal.append(face(x+(X-x)*j/16,y+(Y-y)*j/16,.81))
line('Lid shut line',reveal,.36,gap,False,True)
def D(u,v,h=0): return (416.54-.291*v-.957*h,-11-u,169.9-.957*v+.291*h)
def disc(n,r,h,a,base):
    skin(n,[[D(r*x,r*y,t) for x,y in ring(1,20)] for t in (base,h)],a,0,False,.12)
disc('Lock socket',6.85,-3.58,gap,-10)
disc('Switch bezel',6.36,-3.04,black,-4)
disc('Barrel ferrule',3.64,-2.8,steel,-3.3)
disc('Key barrel',3.14,-2.64,alloy,-3)
plate('Keyway',0,0,.78,4.58,-2.47,gap,.38)
for t in [-1.28,-.65,0,.65,1.28]:
    stroke([(5.54*sin(t),5.54*cos(t)),(5.97*sin(t),5.97*cos(t))],-2.93,.075,white)
for label,u,v,size,angle in [('OFF',0,4.63,1.16,0),('ON',4.2,2.1,1.13,-1.1),('LOCK',-4.6,.45,1.02,1.47)]:
    printD(label,u,v,size,-2.91,white)
    rotation=C.objects[-1].rotation_euler
    rotation.x=1.2757; rotation.rotate_axis('Z',angle)
# Folded shopping hook with separate hinge knuckles and seat release.
def D(u,v,h=0): return (face(u,192-v)[0]-h,-u,192-v)
for r,h,a in [(10.4,.84,gap),(9.8,1.53,black),(7.27,1.77,gap)]: disc('Hook dish',r,h,a,-2)
for start,end in [(.49,3.09),(3.2,5.84)]:
    stroke([(7.93*cos(start+(end-start)*i/40),7.93*sin(start+(end-start)*i/40)) for i in range(41)],4.15,2.08,tyre,'Folding ring')
rod(D(8,-8,4),D(8,8,4),1.55,steel,'Hinge pin')
for lo,hi in [(-7.8,-3.8),(-3.55,3.55),(3.8,7.8)]: rod(D(8,lo,4),D(8,hi,4),2.39,black,'Hook hinge')
for r,h,a in [(3.64,1,gap),(3.1,1.48,black)]:
    skin('Seat release',[[D(-15+r*x,-2+r*y,t) for x,y in ring()] for t in (-1,h)],a,0,False,.2)
stroke([(-16.3,-2),(-16,-2.9),(-15.4,-2.9),(-15,-1.1),(-14.1,-1.1),(-13.8,-2)],1.6,.19,white,'Release symbol',True)
D=dial_plane
for a in [ink,lcd,tyre]:
    if a!=tyre: a.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.085
mix.inputs[0].default_value=.012
# Flush mount the outer script emblem on the convex apron.
for o in list(C.objects):
    if o.type=='FONT' and o.data.body=='Vespa' and o['section'].startswith('Insignia'):
        b.context.view_layer.update()
        m=b.data.meshes.new_from_object(o.evaluated_get(b.context.evaluated_depsgraph_get()))
        m.transform(o.matrix_world)
        for vert in m.vertices: project(vert.co,front,0,.48)
        emblem=obj('Apron lettering',m); b.data.objects.remove(o,do_unlink=True)

# Centre the evaluated body on its parking bay, front wheel toward the door.
b.context.view_layer.update()
graph=b.context.evaluated_depsgraph_get()
points=[]
for o in C.objects:
    if o.hide_render: continue
    part=o.evaluated_get(graph)
    mesh=part.to_mesh()
    matrix=part.matrix_world.copy()
    points.extend(matrix@v.co for v in mesh.vertices)
    part.to_mesh_clear()
lo,hi=[Vector([fn(p[i] for p in points) for i in range(3)]) for fn in (min,max)]
factor=LENGTH/(hi.x-lo.x)
center=Vector(GARAGE_CENTER)
slab=next((o for o in S.objects if o.name.startswith('Main foundation')),None)
frame=slab.matrix_world.copy() if slab else Matrix.Identity(4)
transform=(frame @ Matrix.Translation(center) @ Matrix.Rotation(PARKING_ANGLE,4,'Z') @
           Matrix.Scale(factor,4) @ Matrix.Translation((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z)))
for part in C.objects:
    if not part.parent: part.matrix_world=transform@part.matrix_world
b.context.view_layer.update()
print('Vespa dimensions (length, width, height):',tuple((hi-lo)*factor))

"""Bake static garage props once, rather than evaluating modifiers every frame."""
import bpy
import bmesh
from mathutils import Matrix


def batch(collection, label, budget, origin):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    parts = list(collection.objects)
    batches = {}
    offset = Matrix.Translation(origin)
    for obj in parts:
        if obj.hide_render:
            continue
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        if mesh.polygons:
            mat = obj.active_material
            if mat not in batches:
                batches[mat] = bmesh.new()
            mesh.transform(offset.inverted() @ evaluated.matrix_world)
            batches[mat].from_mesh(mesh)
        evaluated.to_mesh_clear()
    output = []
    for mat, bm in batches.items():
        name = label + ' | ' + (mat.name if mat else 'Detail')
        data = bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        if mat:
            data.materials.append(mat)
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.matrix_world = offset
        output.append(obj)
    def count(o):
        return len(o.data.loop_triangles)
    total = sum(map(count, output))
    # Protect small material groups such as badges and lamp lenses.
    fixed = sum(count(o) for o in output if count(o)<1500)
    ratio = max(.28, min(1., (budget-fixed)/max(1,total-fixed)))
    for obj in output:
        if count(obj)>=1500 and ratio<1:
            obj.modifiers.new('Walkthrough reduction','DECIMATE').ratio = ratio
    bpy.context.view_layer.update()
    baked = [(o,bpy.data.meshes.new_from_object(o.evaluated_get(graph))) for o in output if o.modifiers]
    unused = set()
    for obj, data in baked:
        unused.add(obj.data)
        obj.modifiers.clear()
        obj.data = data
    for obj in parts:
        unused.add(obj.data)
    bpy.data.batch_remove(ids=parts)
    bpy.data.batch_remove(ids=[d for d in unused if d and not d.users])
    bpy.context.view_layer.update()
    print('Walkthrough',label,len(output),'objects',total,'to',sum(map(count,output)),'triangles')

batch(C, 'Vespa', 120000, frame @ center)
