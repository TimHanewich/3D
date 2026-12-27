# BMW G 310 R study | Blender 4.x | Run Script. Builds a separate scene.
import bpy, math
from math import sin,cos,pi,tau
from mathutils import Vector
b=bpy; op=b.ops; sc=b.data.scenes.new('310 R | Studio'); b.context.window.scene=sc
S=.00132
P=lambda p:Vector(((p[0]-810)*S,-p[1]*S,(1004-p[2])*S))
def paint(name,h,m=.0,r=.35):
 a=b.data.materials.new(name); a.use_nodes=True; c=tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1,); a.diffuse_color=c
 n=a.node_tree.nodes.get('Principled BSDF'); n.inputs['Base Color'].default_value=c; n.inputs['Metallic'].default_value=m; n.inputs['Roughness'].default_value=r; return a
W=paint('Pearl white','f3f6f3',.18,.22); B=paint('Racing blue','0063ae',.48,.21); K=paint('Enamel','191a1b',.52,.27); T=paint('Tyre','202022',0,.67); D=paint('Graphite','393b3d',.62); A=paint('Alloy','c4c7c6',.82,.24); H=paint('Chrome','e4e6e5',.96,.16); G=paint('Anodized gold','eba92b',.76,.23); L=paint('Saddle','303033',0,.58); R=paint('Tail lamp','ac1015',.3,.17); O=paint('Amber','ff6705'); F=paint('Lens','aec4ca',.6,.12); C=paint('Caliper','b99d74',.57); J=paint('Recess','090a0b')
def finish(o,m,e=0):
 o.name=group+' | '+m.name; o.data.materials.append(m)
 if e:
  v=o.modifiers.new('Edge radius','BEVEL'); v.width=e*S; v.segments=3; v.harden_normals=True
 return o
def mesh(v,f,m,e=0,smooth=False):
 d=b.data.meshes.new(group); d.from_pydata([P(p) for p in v],[],f); d.update(); o=b.data.objects.new(group,d); sc.collection.objects.link(o)
 for p in d.polygons:p.use_smooth=smooth
 return finish(o,m,e)
def rod(a,c,r,m,e=0,r2=None,n=32):
 u=P(c)-P(a); op.mesh.primitive_cone_add(vertices=n,radius1=r*S,radius2=(r2 if r2 is not None else r)*S,depth=u.length,location=(P(a)+P(c))/2); o=b.context.object; o.rotation_euler=u.to_track_quat('Z','Y').to_euler()
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return finish(o,m,e)
def disc(x,y,z,r,w,m,e=1,n=48):return rod((x,y-w/2,z),(x,y+w/2,z),r,m,e,n=n)
def line(p,r,m):
 d=b.data.curves.new(group,'CURVE'); d.dimensions='3D'; d.bevel_depth=r*S; d.bevel_resolution=3; d.resolution_u=8; d.use_fill_caps=True; s=d.splines.new('BEZIER'); s.bezier_points.add(len(p)-1)
 for q,a in zip(s.bezier_points,p):q.co=P(a); q.handle_left_type=q.handle_right_type='AUTO'
 o=b.data.objects.new(group,d); sc.collection.objects.link(o); return finish(o,m)
def panel(p,y,w,m,e=3,bulge=0):
 # outline in reference pixels; optional individual lateral offsets
 n=len(p); sign=1 if y>=0 else -1; v=[(a[0],y+sign*((a[2] if len(a)>2 else 0)+k),a[1]) for k in (-w,0) for a in p]; f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; f.append(tuple(reversed(range(n))))
 if bulge:
  v.append((sum(a[0] for a in p)/n,y+sign*bulge,sum(a[1] for a in p)/n)); f.extend((n+i,n+(i+1)%n,2*n) for i in range(n))
 else:f.append(tuple(range(n,2*n)))
 import bmesh
 o=mesh(v,f,m,e); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def loft(rows,m,power=.64,sub=2):
 v=[]; f=[]; n=32; sp=lambda a:math.copysign(abs(a)**power,a)
 for i,(x,w,t,h) in enumerate(rows):
  for j in range(n):
   a=tau*j/n; v.append((x,w*sp(cos(a)),(t+h+(h-t)*sp(sin(a)))/2)); k=i*n+j; l=i*n+(j+1)%n
   if i:f.append((k-n,l-n,l,k))
 f += [tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]; o=mesh(v,f,m,0,True); o.modifiers.new('Form','SUBSURF').levels=sub; return o
