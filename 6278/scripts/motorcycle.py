# BMW G 310 R | Run after honor.py in the same Blender scene.
import bpy, math
from math import sin,cos,pi,tau
from mathutils import Vector
b=bpy; op=b.ops; house=b.context.scene
honor=house.collection.children.get('HONOR_FH1')
if honor is None or not honor.get('honor_fh1_generated'):
 raise RuntimeError('Run honor.py in this scene before running motorcycle.py.')
sc=b.data.scenes.new('310 R | Build'); b.context.window.scene=sc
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
 s=1 if y>0 else -1
 # Seat hardware on recessed panels using a collar and through-shank.
 if abs(y)>=108:
  reach=55 if abs(y)==264 else (72 if abs(y)==159 else 33)
  disc(x,y-s*reach/2,z,r*.8,reach+2,D,.5)
  disc(x,y-s*6,z,r+1,12,D,1)
 disc(x,y,z,r+2,4,K); disc(x,y+s*3,z,r,5,A,1,6); disc(x,y+s*6,z,r*.45,1,D,0,6)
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
 disc(x,0,z,46,132,K,5); rr=114 if front else 87; y=-69 if front else 69
 ring(x,y,z,[(rr-23,-3),(rr,-3),(rr,3),(rr-23,3)],A)
 for i in range(6):
  a=tau*i/6; rod(pt(a,25,y),pt(a+.28,rr-15,y),9,A); u,_,h=pt(a+.28,rr-18,y); bolt(u,y*74/69,h,4)
  for j in range(7):
   u,_,h=pt(a+j*tau/42,rr-7-j%3*4,y); disc(u,y*72.4/69,h,2.5,1,J,0,12)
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
for x,z in [(367,633),(493,779),(520,745)]:
 disc(x,224,z,9,48,H,2); bolt(x,248,z)
for x,z in [(361,672),(475,745)]:disc(x,202,z,12,53,K,2)
rod((470,165,735),(518,142,683),12,D,2)
rod((513,160,774),(515,147,689),10,D,2)
group='Tank and tail'
# One continuous crown, shoulder and skirt. Bottom lip tucks behind blue trim.
stations=[(710,69,395,402,417),(728,89,344,375,451),(760,108,317,349,481),(798,131,288,333,486),(852,148,255,319,461),(885,153,254,311,455),(934,155,256,324,448),(1005,150,269,345,437),(1052,143,302,362,431),(1084,136,351,374,426),(1127,107,377,398,450),(1172,65,448,455,470)]
v=[]; f=[]
for i,(x,w,t,h,bottom) in enumerate(stations):
 half=[(0,t),(.39*w,t),(.69*w,t+(h-t)*.19),(.93*w,h-5),(w,h),(w,h+4),(.96*w,bottom-12),(.93*w,bottom-3),(.84*w,bottom),(0,bottom)]
 section=half+[(-y,z) for y,z in half[-2:0:-1]]; n=len(section)
 v.extend((x,y,z) for y,z in section)
 if i:
  for j in range(n):
   k=i*n+j; l=i*n+(j+1)%n; f.append((k-n,l-n,l,k))
f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
tank=mesh(v,f,W,0,True); tank.name='Tank | continuous pearl shell'; sub=tank.modifiers.new('Shoulder smoothing','SUBSURF'); sub.levels=2; sub.render_levels=2
rod((895,0,264),(895,0,252),37,A,2)
loft([(222,26,334,340),(299,91,327,390),(441,112,363,490),(565,92,423,489),(757,73,428,478)],K)
loft([(247,59,322,339),(264,94,309,345),(395,116,316,369),(469,106,326,396),(488,103,386,465),(577,97,411,483),(681,77,423,472),(714,82,391,477),(786,89,437,465)],L,.48)
panel([(302,368),(110,401),(67,414),(76,438),(121,440),(100,483),(56,542),(72,542),(118,479),(134,434),(286,394)],36,72,K,3); panel([(68,414),(112,404),(119,435),(76,433)],40,80,F)
for s in (-1,1):
 panel([(236,339),(412,372),(536,481),(471,483),(330,375)],s*110,42,W,5,10)
 line([(225,s*82,338),(306,s*116,362),(374,s*113,433)],6,K)
 panel([(679,493,-65),(720,476,-59),(798,478,-19),(852,452),(1084,416),(1190,474,-64),(981,531),(853,507),(794,548,-28)],s*159,55,B,5,18)
 # White shoulders are integral to the tank shell.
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
 for x,z in [(1339,636),(1367,701)]:bolt(x,s*124,z,5)
