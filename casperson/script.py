# Caspersen Beach | Blender 4.x | Run from the Text Editor
import bpy as b, random as R, bmesh
from math import *
from mathutils import Vector as V
R.seed(716)
u=R.uniform
D=b.data
s=D.scenes.new('Caspersen | Gulf drive')
b.context.window.scene=s
s.render.engine='CYCLES'
s.cycles.samples=5
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=1
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=50
s.render.fps=24
s.render.filepath='//Caspersen/ride_'
s.world=D.worlds.new('Marine haze');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.81,.87,1,1);bg.inputs[1].default_value=1.25
def obj(n,d=None,p=(0,0,0),parent=None):
 o=D.objects.new(n,d);s.collection.objects.link(o);o.parent=parent;o.location=p;return o
sun=obj('Cloud filtered sun',D.lights.new('Sun','SUN'));sun.data.energy=1.15;sun.data.angle=.55;sun.rotation_euler=(.42,-.54,0)
def mat(n,c,r=.75,m=0,f=0):
 a=D.materials.new(n);a.use_nodes=True;a.diffuse_color=(*c,1);t=a.node_tree;q=t.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*c,1);q.inputs['Metallic'].default_value=m;q.inputs['Roughness'].default_value=r
 if f:
  N=t.nodes.new;L=t.links.new;g=N('ShaderNodeNewGeometry');noise=N('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=f;noise.inputs['Detail'].default_value=6;L(g.outputs['Position'],noise.inputs[0]);ramp=N('ShaderNodeValToRGB');L(noise.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],q.inputs[0]);
  for e,k in zip(ramp.color_ramp.elements,[.36,1.64]):e.color=(*(v*k for v in c),1)
  grain=N('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=65 if n!='Gulf' else 2;L(g.outputs['Position'],grain.inputs[0]);z=N('ShaderNodeBump');z.inputs['Strength'].default_value=.25;z.inputs['Distance'].default_value=.004 if n!='Gulf' else .055;L(grain.outputs[0],z.inputs['Height']);L(z.outputs[0],q.inputs['Normal'])
 return a
road=mat('Shell asphalt',(.36,.32,.32),f=.55);sand=mat('Coral sand',(.51,.46,.41),f=2);wood=mat('Salt wood',(.18,.145,.1),f=6);sea=mat('Gulf',(.25,.34,.36),.17,.35,1);black=mat('Rubber',(.009,.008,.012));glass=mat('Smoked glass',(.008,.014,.022),.1,.42);blue=mat('Midnight enamel',(.012,.028,.06),.17,.48);silver=mat('Alloy',(.47,.48,.5),.28,.5);chrome=mat('Chrome',(.82,.84,.88),.065,1);white=mat('Ivory',(.8,.78,.71));yellow=mat('Amber',(.95,.56,.025));red=mat('Brake',(.45,.012,.008),.2);teal=mat('Lagoon',(.015,.15,.2));leaf=[mat('Native foliage',c) for c in [(.045,.072,.018),(.105,.138,.035),(.17,.19,.055),(.24,.165,.088),(.068,.115,.043)]]
def mesh(n,v,h,a):
 d=D.meshes.new(n);d.from_pydata(v,[],h);d.materials.append(a);d.update();return d
def primitive(k):
 bm=bmesh.new()
 if k==0:bmesh.ops.create_cube(bm,size=1)
 elif k==1:bmesh.ops.create_cone(bm,segments=32,radius1=1,radius2=1,depth=1,cap_ends=True)
 else:bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=1)
 d=D.meshes.new('Form');bm.to_mesh(d);bm.free();return d
forms=[primitive(i) for i in range(3)];cache={}
def shape(k,p,scale,a,parent=None,bev=0):
 key=(k,a,scale if bev else None,bev)
 if key not in cache:
  d=forms[k].copy();d.materials.append(a);cache[key]=d
  if bev:
   for v in d.vertices:v.co=V(tuple(x*y for x,y in zip(v.co,scale)))
  if k==2:
   for face in d.polygons:face.use_smooth=True
 o=obj(a.name,cache[key],p,parent)
 if bev:z=o.modifiers.new('Soft edge','BEVEL');z.width=bev;z.segments=4
 else:o.scale=scale
 return o
def box(p,d,a,P=None,w=0):return shape(0,p,d,a,P,w)
def ball(p,d,a,P=None):return shape(2,p,d,a,P)
def rod(p,q,r,a,P=None):
 v=V(q)-V(p);o=shape(1,V(p)+v*.5,(r,r,v.length),a,P);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def text(st,p,size,a,P):
 d=D.curves.new(st,'FONT');d.body=st;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.materials.append(a);o=obj(st,d,p,P);o.rotation_euler.x=pi/2;return o
# Road and sloping shore
def x(y):return 5-5*cos(pi*max(0,min(1,(y-5)/36)))
def gap(y):return any(l<y<h for l,h in [(10,13),(22,32),(47,51),(57,65),(86,95),(110,114)])
for side in [-1,1]:
 v=[];h=[];idx=[]
 for i in range(641):
  y=i*.5-30;edge=3.12+u(-.075,.075)+.08*sin(y*2)
  for j,(dx,z) in enumerate([(0,.025),(edge,0),(4.4,-.02),(7,.02 if gap(y) else u(.16,.36)),(11,-.38),(21,-1.6),(38,-3)]):
   v.append((x(y)+side*dx,y,z if side>0 else min(0,z) if j<3 and j else (.025 if not j else -.04)))
   if i and j:
    k=len(v)-1;h.append((k-8,k-7,k,k-1)[::side]);idx.append((2 if 60<y<65 or 119<y<125 else 0) if j==1 else 1)
 d=mesh('Verge',v,h,road);d.materials.append(sand);d.materials.append(mat('Repair',(.22,.2,.21),f=1));d.polygons.foreach_set('material_index',idx);obj('Coastal road',d)
box((410,100,-1.21),(800,1400,.1),sea)
# Linked fan palms, sea grape and dune grass
Z=V((0,0,1))
def plant(kind):
 v=[];h=[];ids=[]
 def face(points,m):
  h.append(tuple(range(len(v),len(v)+len(points))));v.extend(points);ids.append(m)
 for i in range([42,730,55][kind]):
  a=i*2.39996;A=V((cos(a),sin(a),0));B=Z.cross(A)
  if kind==0:
   t=i/42;root=Z*(t*.48-.32);axis=A*(.4+.62*sin(pi*t))+Z*(2*t-.86);base=root+axis*.55;m=3 if i<13 else R.choice([0,1,2,4]);face([root-B*.025,root+B*.025,base+B*.018,base-B*.018],m)
   for j in range(-10,11):
    vec=axis*(.95-.003*j*j)+B*j*.069;mid=base+vec*.6+Z*.13;tip=base+vec*u(.88,1.1)-Z*u(.07,.48)*(1.4-t);face([base,mid-B*.026,tip,mid+B*.026],m)
  elif kind==1:
   z=u(-1,1);p=(A*sqrt(1-z*z)+Z*z)*u(.63,1.05);w=B*u(.075,.16);l=A*.11+Z*u(-.12,.14);face([p-w,p-l,p+w,p+l],R.choice([0,0,1,4,2]))
  else:
   p=A*u(0,.16);mid=p+A*.09+Z*u(.12,.26);face([p,mid-B*.012,mid+A*u(.03,.22)+Z*u(-.08,.23),mid+B*.012],R.randrange(5))
 d=mesh('Botanical cluster',v,h,leaf[0]);[d.materials.append(m) for m in leaf[1:]];d.polygons.foreach_set('material_index',ids);return d
plants=[[plant(k) for _ in range(3)] for k in range(3)]
def grow(k,p,size):
 o=obj(['Sabal','Sea grape','Oats'][k],R.choice(plants[k]),p);o.scale=(size,size,size*u(.78,1.15));o.rotation_euler.z=u(0,tau)
def palm(X,y,H):
 p=(X+u(-.5,.5),y,H);rod((X,y,-.5),p,.17,wood);grow(0,p,u(.78,1.14))
for side in (-1,1):
 for i in range(420):
  y=i*.68-16;X=x(y)
  if side<0 and 128<y<161:continue
  if side>0 and gap(y):continue
  if i%3==0:palm(X+side*u(4.7,8.4),y,u(2,6))
  if not(side<0 and 15<y<22):
   for offset in (u(4.4,5.7),u(6,9)):grow(1,(X+side*offset,y,u(.5,1.4)),u(.8,1.68))
  if y<165:
   for j in range(12):grow(2,(X+side*u(3.2,4.85),y+u(0,.65),-.04),u(.45,1.45))
 for y in range(4,174,2):
  if side<0 and 128<y<160:continue
  X=x(y)+side*3.68;rod((X,y,-.18),(X,y,.65),.075,wood)
  if y<35:box((X,y-.078,.54),(.11,.02,.11),yellow)
sg=obj('Park entry',None,(x(20)-4.8,20,1.6));sg.rotation_euler.z=.43
for X in (-.71,.71):box((X,0,-.85),(.1,.1,1.8),teal,sg)
box((0,0,0),(2.15,.12,1.14),teal,sg);box((0,-.07,-.08),(2.1,.03,.69),white,sg);text('Caspersen',(0,-.09,.005),.36,wood,sg);text('B E A C H',(0,-.09,-.27),.16,teal,sg)
# Parking court. Positions in metres.
box((-5,144,-.045),(23,32,.14),sand);box((5.95,143,-.04),(2,14,.15),sand)
for X in (10,11.5):rod((X,151,0),(X,151,1.1),.09,yellow)
for X in range(-14,6,2):
 rod((X,136,0),(X,136,1),.07,wood);palm(X,134.8,u(3,5));grow(0,(X,135,.55),.48)
 for j in range(8):
  def knot(t):return (X+t*2,136,.85-.21*sin(pi*t))
  rod(knot(j/8),knot((j+1)/8),.018,wood)
for X in (-1,-4,-7):box((X,137,.09),(1.9,.18,.14),road,None,.025)
box((-3,155,4.6),(8,5,.22),wood);box((-3,156,2.35),(7,.3,4.6),wood)
for i in range(13):box((-6+i*.39,152.7,2.3),(.085,.09,4.6),silver)
for i in range(5):box((-5+i*.63,152,.45),(.55,.57,.87),teal if i>2 else road,None,.055)
for i in range(26):palm(u(-15,6),u(157,161),u(3,6))
def car(X,y,L,H,a,angle):
 P=obj('Parked vehicle',None,(X,y,.03));P.rotation_euler.z=angle
 box((0,0,.61),(1.82,L,.83),a,P,.19);box((0,-.31,(H+.86)/2),(1.69,L-1.37,H-.86),glass,P,.22);box((0,-.31,H-.045),(1.55,L-1.58,.11),a,P,.05)
 for j in (-1,1):
  box((j*.84,-.41,(H+.9)/2),(.045,.1,H-.9),black,P);box((j*.62,-L/2,.79),(.43,.07,.15),red,P,.03)
  for k in (-1,1):
   Y=k*(L/2-.82);rod((j*.74,Y,.33),(j*.97,Y,.33),.33,black,P);rod((j*.97,Y,.33),(j*.98,Y,.33),.212,silver,P)
   for n in range(6):rod((j*.99,Y,.33),(j*.99,Y+.19*cos(n*pi/3),.33+.19*sin(n*pi/3)),.019,chrome,P)
 box((0,-L/2-.01,.51),(.33,.04,.16),white,P)
car(-4,139,4.55,1.46,silver,pi);car(-7,139.5,5.55,2.34,white,pi);car(3,149,4.7,1.73,silver,-.4)
# Cockpit relative to rider eye
P=obj('Scooter');cam=obj('Helmet',D.cameras.new('Wide'),parent=P);s.camera=cam;cam.data.lens=23;cam.data.clip_start=.012;cam.data.clip_end=1000
ball((0,.51,-.398),(.135,.113,.116),blue,P);box((0,.5,-.41),(.57,.12,.102),blue,P,.048)
for j in (-1,1):
 p=V((j*.402,.46,-.258));rod((j*.21,.5,-.41),p,.005,chrome,P);normal=V((-j*.31,-1,.215)).normalized()
 for off,r,m in [(0,.064,chrome),(.004,.061,black),(.008,.057,chrome)]:
  o=ball(p+normal*off,(r,r,.009),m,P);o.rotation_euler=normal.to_track_quat('Z','Y').to_euler()
 rod((j*.25,.5,-.41),(j*.405,.5,-.41),.019,black,P);rod((j*.13,.55,-.42),(j*.14,.59,-.316),.004,chrome,P);ball((j*.14,.59,-.316),(.011,.01,.017),silver,P)
 ball((j*.349,.47,-.41),(.055,.068,.042),black,P)
 for i in range(4):ball((j*(.315+i*.022),.49,-.389),(.011,.049,.027),white,P)
# Phone assembled below with the navigation overlay.
shield=mat('Smoke acrylic',(.1,.17,.22));t=shield.node_tree;q=t.nodes.new('ShaderNodeBsdfTransparent');q.inputs[0].default_value=(.83,.87,.91,1);t.links.new(q.outputs[0],t.nodes.get('Material Output').inputs[0]);v=[];h=[]
for i in range(49):
 a=i*pi/48;X=.25*cos(a);Y=.615-.045*cos(a)**2;v.extend([(X,Y,-.38),(X,Y,-.298+.09*sin(a))]);k=i*2
 if i:h.append((k-2,k,k+1,k-1));rod(v[-3],v[-1],.001,shield,P)
obj('Windscreen',mesh('Screen',v,h,shield),parent=P)
# Instrument tooling in reference-image coordinates. Positive relief faces rider.
G=obj('Vespa | instrument carrier',None,(0,.413,-.354),P);G.rotation_euler.x=-.70;G.scale=(.00051,)*3
def pt(x,y,d):return (x-864,-d,692-y)
def lit(n,c,power):
 m=mat(n,c,.29);bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=power;return m
amber=lit('Incandescent edging',(1,.31,.055),1.5);ink=lit('Amber printing',(.64,.13,.034),.55);lime=lit('Turn telltale',(.32,1,.032),5);dial=mat('Opaline insert',(.43,.43,.39),.4);porcelain=mat('Pearl fascia',(.61,.62,.6),.32,.15)
def plate(name,path,d,m,passes=3):
 for _ in range(passes):
  path=[(a[0]*(1-t)+c[0]*t,a[1]*(1-t)+c[1]*t) for a,c in zip(path,path[1:]+path[:1]) for t in (.25,.75)]
 o=obj(name,mesh(name,[pt(x,y,d) for x,y in path],[tuple(reversed(range(len(path))))],m),parent=G);return o
def line(points,d,r,m):
 for a,c in zip(points,points[1:]):rod(pt(*a,d),pt(*c,d),r,m,G)
def dot(x,y,d,r,m,h=None):return ball(pt(x,y,d),(r,1.6,h or r),m,G)
def label(st,x,y,d,size,m):return text(st,pt(x,y,d),size,m,G)
outline=[(864,541),(929,553),(983,600),(1061,688),(977,819),(937,837),(791,837),(751,819),(667,688),(745,600),(799,553)]
for scale,d,m in [(1.14,0,blue),(1.035,3,black),(1.012,5,chrome),(.985,7,silver),(.965,9,chrome),(.94,11,porcelain)]:
 o=plate('Rolled bezel',[(864+(x-864)*scale,692+(y-692)*scale) for x,y in outline],d,m);mod=o.modifiers.new('Return lip','SOLIDIFY');mod.thickness=75 if not d else 3
window=[(739,705),(750,653),(789,615),(851,612),(901,652),(934,620),(973,620),(998,644),(999,743),(982,769),(945,772),(912,753),(756,757)]
for k,d,m in [(1.035,12,silver),(1,13,amber),(.968,14,dial)]:plate('Compound light well',[(869+(x-869)*k,692+(y-692)*k) for x,y in window],d,m)
for X,Y,m in [(799,595,glass),(842,582,black),(886,582,glass),(930,595,lime)]:
 dot(X,Y,13,17,silver,14);dot(X,Y,15,15,m,12);dot(X-4,Y-4,16,5,white if m==lime else silver,1.2)
for X in (712,1017):dot(X,689,13,14,glass)
# Hand drawn script and underline
line([(860,594),(858,602),(863,613),(874,599),(864,611),(880,606),(875,611),(879,613),(890,605),(884,608),(890,611),(893,606),(889,616),(899,606),(902,610),(897,612),(911,606),(906,612),(914,606),(914,612),(924,612),(857,614)],15,1.4,blue)
for i in range(91):
 a=radians(198-2.2*i)
 def polar(r):return (829+r*cos(a),703-r*sin(a))
 line([polar(70 if i%5==0 else 75),polar(80)],16,1 if i%5==0 else .55,ink)
 if i%10==0:label(str(i),*polar(62),17,13,ink)
for i in range(0,141,20):
 a=radians(198-2.2*i/1.609);label(str(i),829+42*cos(a),703-42*sin(a),17,8,ink)
label('km/h',831,677,17,7,blue);label('MPH',779,739,17,7,blue)
for X in (808,850):dot(X,700,16,4,glass)
for i,ch in enumerate('106535'):
 X=804+10*i;box(pt(X,730,16),(9.7,2,13),black if i<5 else white,G);label(ch,X,730,18,12,amber if i<5 else black)
needle=obj('mph',None,pt(829,703,21),G);rod((10,0,-3),(-72,0,23),1.55,black,needle);dot(829,703,24,12,glass)
for i in range(13):
 a=radians(130+i*8);line([(957+r*cos(a),658-r*sin(a)) for r in (27,32)],16,.8,ink)
label('F',936,635,17,9,black);label('E',936,681,17,9,black);line([(957,658),(922,657)],18,1.3,black);dot(957,658,20,8,glass)
box(pt(959,727,16),(26,2,32),blue,G);plate('Piaggio diagonal',[(946,743),(972,711),(972,743)],18,white,0);label('P',954,721,19,16,white);label('PIAGGIO',964,738,19,4,blue)
box(pt(829,789,14),(65,5,28),silver,G,2);box(pt(829,789,17),(59,2,23),glass,G);box(pt(885,793,17),(27,14,49),black,G,6)
for j in (-1,1):
 rod((j*.263,.53,-.395),(j*.367,.548,-.374),.004,chrome,P);ball((j*.367,.548,-.374),(.007,)*3,chrome,P);ball((j*.21,.5,-.396),(.019,.02,.029),black,P)
# Illuminated navigation display, mounted to left bar
phone=obj('Coastal navigation',None,(-.265,.416,-.30),P);phone.rotation_euler.x=-.4
water=lit('Map sea',(.035,.54,.86),1);park=lit('Map park',(.44,.74,.16),.8);paper=lit('Map land',(.86,.79,.8),.8)
box((0,0,0),(.084,.018,.176),black,phone,.008);box((0,-.009,0),(.076,.002,.157),paper,phone)
obj('Map shoreline',mesh('Coast',[(-.038,-.0102,.078),(.035,-.0102,.078),(.013,-.0102,.027),(-.038,-.0102,-.045)],[(0,1,2,3)],water),parent=phone)
ball((0,-.0104,-.03),(.037,.0003,.024),park,phone)
for k in range(6):rod((.024,-.011,.04-k*.016),(.037,-.011,.044-k*.016),.00065,white,phone)
rod((0,-.011,-.055),(.026,-.011,.042),.0015,white,phone);ball((0,-.013,-.024),(.003,.001,.004),red,phone);text('My Route     •     Search',(0,-.011,-.067),.005,blue,phone);rod((-.257,.45,-.39),(-.21,.5,-.41),.007,chrome,P)
# distance, look right, downward pitch, roll. One reference per second.
beats=[(0,7,13,0),(6,8,13,1),(12,9,13,2),(18,7,10,2),(24,0,12,0),(30,-13,13,-4),(36,-15,14,-5),(42,17,14,-5),(48,58,12,-3),(54,64,10,0),(60,66,10,2),(66,19,9,1),(72,16,9,0),(78,18,9,0),(84,20,9,0),(90,23,9,0),(96,27,9,0),(102,12,9,0),(108,7,9,0),(114,46,12,0),(120,15,13,-4),(126,0,9,0),(131,-15,14,0),(135,-27,11,0),(138,-48,13,-3),(140,-43,14,-5),(142,-22,23,-4),(144,-12,23,-4),(146,2,39,-6),(147,1,33,0)]
s.frame_end=24*(len(beats)-1)+1
for i in range(len(beats)):s.timeline_markers.new('Still %02d'%(i+1),frame=1+i*24)
for f in range(s.frame_end):
 i=min(f//24,len(beats)-2);t=f/24-i
 def interp(k):
  a,b0,c,d=[beats[max(0,min(len(beats)-1,j))][k] for j in range(i-1,i+3)];return b0+.5*t*(c-a+t*(2*a-5*b0+4*c-d+t*(3*(b0-c)+d-a)))
 y,yaw,pitch,roll=map(interp,range(4));X=x(y)+.96;ang=atan((x(y+.2)-x(y-.2))/.4)
 if y>135:
  a=min(pi/2,(y-135)*pi/14);X-=4.46*(1-cos(a))+max(0,y-142)*1.5;y=135+4.46*sin(a);ang=-a
 P.location=(X,y,1.54+.005*sin(f*.52));P.rotation_euler.z=-ang;cam.rotation_mode='ZXY';cam.rotation_euler=(radians(90-pitch+.12*sin(f*.37)),0,-radians(yaw));cam.rotation_euler.rotate_axis('Z',radians(roll));needle.rotation_euler.y=radians(-35.7+2.2*39*min(1,(s.frame_end-f-1)/150))
 for o in (P,cam,needle):o.keyframe_insert('rotation_euler',frame=f+1)
 P.keyframe_insert('location',frame=f+1)
s.frame_set(1)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