def ring(x,y,z,profile,m):
 v=[]; f=[]; n=len(profile)
 for i in range(128):
  a=i*tau/128
  for j,(r,d) in enumerate(profile):
   v.append((x+r*cos(a),y+d,z+r*sin(a))); k=i*n+j; l=i*n+(j+1)%n; f.append((k,l,(l+n)%(128*n),(k+n)%(128*n)))
 return mesh(v,f,m,0,True)
def bolt(x,y,z,r=6):
 s=1 if y>0 else -1; disc(x,y,z,r+2,4,K); disc(x,y+s*3,z,r,5,A,1,6); disc(x,y+s*6,z,r*.45,1,D,0,6)
def label(txt,x,y,z,size,m,angle=0):
 op.object.text_add(location=P((x,y,z)),rotation=(pi/2,angle,0)); o=b.context.object; o.data.body=txt; o.data.size=size*S; o.data.align_x='CENTER'; o.data.align_y='CENTER'; o.data.extrude=.00045; o.data.shear=.2; finish(o,m)
for x,front in [(296,False),(1352,True)]:
 group='Front wheel' if front else 'Rear wheel'; z=771; w=57 if front else 74
 ring(x,0,z,[(170,-w*.65),(176,-w*.94),(193,-w),(214,-w*.83),(229,-w*.48),(233,-w*.22),(233,w*.22),(229,w*.48),(214,w*.83),(193,w),(176,w*.94),(170,w*.65)],T)
 ring(x,0,z,[(153,-42),(156,-49),(175,-49),(180,-41),(177,41),(175,49),(156,49),(153,42)],K)
 def pt(a,r,y):return (x+r*cos(a),y,z+r*sin(a))
 for s in (-1,1):
  ring(x,s*49,z,[(161,-2),(164,-2),(164,2),(161,2)],D)
  for i in range(32):
   a=i*tau/32; line([pt(a+.13,198,s*w*.96),pt(a+.09,215,s*w*.81),pt(a,229,s*w*.46),pt(a-.03,232,s*w*.28)],1.6,J)
 for i in range(5):
  a=i*tau/5+.19
  for s in (-1,1):
   p=[pt(a+q*s,r,0) for q,r in [(0,21),(.21,85),(.16,122),(.23,155),(.09,160),(.065,126),(.03,97),(-.12,39)]]; panel([(u,h) for u,_,h in p],19,38,K,4)
 disc(x,0,z,46,132,K,5); rr=114 if front else 87; y=69
 ring(x,y,z,[(rr-23,-3),(rr,-3),(rr,3),(rr-23,3)],A)
 for i in range(6):
  a=tau*i/6; rod(pt(a,25,y),pt(a+.28,rr-15,y),9,A); u,_,h=pt(a+.28,rr-18,y); bolt(u,74,h,4)
  for j in range(7):
   u,_,h=pt(a+j*tau/42,rr-7-j%3*4,y); disc(u,72.4,h,2.5,1,J,0,12)
 disc(x,0,z,20,222,D); bolt(x,113,z,12)
group='Swingarm and drive'
for s in (-1,1):
 panel([(279,758),(454,678),(703,713),(728,777),(633,779),(312,809),(277,795)],s*100,25,D,7)
 panel([(310,765),(520,714),(643,738),(531,760),(310,793)],s*103,4,K,3)
 bolt(298,s*110,785,13)
disc(296,-79,771,74,9,D); disc(712,-79,749,36,9,D)
for i in range(42):
 for s in (-1,1):disc(296+i*10,-86,766-i*.47+s*(73-i*.91),5,9,K,1,12)
group='Trellis'
for s in (-1,1):
 for a,c in [((335,395),(748,626)),((467,469),(777,483)),((598,538),(729,463)),((736,620),(666,513)),((685,733),(850,499)),((712,704),(1032,556)),((767,585),(747,478)),((837,505),(1136,357)),((1023,555),(1154,409)),((732,710),(985,800))]:
  rod((a[0],s*89,a[1]),(c[0],s*89,c[1]),10,K,2)
 panel([(465,468),(726,471),(652,566),(536,572)],s*76,74,L,4)