line([(1185,-80,480),(1158,-78,621),(1221,-83,671),(1244,-83,724)],4,K)
panel([(1213,795),(1225,711),(1245,688),(1278,722),(1263,767)],-104,58,C,8,7)
for z in (713,777):bolt(1235,-110,z)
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
 line([(1106,0,236),(1106,s*63,236),(1110,s*120,209),(1074,s*161,225),(1044,s*286,243)],9,K)
 rod((1105,s*142,212),(1105,s*165,228),13,K,2)
 rod((1105,s*164,232),(1105,s*176,173),10,K,2)
 disc(1074,s*163,226,30,40,L,5,10)
 panel([(1044,232),(1047,252),(1065,258),(1069,237)],s*180,28,R if s>0 else A,2)
 if s<0:
  disc(1044,-164,224,10,24,J,1,8); disc(1038,-164,224,8,13,A,1,8)
  for u in (-176,-152):
   d=1 if u==-152 else -1
   line([(1046,u-d*3,211),(1046,u,208),(1046,u-d*3,205)],.7,W)
 for t in (187,191,275,279,283):disc(1114-.245*t,s*t,201+.147*t,18,2,J,.5)
 rod((1072,s*151,225),(1044,s*286,243),17,T,3); disc(1044,s*289,243,13,15,K)
 line([(1105,s*164,230),(1105,s*182,155),(1080,s*219,119),(1047,s*264,104)],5,K)
 rod((1047,s*264,104),(1040,s*289,100),10,K,2,15)
 # One tapered shell with a recessed glass face and rolled rim.
 v=[]; f=[]; count=48
 for i,(depth,k) in enumerate([(27,.08),(25,.36),(18,.69),(8,.93),(-7,1),(-12,.98),(-14,.91),(-12,.86),(-13,.45),(-14,.05)]):
  for j in range(count):
   a=tau*j/count; u=cos(a)*k; h=sin(a)*k*(1+.22*u)
   v.append((1040+depth+3*u,s*(311+60*u),75-14*u+40*h)); q=i*count+j; l=i*count+(j+1)%count
   if i:f.append((q-count,l-count,l,q) if s>0 else (q,l,l-count,q-count))
 f.extend([tuple(range(count)),tuple(range(len(v)-count,len(v)))])
 mirror=mesh(v,f,K,0,True); mirror.data.materials.append(F)
 import bmesh
 bm=bmesh.new(); bm.from_mesh(mirror.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(mirror.data); bm.free()
 for p in mirror.data.polygons:
  if max(p.vertices)>=8*count:p.material_index=1
 rod((1074,s*178,226),(1045,s*281,242),12,T,1)
 for j in range(3):line([(1070+j*9,s*144,245),(1165,s*87,274+j*7),(1132,s*67,386)],3,K)
label('310',1251,120,393,26,W,.48)
# End-view profiles: lateral coordinate, height in the side photograph
import bmesh
def face(x,p,depth,m,e=2,slope=0):
 n=len(p); v=[(x+slope*(z-p[0][1])+d,y,z) for d in (0,depth) for y,z in p]
 f=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
 o=mesh(v,f,m,e); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
def paired(p):return [(-y,z) for y,z in reversed(p)]+p
shield=paired([(15,345),(74,327),(90,339),(79,384),(29,441),(13,447)])
for k,d,m in [(1,0,K),(.90,5,H),(.84,9,D),(.76,12,F)]:
 p=[(y*k,385+(z-385)*k) for y,z in shield]; face(1319+.47*(p[0][1]-385)+d,p,-34,m,3,.47)
face(1300,paired([(13,331),(71,309),(80,315),(16,351)]),-36,K,3,.47)
for s in (-1,1):
 line([(1337+.47*(z-385),s*y,z) for y,z in [(63,353),(54,375),(28,383),(0,384)]],3,W)
 for i in range(5):
  y=s*(10+i*9); rod((1321,y,355),(1329,y,371),2,H)
face(1342,paired([(35,399),(16,420)]),-12,H,2,.47)
group='Rear lighting and carrier'
face(64,paired([(65,400),(71,410),(53,444)]),50,K,4,.24)
face(59,paired([(60,404),(64,411),(49,438)]),12,F,3,.24)
face(56,paired([(49,411),(39,429)]),6,R,2,.24)
for i in range(-4,5):rod((55,10*i,419),(52,10*i,419),3,W)
face(79,[(-29,445),(29,445),(29,464),(-29,464)],24,K)
face(76,[(-23,448),(23,448),(23,460),(-23,460)],5,R)
rod((90,-83,482),(90,83,482),7,K)
for s in (-1,1):
 line([(90,s*42,483),(64,s*12,536),(64,0,540)],6,K)
 panel([(77,470),(93,470),(78,521),(62,521)],s*85,8,R,2)
 line([(265,s*36,379),(247,s*84,390),(241,s*135,392)],7,K)
 for x,z,y,d in [(230,391,130,1),(1212,313,149,-1)]:
  p=[(s*(y+a),z+h) for a,h in [(-11,-6),(22,-13),(49,-6),(51,5),(25,12),(-11,7)]]
  face(x,p,d*24,K,4); face(x-d*3,[(s*(y+19)+(u-s*(y+19))*.86,z+(v-z)*.72) for u,v in p],d*5,F)
rod((182,169,600),(175,169,597),24,A,2); rod((175,169,597),(173,169,596),18,J,1)
rod((1220,0,260),(1196,0,242),46,K,4,n=8)
# 360 reference pass
group='Tank trim'
# Colour the crown faces directly, avoiding a second intersecting shell.
tank.data.materials.append(L)
for i in range(len(stations)-1):
 for j in (0,17):tank.data.polygons[i*18+j].material_index=1
for r,h,m in [(40,251,K),(37,249,A),(28,248,D),(26,247,A)]:rod((895,0,261),(895,0,h),r,m,1)
for j in range(6):
 a=tau*j/6; x=895+33*cos(a); y=33*sin(a); rod((x,y,249),(x,y,247),2.5,D,.4,n=6)
rod((895,0,247),(895,0,245),13,D,1,n=6)
group='Side stand and transmission'
rod((709,-104,777),(688,-156,827),15,K); bolt(691,-161,823,10)
rod((691,-156,823),(631,-265,996),9,K,2); disc(631,-265,997,7,44,K)
line([(653,-222,922),(616,-273,964),(631,-278,995)],3,K)
line([(699-36*i/180+5*cos(i*tau/10),-167-65*i/180+5*sin(i*tau/10),825+103*i/180) for i in range(181)],1.4,A)
panel([(267,688),(327,665),(610,681),(662,707),(596,720),(505,698)],-109,42,K,4)
for s in (-1,1):
 rod((296,-111,771+s*74),(712,-111,749+s*36),5,D)
 for i in range(42):disc(296+i*10,-117,771-i*.53+s*(74-i*.91),3,4,A,.5,12)
 rod((523,s*148,687),(492,s*161,605),9,A,2,n=8)
 rod((683,s*155,804),(683,s*222,804),13,T,2,n=8)
for j in range(23):
 a=pi/2+pi*j/22; disc(296+74*cos(a),-111,771+74*sin(a),6,12,D); disc(296+74*cos(a),-118,771+74*sin(a),3,3,A)
group='Rider controls'
rod((1121,-102,288),(1121,102,288),18,A,3,n=8)
rod((1131,-52,266),(1131,52,266),12,A,2,n=8)
for s in (-1,1):
 for x in (1117,1141):rod((x,s*44,286),(x,s*44,254),10,A,2); rod((x,s*44,254),(x,s*44,251),6,D,1,n=6)
 disc(1074,s*158,226,26,36,K,4); disc(1074,s*181,226,22,6,D)
 panel([(1057,196),(1081,191),(1085,207),(1056,211)],s*170,17,R if s>0 else A,2)
 for i in range(9):disc(1067-i*2.5,s*(190+i*11),230+i*1.5,17.5,2,K,.5)
group='Rider LCD'
from mathutils import Matrix
ink=paint('LCD ink','192723'); lcd=paint('LCD silver sage','a2b6aa',.12,.33); glass=paint('Smoked bezel','22252b',.28,.15)
# Rider right, screen up, outward normal
basis=Matrix(((0,.8,-.6),(-1,0,0),(0,.6,.8)))
def dash(u,v,d):
 p=basis@Vector((u,v,d)); return (1174+p.x,-p.y,211-p.z)
def bezel(poly,d,h,m,e=.5):
 n=len(poly); verts=[dash(u,v,k) for k in (d-h,d) for u,v in poly]; faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; mesh(verts,faces,m,e)
def tile(u,v,w,h,d,m):
 bezel([(u-w/2,v-h/2),(u+w/2,v-h/2),(u+w/2,v+h/2),(u-w/2,v+h/2)],d,.45,m,.07)
def printlcd(text,u,v,size,m=ink):
 op.object.text_add(location=P(dash(u,v,1.1))); o=b.context.object; o.rotation_euler=basis.to_euler(); o.data.body=text; o.data.align_x='CENTER'; o.data.align_y='CENTER'; o.data.size=size*S; o.data.extrude=.00004; finish(o,m)
outline=[(-83,-20),(-64,-39),(59,-39),(83,-19),(79,26),(65,36),(-65,36),(-80,26)]
bezel(outline,-2,37,K,4); bezel([(u*.96,v*.91) for u,v in outline],0,4,glass,1.5)
bezel([(-78,30),(78,30),(66,37),(-66,37)],15,23,K,2)
bezel([(-43,-20),(43,-20),(43,20),(-43,20)],.6,1,lcd,.35)
for u in (-62,62):rod(dash(u,-24,0),dash(u,-24,3),4,D,.6)
printlcd('ODO',-31,16,4); printlcd('7483 mi',-13,10,8); printlcd('mph',-2,-7,4); printlcd('GEAR',20,-3,4); printlcd('rpm x 1000',-18,-26,4,A)
def digit(num,u,v,k):
 for seg in {0:'abcdef',4:'bcfg',9:'abcdfg',6:'acdefg'}[num]:
  x,y={'a':(0,2),'b':(1,1),'c':(1,-1),'d':(0,-2),'e':(-1,-1),'f':(-1,1),'g':(0,0)}[seg]; tile(u+x*k,v+y*k,(.36 if x else 1.78)*k,(1.75 if x else .36)*k,1,ink)
digit(0,-22,-4,4); printlcd('N',30,-5,16); printlcd('19:13',28,14,5)
for s in (-1,1):
 for j in range(3):printlcd(('ABS','N','<')[j] if s<0 else ('!','OIL','>')[j],s*56,-11+j*11,4,D)
for i in range(12):
 tile(-38+i*6.8,-16,1,3,1,ink); printlcd(str(i),-36+i*6.8,-17,2.5)
for i in range(6):tile(13,4+i*2.5,4,2,1,ink)
printlcd('F',19,17,3); printlcd('E',19,4,3)
# Ignition and key below the cluster
rod((1145,0,277),(1145,0,247),17,K,2); rod((1145,0,247),(1145,0,244),12,A,1); rod((1145,0,244),(1134,0,231),9,K,1); rod((1134,0,231),(1131,0,228),6,A,1)
rod((1084,133,224),(1084,133,182),18,D,2,n=8); rod((1084,133,182),(1084,133,177),20,K,1,n=8)
op.object.camera_add(location=P(dash(0,-30,560))); rider=b.context.object; rider.name='Rider | dashboard close-up'; rider.rotation_euler=basis.to_euler(); rider.data.lens=48; rider.data.clip_start=.01
group='Studio'
sc.world=b.data.worlds.new('Soft white'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(.72,.72,.72,1); bg.inputs[1].default_value=.65
op.mesh.primitive_plane_add(size=200,location=(0,0,-.002)); finish(b.context.object,W)
def aim(o):o.rotation_euler=(Vector((0,0,.63))-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((1,-3,4),320,3),((-3,-1,2),180,2),((0,3,4),450,3)]:
 op.object.light_add(type='AREA',location=loc); o=b.context.object; o.data.energy=power; o.data.shape='DISK'; o.data.size=size; aim(o)
for name,loc in [('Front',(5,0,.75)),('Rear',(-5,0,.78)),('Rear three quarter',(-3.7,-3.4,1.77)),('Three quarter',(3.7,-3.4,1.77)),('Reference profile',(0,-5,.63))]:
 op.object.camera_add(location=loc); o=b.context.object; o.name=name; aim(o); o.data.type='ORTHO'; o.data.ortho_scale=2.17; sc.camera=o
sc.render.resolution_x=1620; sc.render.resolution_y=1080; sc.render.resolution_percentage=100; sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=True
op.object.select_all(action='DESELECT')
# Catalogue view: match the reference pixel grid and retract display stand.
profile=sc.camera
op.object.camera_add(location=(0,0,4),rotation=(0,0,0)); top=b.context.object; top.name='Overhead'; top.data.type='ORTHO'; top.data.ortho_scale=2.2; sc.camera=profile
# Additional reference viewpoints and rear hardware
for name,loc in [('Drive',(-2.95,3.65,1.95)),('Stock',(-3.1,-3.65,1.84)),('Left',(2.8,3.85,1.85))]:
 op.object.camera_add(location=loc); cam=b.context.object; cam.name=name; aim(cam); cam.data.lens=68
sc.camera=profile
group='Tail structure'
loft([(96,41,399,434),(139,48,390,423),(213,45,377,404),(283,62,348,393)],K,.4)
for s in (-1,1):
 line([(243,s*65,344),(281,s*117,350),(363,s*133,378),(412,s*108,432)],9,K)
 rod((247,s*54,390),(243,s*143,392),8,K,2)
 line([(91,s*32,466),(87,s*78,476),(73,s*78,513),(68,s*19,518)],5,K)
 rod((87,s*78,476),(87,s*85,476),5,A,1,n=6)
 for j in range(6):
  y=s*(5+8*j); rod((55,y,412),(60,y,429),1.3,F)
 rod((520,s*158,678),(490,s*168,602),8,A,2,n=8)
 for j in range(6):disc(491+j*3,s*175,606+j*8,3,4,D,.4)
# Chain-side sprocket and selector
for r,m,y in [(67,D,-113),(57,K,-116),(36,A,-119),(29,D,-122)]:disc(296,y,771,r,4,m)
for i in range(6):
 a=tau*i/6; bolt(296+46*cos(a),-122,771+46*sin(a),5)
line([(685,-177,801),(744,-174,832),(821,-178,816)],6,D)
rod((821,-174,816),(821,-218,816),9,T,2)
for i in range(7):disc(821,-180-i*6,816,10,2,K,.5)
# Top clamp, bar ends and indicator stems
for s in (-1,1):
 rod((1199,s*65,318),(1210,s*164,314),6,K)
 rod((1044,s*281,243),(1039,s*314,247),16,K,3,13)
 rod((1128,s*94,275),(1128,s*94,259),16,A,2,n=6)
 rod((1128,s*94,260),(1128,s*94,256),10,D,1,n=6)
 rod((1129,s*44,264),(1129,s*94,272),14,A,2,n=8)
 rod((1115,s*45,261),(1143,s*45,261),12,A,2,n=8)
nt=sc.world.node_tree
ray=nt.nodes.new('ShaderNodeLightPath')
strength=nt.nodes.new('ShaderNodeMath'); strength.operation='MULTIPLY_ADD'; strength.inputs[1].default_value=12; strength.inputs[2].default_value=.65
nt.links.new(ray.outputs['Is Camera Ray'],strength.inputs[0]); nt.links.new(strength.outputs[0],bg.inputs[1])
group='Profile details'
for s in (-1,1):
 panel([(712,399),(776,441),(750,472),(678,472)],s*111,50,L,5)
 # Structural supports terminate inside the chassis or fork, not at the decorative face.
 rod((710,s*85,722),(710,s*134,722),19,D,2)
 rod((740,s*85,770),(740,s*131,770),16,D,2)
 rod((712,s*128,747),(690,s*140,805),14,D,2)
 disc(688,s*141,805,17,39,D,2)
 rod((519,s*91,686),(519,s*150,686),13,D,2)
 rod((518,s*100,689),(621,s*92,723),10,D,2)
 disc(1075,s*153,457,24,54,B,1)
 disc(1075,s*186,457,13,3,W,.3)
 for x,z in [(1339,636),(1367,701)]:
  disc(x,s*111,z,10,39,W,2)
  rod((x,s*94,z),(1119+244*(z-282)/505,s*94,z),9,K,1)
 rod((1289,s*62,576),(1310,s*115,594),12,W,2)
 rod((1196,s*65,343),(1230,s*107,371),17,B,2)
 # Single mirror stem; black lever and rounded tip
 line([(1085,s*138,233),(1119,s*192,244),(1091,s*300,274)],5,K)
 disc(1091,s*300,274,7,10,K,3)
 rod((1068,s*183,229),(1044,s*283,243),18,T,2)
 line([(241,s*124,391),(216,s*144,392),(211,s*174,388)],5,K)
 rod((528,s*96,662),(464,s*89,618),10,K,2)
 panel([(1102,228),(1117,208),(1144,217),(1142,244),(1113,249)],s*55,55,K,3)
 # Crown trim is already integrated in the tank mesh.
 panel([(1002,539),(1090,516),(1174,537),(1127,614),(1081,607),(1021,570)],s*192,38,W,3)
 rod((1144,s*39,275),(1172,s*47,229),8,K,2)
 rod((1105,s*164,230),(1075,s*164,230),12,K,2)
 rod((1210,s*154,314),(1230,s*181,314),7,K,1)
 rod((246,s*113,386),(231,s*142,391),7,K,1)
 panel([(1198,359),(1251,366),(1294,406),(1295,429),(1221,400)],s*119,26,B,2)
 rod((90,s*40,490),(83,s*85,490),6,K)
 panel([(941,655),(1044,686),(1060,735),(1018,808),(921,831)],s*98,98,D,6)
 line([(850,s*126,653),(984,s*125,600),(1031,s*118,618)],9,K)
 line([(993,s*144,759),(978,s*145,786),(916,s*140,809)],5,D)
 for i in range(5):bolt(954+14*i,s*146,812-4*i,3)
 panel([(430,541),(489,585),(521,654),(489,625)],s*79,24,K,3)
 # Fasteners local to their brackets rather than one common lateral plane.
 for x,z,y in [(653,553,80),(729,521,111),(856,554,116),(1033,727,108)]:
  disc(x,s*(y-13),z,11,27,D,1); bolt(x,s*y,z,6)
 rod((653,s*73,553),(676,s*89,570),9,K)
 rod((729,s*94,521),(748,s*89,503),10,K)
 rod((856,s*100,554),(862,s*77,544),12,D)
 line([(514,s*156,691),(618,s*156,743),(682,s*156,731)],4,D)
 panel([(778,861),(842,832),(966,825),(1051,778),(1103,867),(1058,882),(813,879)],s*119,45,K,4,26)
sc.objects['Three quarter'].location=(3.45,-4.4,1.92); aim(sc.objects['Three quarter']); sc.objects['Three quarter'].data.ortho_scale=2.32
quarter=sc.objects['Three quarter']; quarter.data.type='PERSP'; quarter.data.lens=79; quarter.location=(2.98,-3.63,1.65); aim(quarter)
profile.data.ortho_scale=1620*S
profile.location.z=(1004-540)*S
quarter.data.lens=73
for ob in sc.objects:
 if ob.type=='MESH' and ob.dimensions.x>100:
  ob.scale=(1,1,1)
for obj in sc.objects:
 if obj.name.startswith('Side stand') and obj.type in {'MESH','CURVE'}:
  if min((obj.matrix_world@Vector(c)).z for c in obj.bound_box)<.18:obj.hide_render=True
 if obj.type=='MESH' and obj.dimensions.x>100:
  floor=paint('White sweep','ffffff',0,.9); obj.data.materials[0]=floor
  node=floor.node_tree.nodes.get('Principled BSDF'); node.inputs['Emission Color'].default_value=(1,1,1,1); node.inputs['Emission Strength'].default_value=.55
sc.view_settings.view_transform='Khronos PBR Neutral'
sc.view_settings.exposure=-.65
B.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.001,.066,.23,1)
G.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.92
group='Steering bridge'
alloy=paint('Satin aluminium','cacdd1',.64,.36)
for s in (-1,1):
 rod((1110,s*42,270),(1106,s*42,231),15,D,2)
 panel([(1074,215),(1136,215),(1136,234),(1074,234)],s*55,26,alloy,5)
 for x in (1086,1125):
  for z,r,m in [(214,10,D),(211,7,A),(210,4,J)]:rod((x,s*42,221),(x,s*42,z),r,m,1,n=6 if r<10 else 32)
 for z,r,m in [(262,23,G),(257,22,alloy),(253,10,A),(252,7,D)]:rod((1123,s*94,278),(1123,s*94,z),r,m,1,n=6 if r<12 else 48)
 rod((1123,s*94,279),(1090,0,279),21,alloy,3,n=8)
 line([(1070,s*156,239),(1134,s*92,218),(1144,s*74,231),(1151,s*49,267)],4,K)
 line([(1077,s*154,242),(1130,s*97,229),(1144,s*73,242),(1155,s*56,271)],3,T)
panel([(1091,213),(1119,213),(1122,231),(1090,231)],38,76,alloy,4)
for z,r,m in [(212,7,K),(211,6,A),(210,5,J),(209,3,B)]:rod((1105,0,218),(1105,0,z),r,m,.3)
for z,r,m in [(258,18,D),(255,16,A),(254,6,K)]:rod((1089,0,284),(1089,0,z),r,m,1,n=6 if r==6 else 32)
# Reservoir, boot collars, upper clamp fasteners and filler latch
panel([(1064,182),(1107,182),(1111,229),(1067,229)],150,35,K,4)
panel([(1061,178),(1110,178),(1110,186),(1061,186)],152,39,D,2)
for s in (-1,1):
 rod((1047,s*246,111),(1044,s*273,101),8,L,1,13)
 for z,r,m in [(206,10,alloy),(205,7,D),(204,5,A),(203,3,J)]:rod((1123,s*42,222),(1123,s*42,z),r,m,.4,n=6 if r<6 else 32)
 rod((1090,0,278),(1100,s*55,278),20,alloy,3,n=8)
 line([(1123,s*94,270),(1126,s*109,242),(1101,s*145,221)],3,K)
 for j in range(4):disc(1046+j*2,s*(276-j*6),242-j,18,1,J,.3)
rod((895,0,250),(895,0,244),15,alloy,1,n=6)
panel([(896,243),(914,243),(914,248),(896,248)],9,18,alloy,1)
# Pitch the upper clamp, roundel and socket heads toward the rider.
b.context.view_layer.update()
pivot=P((1105,0,230))
tilt=Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-10),4,'Y') @ Matrix.Translation(-pivot)
for part in sc.objects:
 if part.type!='MESH' or not part.name.startswith('Steering bridge |'):continue
 pts=[part.matrix_world@Vector(c) for c in part.bound_box]
 if max(abs(p.y) for p in pts)<57*S and min(p.z for p in pts)>(1004-236)*S and min(p.x for p in pts)>(1070-810)*S:
  part.matrix_world=tilt@part.matrix_world