rod((584,0,694),(736,0,510),16,D); line([(596+111*i/288+29*cos(i*tau/32),29*sin(i*tau/32),674-136*i/288+23*cos(i*tau/32)) for i in range(289)],7,W)
group='Single cylinder'
loft([(740,57,683,798),(780,110,658,837),(947,124,651,836),(1037,65,694,799)],D,.34)
rod((926,0,692),(862,0,521),92,K,6,n=8)
for i in range(9):rod((926-i*7,0,690-i*18),(924-i*7,0,685-i*18),96,D,2,n=8)
for s in (-1,1):
 for x,z,r in [(858,749,73),(965,732,45),(1006,762,28)]:
  for y,rad,m in [(108,r,K),(121,r-5,D),(131,r*.69,K),(137,r*.64,D)]:disc(x,y*s,z,rad,13,m,4)
  for i in range(10):bolt(x+r*cos(i*tau/10),s*130,z+r*sin(i*tau/10),4)
 panel([(685,709),(752,609),(842,657),(764,703),(777,807),(735,798)],s*143,24,D,5)
 panel([(727,680),(760,629),(810,657),(751,691)],s*146,4,K,2)
 panel([(503,655),(675,698),(713,777),(607,770),(514,706)],s*141,19,D,5); panel([(522,677),(663,713),(681,761),(611,750)],s*144,4,K)
 for x,z in [(713,708),(749,715),(740,770),(518,683),(693,813)]:bolt(x,s*150,z,7)
 for x,z in [(694,807),(515,675)]:rod((x,s*135,z),(x-10,s*223,z-12),11,A,2,n=8)
label('BMW',859,145,749,32,D,.14)
line([(938,145,726),(968,145,652),(1047,86,635),(1062,75,552)],12,K)
for i in range(14):rod((1093-i*3,-104,529+i*11),(1093-i*3,104,529+i*11),6,D,1,n=6)
loft([(764,50,858,867),(813,103,831,882),(972,123,834,876),(1050,106,755,890),(1110,36,855,870)],K,.42)
group='Exhaust'
line([(880,0,561),(773,0,590),(790,15,777),(717,70,802),(615,145,825),(525,169,783)],19,H)
for a,c,r,t,m in [((552,169,793),(480,169,764),20,52,H),((525,169,790),(222,169,620),46,83,K),((222,169,620),(190,169,604),82,46,H),((190,169,604),(182,169,600),44,30,J)]:rod(a,c,r,m,4,t,64)
panel([(310,589),(504,716),(553,781),(533,812),(463,788),(330,654)],246,18,H,8,18)
for x,z in [(367,633),(493,779),(520,745)]:bolt(x,264,z)
group='Tank and tail'
loft([(711,68,392,418),(731,111,331,476),(849,157,251,494),(892,161,253,494),(1012,152,274,461),(1072,108,307,418),(1098,69,379,410)],W)
disc(900,0,280,19,62,D); rod((895,0,258),(895,0,253),37,A,2)
loft([(222,26,334,340),(299,91,327,390),(441,112,363,490),(565,92,423,489),(757,73,428,478)],K)
loft([(247,59,322,339),(264,94,309,345),(395,116,316,369),(469,106,326,396),(488,103,386,465),(577,97,411,483),(681,77,423,472),(714,82,391,477),(786,89,437,465)],L,.48)
panel([(302,368),(110,401),(67,414),(76,438),(121,440),(100,483),(56,542),(72,542),(118,479),(134,434),(286,394)],36,72,K,3); panel([(68,414),(112,404),(119,435),(76,433)],40,80,F)
for s in (-1,1):
 panel([(236,339),(412,372),(536,481),(471,483),(330,375)],s*110,42,W,5,10)
 line([(225,s*82,338),(306,s*116,362),(374,s*113,433)],6,K)
 panel([(679,493,-65),(720,476,-59),(798,478,-19),(852,452),(1084,416),(1190,474,-64),(981,531),(853,507),(794,548,-28)],s*159,55,B,5,18)
 panel([(714,397,-64),(745,342,-46),(888,308),(1126,377,-46),(1178,463,-76),(1081,417),(857,452),(798,477,-21),(753,476,-50),(784,441,-45)],s*156,36,W,6,10)
 panel([(812,523),(852,506),(981,528),(1066,661),(1012,660),(964,586)],s*153,40,K,6,8)
 panel([(976,539),(1197,484,-45),(1275,515,-67),(1126,611,-15),(1082,691,-29),(1032,670,-21)],s*172,32,W,5,19)
 panel([(1026,539),(1058,530),(1147,550),(1130,565),(1094,568),(1134,602),(1116,601),(1041,559),(1094,550)],s*194,3,B,1)
 for r,m,d in [(25,A,0),(23,J,2),(13,W,4)]:disc(1075,s*(181+d),457,r,3,m)
 for j in (0,2):panel([(1075,457)]+[(1075+13*cos((j+i/10)*pi/2),457+13*sin((j+i/10)*pi/2)) for i in range(11)],s*188,2,B,.2)
 bolt(795,s*148,530,4)