# Rider reference camera
op.object.camera_add(location=P((430,0,-264))); cockpit=b.context.object; cockpit.name='Cockpit'
cockpit.rotation_euler=(P((1050,0,259))-cockpit.location).to_track_quat('-Z','Y').to_euler(); cockpit.data.lens=30; cockpit.data.clip_start=.01

# Transfer only the motorcycle; keep Honor's cameras, lights and world intact.
collection_name='HONOR_GARAGE_MOTORCYCLE'
old=b.data.collections.get(collection_name)
if old is not None:
 if not old.get('honor_garage_motorcycle'):
  raise RuntimeError('Rename the existing unowned '+collection_name+' collection.')
 for part in list(old.objects):b.data.objects.remove(part,do_unlink=True)
 b.data.collections.remove(old)
parked=b.data.collections.new(collection_name); parked['honor_garage_motorcycle']=True
house.collection.children.link(parked)
b.context.view_layer.update()
parts=[part for part in sc.objects if part.type in {'MESH','CURVE','FONT'} and part.dimensions.x<100]
points=[part.matrix_world@Vector(c) for part in parts for c in part.bound_box]
x0=min(p.x for p in points); x1=max(p.x for p in points)
scale=2.005/(x1-x0)  # BMW G 310 R overall length in meters; uniform scale.
right=honor.get('garage_side_from_street')=='right'
# Rear garage bay, centered laterally, with front wheel toward the garage door.
# With no interior, use the projecting garage and its exposed foundation.
rear_floor=next((part for part in honor.objects if part.name.startswith('Interior | garage rear extension floor finish')),None)
if rear_floor is None:
 rear_floor=next(part for part in honor.objects if part.name.startswith('Projecting garage foundation'))
floor_points=[rear_floor.matrix_world@Vector(c) for c in rear_floor.bound_box]
center=Vector(((min(p.x for p in floor_points)+max(p.x for p in floor_points))/2,
               (min(p.y for p in floor_points)+max(p.y for p in floor_points))/2,
               max(p.z for p in floor_points)))
transform=(Matrix.Translation(center) @ Matrix.Rotation(-pi/2,4,'Z') @
           Matrix.Scale(scale,4) @ Matrix.Translation((-(x0+x1)/2,0,-min(p.z for p in points))))
for part in parts:
 part.matrix_world=transform@part.matrix_world
 parked.objects.link(part)
 for link in list(part.users_collection):
  if link!=parked:link.objects.unlink(part)
b.context.window.scene=house
for part in list(sc.objects):b.data.objects.remove(part,do_unlink=True)
world=sc.world
b.data.scenes.remove(sc)
if world.users==0:b.data.worlds.remove(world)
b.context.view_layer.update()
print('Parked BMW G 310 R at %s; nominal length 2.005 m.' % (tuple(center),))