label('B M W',1075,189,440,7,W)
group='Fork and brakes'
for s in (-1,1):
 def fork(t):return (1119+244*t,s*94,282+505*t)
 for a,c,r,m in [(0,.72,21,G),(.71,.88,16,H),(.86,1,23,K),(.31,.36,26,A),(.02,.06,25,A),(.69,.72,23,G)]:rod(fork(a),fork(c),r,m,2)
 bolt(1363,s*120,787,11)
 panel([(1248,577),(1273,565),(1295,610),(1270,620)],s*120,8,O)
 panel([(1280,579),(1350,575),(1374,616),(1398,763),(1371,756)],s*124,19,W,5,8)
 for x,z in [(1339,636),(1367,701)]:bolt(x,s*135,z,5)
line([(1185,80,480),(1158,78,621),(1221,83,671),(1244,83,724)],4,K)
panel([(1213,795),(1225,711),(1245,688),(1278,722),(1263,767)],104,58,C,8,7)
for z in (713,777):bolt(1235,110,z)
# Front mudguard, curved across the tyre
v=[]; f=[]
for i in range(41):
 a=3.72+1.4*i/40
 for j in range(17):
  q=(j-8)/8; r=244-23*q*q; v.append((1352+r*cos(a),78*q,771+r*sin(a))); k=i*17+j
  if i*j:f.append((k-18,k-17,k,k-1))
mesh(v,f,W,0,True).modifiers.new('Shell','SOLIDIFY').thickness=.006
group='Headlight and cockpit'
loft([(1142,53,303,437),(1226,106,284,469),(1297,85,331,456),(1340,46,407,445)],K,.51)
for s in (-1,1):
 panel([(1162,320),(1233,335),(1302,394),(1329,457),(1211,424),(1218,382)],s*107,27,B,4,10)
 panel([(1172,270),(1220,211),(1276,294),(1190,292)],s*68,68,D,6)
 rod((1199,s*73,319),(1200,s*159,313),7,K); disc(1200,s*162,313,12,28,F); disc(1200,s*178,313,6,5,O)
 line([(1139,0,281),(1115,s*67,244),(1068,s*144,226),(1034,s*285,242)],9,H)
 rod((1072,s*151,225),(1044,s*286,243),17,T,3); disc(1044,s*289,243,13,15,K)
 line([(1105,s*164,230),(1105,s*182,155),(1080,s*219,119),(1047,s*264,104)],5,K)
 panel([(1026,116),(1027,67),(1043,44),(1069,55),(1104,116),(1099,142)],s*290,53,K,10,12)
 rod((1023,s*264,90),(1029,s*264,90),30,F,2)
 line([(1085,s*138,233),(1119,s*192,244),(1091,s*300,274)],4,A)
 for j in range(3):line([(1070+j*9,s*144,245),(1165,s*87,274+j*7),(1132,s*67,386)],3,K)
label('310',1251,120,393,26,W,.48)
for a,c,r,m in [((1280,0,395),(1305,0,382),66,D),((1304,0,382),(1315,0,377),58,H),((1315,0,377),(1321,0,374),51,F)]:rod(a,c,r,m,3,n=8)
for z in (356,389):rod((1334-(389-z)*.5,-41,z),(1334-(389-z)*.5,41,z),5,W)
rod((1220,0,260),(1196,0,242),46,K,4,n=8)
group='Studio'
sc.world=b.data.worlds.new('Soft white'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(.72,.72,.72,1); bg.inputs[1].default_value=.65
op.mesh.primitive_plane_add(size=200,location=(0,0,-.002)); finish(b.context.object,W)
def aim(o):o.rotation_euler=(Vector((0,0,.63))-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((1,-3,4),320,3),((-3,-1,2),180,2),((0,3,4),450,3)]:
 op.object.light_add(type='AREA',location=loc); o=b.context.object; o.data.energy=power; o.data.shape='DISK'; o.data.size=size; aim(o)
for name,loc in [('Three quarter',(3.7,-3.4,1.77)),('Reference profile',(0,-5,.63))]:
 op.object.camera_add(location=loc); o=b.context.object; o.name=name; aim(o); o.data.type='ORTHO'; o.data.ortho_scale=2.17; sc.camera=o
sc.render.resolution_x=1620; sc.render.resolution_y=1080; sc.render.resolution_percentage=100; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=True
op.object.select_all(action='DESELECT')
