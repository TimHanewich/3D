"""4690 garage boat -- photo-inspired white/navy bowrider on a trailer.
Run AFTER house.py in Blender's Text Editor. No external assets required.
Only the V4690 collection is replaced. House, presentation and files untouched.
Meters; house.py's traced-plan transform is reproduced without importing it.
Estimated geometry, not an identified production model or measured boat.
Boat faces the west double garage door, stern toward the east garage wall.
Boat and trailer are uniformly reduced to fit this bay. This is NOT a
swept-path test through the doors. Trailer and folded canopy are illustrative.
No automatic save. Designed for Blender 4.x/5.x; not execution-tested here.
"""
import math
import bpy
import bmesh
from mathutils import Vector

# -------------------------- editable settings --------------------------
PREFIX = 'V4690'
SCALE = 13.0 * .3048 / 207.0
PARK_PLAN = (355, 933)     # Centered on the west double garage door.
HEADING_DEGREES = 90.0     # Bow faces west (-X); stern faces the east wall.
VEHICLE_SCALE = .84         # Uniform boat AND trailer scale; floor stays fixed.
FLOOR_Z = .053              # Top of house.py's garage wood planks.
BIMINI_RAISED = False       # Folded for storage; True displays photo-style top.
MAKE_TRAILER = True
MAKE_GLASS = True
# Approximate hull: 6.40 m long, 2.50 m beam; trailer extends beyond bow.
# Changing parking/heading does not automatically fit or resize the boat.


def build_vehicles():
    old = bpy.data.collections.get(PREFIX)
    if old:
        for ob in list(old.all_objects):
            data = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if isinstance(data, bpy.types.Mesh) and data.users == 0:
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Curve) and data.users == 0:
                bpy.data.curves.remove(data)
        def remove_collection(col):
            for child in list(col.children):
                remove_collection(child)
            bpy.data.collections.remove(col)
        remove_collection(old)
    root = bpy.data.collections.new(PREFIX)
    bpy.context.scene.collection.children.link(root)
    groups = {}
    for label in ('Hull', 'Interior', 'Windshield', 'Canopy', 'Hardware', 'Trailer'):
        col = bpy.data.collections.new(PREFIX+'_'+label)
        root.children.link(col)
        groups[label] = col
    anchor = bpy.data.objects.new(PREFIX+'_Boat and trailer placement', None)
    root.objects.link(anchor)
    anchor.empty_display_type = 'PLAIN_AXES'
    anchor.empty_display_size = .45
    anchor.location = ((PARK_PLAN[0]-710)*SCALE,
                       (1080-PARK_PLAN[1])*SCALE, FLOOR_Z)
    anchor.rotation_euler.z = math.radians(HEADING_DEGREES)
    if VEHICLE_SCALE <= 0:
        raise ValueError('VEHICLE_SCALE must be positive')
    anchor.scale = (VEHICLE_SCALE,)*3

    def material(name, color, rough=.4, metal=0, transmission=0):
        key = PREFIX+'_'+name
        mat = bpy.data.materials.get(key) or bpy.data.materials.new(key)
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        nodes.clear()
        out = nodes.new('ShaderNodeOutputMaterial')
        shader = nodes.new('ShaderNodeBsdfPrincipled')
        shader.inputs['Base Color'].default_value = (*color, 1)
        shader.inputs['Roughness'].default_value = rough
        shader.inputs['Metallic'].default_value = metal
        shader.inputs['Transmission Weight'].default_value = transmission
        shader.inputs['IOR'].default_value = 1.45
        mat.node_tree.links.new(shader.outputs['BSDF'],out.inputs['Surface'])
        return mat

    white = material('Ivory gelcoat',(.91,.91,.84),.22)
    navy = material('Navy hull stripes',(.012,.026,.065),.26)
    canvas = material('Navy canvas',(.009,.019,.048),.91)
    cream = material('Cream vinyl',(.82,.78,.66),.48)
    piping = material('Navy upholstery piping',(.022,.036,.065),.55)
    carpet = material('Cockpit carpet',(.48,.44,.35),.97)
    chrome = material('Polished stainless',(.69,.73,.76),.20,.90)
    alloy = material('Trailer galvanized steel',(.39,.43,.46),.42,.78)
    rubber = material('Rubber and drive',(.018,.021,.025),.68)
    glass = material('Pale aqua glass',(.78,.94,.93),.08,0,1)
    wood = material('Burl dashboard',(.14,.055,.021),.24)
    red = material('Red trailer lenses',(.52,.012,.006),.28)

    def link(ob, group):
        groups[group].objects.link(ob)
        ob.parent = anchor
        return ob

    def mesh(name, verts, faces, mat, group='Hull', smooth=False):
        data = bpy.data.meshes.new(PREFIX+'_'+name)
        data.from_pydata(verts,[],faces)
        data.update()
        bm = bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
        ob = link(bpy.data.objects.new(PREFIX+'_'+name,data),group)
        if mat:
            data.materials.append(mat)
        for face in data.polygons:
            face.use_smooth = smooth
        return ob

    def box(name, center, size, mat, group='Interior', bevel=.025):
        x,y,z = (v/2 for v in size)
        verts = [(a*x,b*y,c*z) for a,b,c in
                 [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                  (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        ob = mesh(name,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),
                             (1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,group)
        ob.location = center
        if bevel:
            mod = ob.modifiers.new('Rounded edges','BEVEL')
            mod.width = min(bevel,min(size)*.45)
            mod.segments = 3
        return ob

    def tube(name, points, radius, mat, group='Hardware', closed=False):
        data = bpy.data.curves.new(PREFIX+'_'+name,'CURVE')
        data.dimensions = '3D'
        data.resolution_u = 1
        data.bevel_depth = radius
        data.bevel_resolution = 3
        data.use_fill_caps = True
        spline = data.splines.new('POLY')
        spline.points.add(len(points)-1)
        for p,co in zip(spline.points,points):
            p.co = (*co,1)
        spline.use_cyclic_u = closed
        data.materials.append(mat)
        return link(bpy.data.objects.new(PREFIX+'_'+name,data),group)

    def beam(name,a,b,width,mat,group='Trailer',depth=None):
        a,b = Vector(a),Vector(b)
        ob = box(name,(a+b)/2,(width,depth or width,(b-a).length),mat,group,.008)
        ob.rotation_euler = (b-a).to_track_quat('Z','Y').to_euler()
        return ob

    def ellipsoid(name,center,radii,mat,group='Hardware'):
        verts,faces = [],[]
        # Nondegenerate latitude rings, capped with individual poles.
        segments,rows = 32,15
        for i in range(1,rows):
            theta = math.pi*i/rows
            for j in range(segments):
                phi = math.tau*j/segments
                verts.append((center[0]+radii[0]*math.sin(theta)*math.cos(phi),
                              center[1]+radii[1]*math.sin(theta)*math.sin(phi),
                              center[2]+radii[2]*math.cos(theta)))
        for i in range(rows-2):
            for j in range(segments):
                a = i*segments+j
                b = i*segments+(j+1)%segments
                faces.append((a,b,b+segments,a+segments))
        top = len(verts)
        verts.extend([(center[0],center[1],center[2]+radii[2]),
                      (center[0],center[1],center[2]-radii[2])])
        last = (rows-2)*segments
        for j in range(segments):
            faces.append((top,j,(j+1)%segments))
            faces.append((top+1,last+(j+1)%segments,last+j))
        return mesh(name,verts,faces,mat,group,True)

    # BOW_V2: one fair curve, not a smoothstep restarted at every station.
    # Restarting smoothstep flattened the tangent repeatedly, causing scallops.
    def width(y):
        if y < 0:
            return 1.25-.23*(min(1.0,-y/3.2)**3)
        return 1.25*(1-.98*min(1.0,y/3.2)**2.6)

    def sheer(y):
        return 1.70+.14*((y+3.2)/6.4)+.07*max(0,y/3.2)**2

    def keel(y):
        # Sweep the forefoot upward into the stem, instead of a deep vertical
        # knife edge at the tip. The seating well ends before this rises high.
        return .66+1.215*max(0,min(1.0,(y-1.65)/1.55))**2.4
    # Cross section: keel, chine, upper flare, gunwale (each side).
    section = [(-1,1),(-.99,.83),(-.91,.48),(-.71,.23),
               (0,0),(.71,.23),(.91,.48),(.99,.83),(1,1)]
    ys = [-3.2+6.4*i/112 for i in range(113)]
    verts,faces = [],[]
    for y in ys:
        for x,t in section:
            verts.append((x*width(y),y,keel(y)+(sheer(y)-keel(y))*t))
    n = len(section)
    for i in range(len(ys)-1):
        for j in range(n-1):
            a = i*n+j
            faces.append((a,a+1,a+1+n,a+n))
    faces += [tuple(reversed(range(n))),tuple(range((len(ys)-1)*n,len(ys)*n))]
    hull = mesh('Sculpted V hull',verts,faces,white,smooth=True)
    mod = hull.modifiers.new('Fiberglass shell','SOLIDIFY')
    mod.thickness = .035
    mod.offset = -1

    # Hull stripes conform to the same section rather than floating straight.
    def shell_point(y,t,side,offset=.008):
        positive = [(0,0),(.71,.23),(.91,.48),(.99,.83),(1,1)]
        for (xa,za),(xb,zb) in zip(positive,positive[1:]):
            if za <= t <= zb:
                x = xa+(xb-xa)*(t-za)/(zb-za)
                return (side*(width(y)*x+offset),y,
                        keel(y)+(sheer(y)-keel(y))*t)
    for side in (-1,1):
        for label,low,high in [('Upper navy stripe',.88,.94),('Waterline stripe',.29,.34)]:
            v = [shell_point(y,t,side) for y in ys for t in (low,high)]
            f = [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(ys)-1)]
            mesh(label,v,f,navy,smooth=True)
        tube('Stainless rub rail',[shell_point(y,.80,side,.022) for y in ys],.016,chrome)
        # End the well behind the nose. Its lower liner slopes inward so it
        # cannot protrude through the narrowing V hull below the gunwale.
        well_ys = [y for y in ys if y < 2.62]+[2.62]
        v,f = [],[]
        for y in well_ys:
            outer = width(y)
            inner = outer-.18
            v.extend([(side*outer,y,sheer(y)),
                      (side*inner,y,sheer(y)+.025),
                      (side*outer*.60,y,
                       1.13+.20*max(0,(y-2.0)/.62)**2)])
        for i in range(len(well_ys)-1):
            for j in (0,1):
                a = 3*i+j
                f.append((a,a+1,a+4,a+3))
        deck = mesh('Gunwale and inward sloping liner',v,f,white,smooth=True)
        mod = deck.modifiers.new('Deck thickness','SOLIDIFY')
        mod.thickness = .018
        tube('Gunwale fine piping',[(side*(width(y)-.18),y,sheer(y)+.025)
                                   for y in well_ys],.006,piping)
    # Close the bow with a proper foredeck and well bulkhead, rather than
    # carrying an open slot and deep liner all the way to a needle point.
    nose_ys = [2.62]+[y for y in ys if y > 2.62]
    v = [(side*width(y),y,sheer(y)) for y in nose_ys for side in (-1,1)]
    ob = mesh('Solid bow foredeck',v,
              [(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(nose_ys)-1)],
              white,smooth=True)
    mod = ob.modifiers.new('Foredeck thickness','SOLIDIFY')
    mod.thickness = .018
    w = width(2.62)-.18
    mesh('Bow well front bulkhead',
         [(-w,2.62,1.33),(w,2.62,1.33),
          (w,2.62,sheer(2.62)),(-w,2.62,sheer(2.62))],
         [(0,1,2,3)],white)
    tube('Bow well forward trim',[(-w,2.62,sheer(2.62)+.025),
                                 (w,2.62,sheer(2.62)+.025)],.006,piping)
    # The walking sole sits inside the lower hull; seat bases cover its edges.
    floor_ys = [-2.65+5.27*i/96 for i in range(97)]
    v = [(s*width(y)*.60,y,1.13+.20*max(0,(y-2.0)/.62)**2)
         for y in floor_ys for s in (-1,1)]
    mesh('Recessed cockpit floor',v,[(2*i,2*i+1,2*i+3,2*i+2)
                                  for i in range(len(floor_ys)-1)],carpet,'Interior')
    box('Stern engine compartment',(0,-2.57,1.37),(2.02,1.10,.47),white)
    box('Stern cream sun pad',(0,-2.57,1.67),(2.08,1.12,.17),cream,bevel=.08)
    for x in (-.35,.35):
        tube('Sun pad seam',[(x,-3.06,1.76),(x,-2.09,1.76)],.004,piping,'Interior')
    box('Rear bench base',(0,-1.78,1.29),(1.98,.57,.32),white)
    box('Rear bench cushion',(0,-1.78,1.49),(1.98,.58,.16),cream,bevel=.07)
    box('Rear bench back',(0,-2.07,1.66),(2.02,.15,.43),cream,bevel=.06)
    box('Swim platform',(0,-3.28,1.03),(1.94,.57,.14),white,'Hull',.065)
    box('Swim platform nonslip',(0,-3.30,1.106),(1.58,.38,.012),cream,'Hull',.005)
    # Stowed ladder and stern drive, without extending below the floor.
    for x in (.59,.88):
        tube('Folded swim ladder',[(x,-3.53,1.10),(x,-3.56,.92),(x,-3.40,.87)],.019,chrome)
    for y in (-3.43,-3.52):
        tube('Ladder rung',[(.59,y,1.10),(.88,y,1.10)],.015,chrome)
    box('Stern drive upper',(0,-3.27,.74),(.28,.29,.43),rubber,'Hardware',.07)
    beam('Raised stern drive leg',(0,-3.29,.61),(0,-3.48,.42),.16,rubber,'Hardware')
    ellipsoid('Propeller hub',(0,-3.50,.43),(.075,.12,.075),chrome)
    for i in range(3):
        t = math.tau*i/3
        ob = ellipsoid('Propeller blade',(.15*math.cos(t),-3.49,.43+.15*math.sin(t)),
                       (.18,.027,.065),chrome)
        # Geometry already centered: rotate the blade around its own center.
        center = Vector((.15*math.cos(t),-3.49,.43+.15*math.sin(t)))
        for vert in ob.data.vertices:
            vert.co -= center
        ob.location = center
        ob.rotation_euler.y = -t

    # Two bucket seats and bow cushions; center walk-through remains open.
    for side in (-1,1):
        x = side*.67
        tube('Seat pedestal',[(x,-.24,1.13),(x,-.24,1.46)],.065,chrome,'Interior')
        box('Bucket seat cushion',(x,-.24,1.49),(.59,.62,.18),cream,bevel=.08)
        box('Bucket seat back',(x,-.53,1.74),(.60,.15,.58),cream,bevel=.07)
        for dx in (-.265,.265):
            box('Bucket seat arm',(x+dx,-.27,1.66),(.09,.50,.16),cream,bevel=.04)
        box('Console base',(side*.70,.68,1.42),(.65,.57,.57),white,bevel=.12)
        box('Dashboard cap',(side*.70,.59,1.74),(.69,.64,.13),cream,bevel=.06)
    # Curved bow lounges are lofted along the hull, never rotated boxes.
    # All outward faces remain at least .22 m inboard of the hull sheer.
    def bow_loft(name,side,y0,y1,inner_fn,outer_fn,low,high,mat):
        count = 48
        verts,faces = [],[]
        # Chamfered cushion section; small bevel rounds the section corners.
        profile = [(0,.18),(.08,0),(.92,0),(1,.18),
                   (1,.82),(.92,1),(.08,1),(0,.82)]
        for i in range(count+1):
            y = y0+(y1-y0)*i/count
            inner,outer = inner_fn(y),outer_fn(y)
            assert 0 <= inner < outer < width(y)-.17
            for t,h in profile:
                verts.append((side*(inner+(outer-inner)*t),y,low+(high-low)*h))
        n = len(profile)
        for i in range(count):
            for j in range(n):
                a = i*n+j
                b = i*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        faces.extend([tuple(reversed(range(n))),tuple(range(count*n,(count+1)*n))])
        ob = mesh(name,verts,faces,mat,'Interior',True)
        bevel = ob.modifiers.new('Soft upholstered edges','BEVEL')
        bevel.width = .012
        bevel.segments = 3
        return ob

    for side in (-1,1):
        # Keep a tapered central footwell between the matching lounges.
        inner = lambda y: max(.105,width(y)-.64)
        outer = lambda y: width(y)-.24
        bow_loft('Curved bow seat plinth',side,1.10,2.39,
                 inner,outer,1.12,1.35,white)
        bow_loft('Fitted bow lounge cushion',side,1.10,2.39,
                 inner,outer,1.35,1.49,cream)
        bow_loft('Swept bow backrest',side,1.12,2.39,
                 lambda y: width(y)-.35,
                 lambda y: width(y)-.22,1.51,1.78,cream)
        tube('Bow cushion curved piping',
             [(side*inner(1.10+1.29*i/48),1.10+1.29*i/48,1.46)
              for i in range(49)],.004,piping,'Interior')
    # Forward bridging cushion and base: each end follows the taper too.
    def bow_bridge(name,low,high,mat):
        verts,faces = [],[]
        count = 16
        for i in range(count+1):
            y = 2.40+.17*i/count
            w = width(y)-.24
            verts.extend([(-w,y,low),(w,y,low),(w,y,high),(-w,y,high)])
        for i in range(count):
            for j in range(4):
                a,b = 4*i+j,4*i+(j+1)%4
                faces.append((a,b,b+4,a+4))
        faces.extend([(3,2,1,0),tuple(range(count*4,count*4+4))])
        ob = mesh(name,verts,faces,mat,'Interior')
        bevel = ob.modifiers.new('Rounded bow cushion edges','BEVEL')
        bevel.width = .018
        bevel.segments = 3
    bow_bridge('Forward bow seat base',1.25,1.35,white)
    bow_bridge('Forward bow joining cushion',1.35,1.49,cream)
    root['bow_revision'] = 'V2 fair hull, raked stem, closed foredeck, fitted curved seating'
    box('Helm burl dashboard',(.69,.285,1.74),(.52,.035,.21),wood,bevel=.025)
    for x,r in ((.51,.050),(.68,.060),(.85,.043)):
        ellipsoid('Gauge bezel',(x,.257,1.77),(r,.014,r),chrome,'Interior')
        ellipsoid('Gauge black face',(x,.241,1.77),(r*.83,.008,r*.83),rubber,'Interior')
        tube('Gauge needle',[(x,.231,1.77),(x+.017,.231,1.79)],.0025,white,'Interior')
    center = Vector((.69,.11,1.65))
    tube('Wood steering wheel',[tuple(center+Vector((.19*math.cos(math.tau*i/64),0,
                                                   .19*math.sin(math.tau*i/64))))
                               for i in range(64)],.022,wood,'Interior',True)
    for i in range(3):
        t = math.tau*i/3
        tube('Steering spoke',[center,center+Vector((.17*math.cos(t),0,.17*math.sin(t)))],
             .015,chrome,'Interior')
    ellipsoid('Steering hub',center,(.05,.03,.05),chrome,'Interior')
    tube('Throttle lever',[(1.02,-.08,1.57),(1.02,.02,1.75)],.014,chrome,'Interior')
    ellipsoid('Throttle grip',(1.02,.02,1.75),(.035,.055,.035),rubber,'Interior')

    # Raked multi-pane windshield, including center walk-through panel.
    bottom = [(-1.13,-.56,1.78),(-1.12,.72,1.83),(-.29,1.00,1.84),
              (.29,1.00,1.84),(1.12,.72,1.83),(1.13,-.56,1.78)]
    top = [(-1.13,-.56,1.82),(-1.00,.35,2.24),(-.29,.61,2.25),
           (.29,.61,2.25),(1.00,.35,2.24),(1.13,-.56,1.82)]
    for i in range(5):
        pane = [bottom[i],bottom[i+1],top[i+1],top[i]]
        if MAKE_GLASS:
            ob = mesh('Windshield pane',pane,[(0,1,2,3)],glass,'Windshield')
            mod = ob.modifiers.new('Glass thickness','SOLIDIFY')
            mod.thickness = .006
        tube('Windshield frame',pane,.018,chrome,'Windshield',True)
    # Visible oval side ports and deck cleats.
    for side in (-1,1):
        y = 1.0
        x = side*(width(y)*.958+.016)
        ellipsoid('Oval side port surround',(x,y,1.49),(.025,.23,.092),chrome)
        ellipsoid('Oval dark side port',(x+side*.024,y,1.49),(.012,.205,.068),rubber)
        for y in (-2.75,1.45,2.65):
            x = side*(width(y)-.08)
            z = sheer(y)+.035
            for dy in (-.045,.045):
                tube('Cleat foot',[(x,y+dy,z),(x,y+dy,z+.045)],.010,chrome)
            tube('Mooring cleat',[(x,y-.11,z+.048),(x,y+.11,z+.048)],.013,chrome)
        for y in (-1.0,1.15):
            x = side*(width(y)-.11)
            z = sheer(y)+.045
            tube('Cup holder rim',[(x+.043*math.cos(math.tau*i/32),
                                   y+.043*math.sin(math.tau*i/32),z) for i in range(32)],
                 .008,chrome,'Hardware',True)
            ellipsoid('Cup holder recess',(x,y,z-.018),(.036,.036,.025),rubber)

    # Bimini can be raised for display or folded into its navy storage boot.
    if BIMINI_RAISED:
        nx,ny = 24,30
        verts,faces = [],[]
        for j in range(ny+1):
            y = -2.43+2.85*j/ny
            for i in range(nx+1):
                x = -1.10+2.20*i/nx
                z = 2.93+.12*(1-(x/1.10)**2)+.018*math.cos(math.tau*j/ny)
                verts.append((x,y,z))
        for j in range(ny):
            for i in range(nx):
                a = j*(nx+1)+i
                faces.append((a,a+1,a+nx+2,a+nx+1))
        ob = mesh('Raised navy bimini',verts,faces,canvas,'Canopy',True)
        mod = ob.modifiers.new('Canvas thickness','SOLIDIFY')
        mod.thickness = .009
        for y in (-2.43,-1.04,.42):
            points = [(x,y,2.91+.12*(1-(x/1.10)**2))
                      for x in [-1.10+2.20*i/32 for i in range(33)]]
            tube('Bimini transverse bow',points,.014,chrome,'Canopy')
        for side in (-1,1):
            pivot = (side*1.08,-.72,1.79)
            for y in (-2.43,.42):
                tube('Bimini folding support',[pivot,(side*1.1,y,2.93)],.014,chrome,'Canopy')
            tube('Bimini aft stay',[(side*1.04,-2.85,1.73),(side*1.1,-2.43,2.93)],.011,chrome,'Canopy')
            tube('Bimini tension strap',[(side*1.05,.72,1.89),(side*1.1,.42,2.93)],.009,canvas,'Canopy')
            tube('Bimini side hem',[(side*1.1,-2.43,2.92),(side*1.1,.42,2.92)],.035,canvas,'Canopy')
    else:
        for side in (-1,1):
            for dy in (-.025,.025):
                tube('Folded bimini frame',[(side*1.08,-.72,1.79),
                     (side*1.06,-2.42+dy,1.97)],.014,chrome,'Canopy')
        box('Folded navy bimini boot',(0,-2.43,1.98),(2.21,.19,.18),canvas,'Canopy',.085)
        for x in (-.79,.79):
            box('Bimini retaining strap',(x,-2.43,1.98),(.035,.202,.19),rubber,'Canopy',.025)

    if MAKE_TRAILER:
        for side in (-1,1):
            beam('Trailer main rail',(side*.83,-3.10,.43),(side*.83,2.40,.43),.10,alloy)
            beam('Trailer A frame',(side*.83,2.40,.43),(0,3.60,.43),.10,alloy)
            beam('Carpeted hull bunk',(side*.57,-2.72,.86),(side*.57,1.56,.86),.10,rubber,depth=.15)
            for y in (-2.35,-.6,1.1):
                beam('Bunk upright',(side*.57,y,.43),(side*.57,y,.81),.055,alloy)
        for y in (-2.95,-1.65,-.65,.75,2.20):
            beam('Trailer crossmember',(-.87,y,.43),(.87,y,.43),.08,alloy)
        beam('Trailer tongue',(0,3.48,.43),(0,4.0,.43),.105,alloy)
        box('Hitch coupler',(0,3.92,.44),(.19,.30,.14),alloy,'Trailer',.045)
        box('Hitch latch',(0,3.91,.54),(.065,.16,.035),chrome,'Trailer',.01)
        beam('Winch post',(0,2.76,.43),(0,2.99,1.35),.07,alloy)
        box('Winch housing',(0,2.91,1.29),(.20,.20,.18),alloy,'Trailer',.025)
        tube('Bow winch strap',[(0,2.95,1.34),(0,3.12,1.46)],.014,rubber,'Trailer')
        beam('Tongue jack',(.20,3.53,.47),(.20,3.53,.12),.045,alloy)
        box('Jack foot',(.20,3.53,.045),(.22,.22,.045),alloy,'Trailer',.015)
        for y in (-1.61,-.65):
            beam('Trailer axle',(-1.27,y,.32),(1.27,y,.32),.07,rubber)
            for side in (-1,1):
                # Revolved tire about the transverse X axle.
                cx = side*1.17
                profile = [(-.115,.20),(-.115,.275),(-.08,.32),(.08,.32),
                           (.115,.275),(.115,.20)]
                verts,faces = [],[]
                for dx,r in profile:
                    for j in range(48):
                        t = math.tau*j/48
                        verts.append((cx+dx,y+r*math.sin(t),.32+r*math.cos(t)))
                for row in range(len(profile)):
                    nxt = (row+1)%len(profile)
                    for j in range(48):
                        faces.append((row*48+j,row*48+(j+1)%48,
                                      nxt*48+(j+1)%48,nxt*48+j))
                mesh('Trailer tire',verts,faces,rubber,'Trailer',True)
                ellipsoid('Wheel rim',(cx+side*.095,y,.32),(.038,.20,.20),alloy,'Trailer')
                ellipsoid('Wheel hub',(cx+side*.14,y,.32),(.048,.066,.066),chrome,'Trailer')
                for j in range(5):
                    t = math.tau*j/5
                    ellipsoid('Wheel lug',(cx+side*.145,y+.10*math.sin(t),.32+.10*math.cos(t)),
                              (.015,.015,.015),chrome,'Trailer')
        for side in (-1,1):
            x = side*1.17
            points = [(x,-2.05,.41),(x,-1.92,.72),(x,-.34,.72),(x,-.20,.41)]
            for a,b in zip(points,points[1:]):
                beam('Tandem fender',a,b,.34,alloy,depth=.025)
            box('Trailer tail light',(side*.83,-3.16,.48),(.19,.065,.105),red,'Trailer',.015)

    # Check evaluated geometry against a conservative unobstructed garage box.
    # This is a static parking-envelope check, NOT collision or door clearance.
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    corners = []
    for ob in root.all_objects:
        if ob.type in {'MESH','CURVE'}:
            evaluated = ob.evaluated_get(depsgraph)
            corners.extend(evaluated.matrix_world @ Vector(v) for v in evaluated.bound_box)
    if corners:
        xmin,xmax = min(v.x for v in corners),max(v.x for v in corners)
        ymin,ymax = min(v.y for v in corners),max(v.y for v in corners)
        zmin,zmax = min(v.z for v in corners),max(v.z for v in corners)
        # Door-facing bay: west exterior face to east partition, kept within
        # the double door's 4.20 m span (centered at plan y=933).
        # These bounds exclude the laundry and the front garage wall step.
        gx0 = (160-710)*SCALE+.11
        gx1 = (524-710)*SCALE-.06
        door_center_y = (1080-933)*SCALE
        gy0 = door_center_y-2.10+.15
        gy1 = door_center_y+2.10-.15
        fits = (xmin >= gx0 and xmax <= gx1 and ymin >= gy0 and ymax <= gy1
                and zmin >= FLOOR_Z-.01 and zmax < 3.18)
        root['static_parking_envelope_ok'] = fits
        root['overall_dimensions_m'] = [xmax-xmin,ymax-ymin,zmax-zmin]
        print('V4690 overall dimensions: %.2f x %.2f x %.2f m' %
              (xmax-xmin,ymax-ymin,zmax-zmin))
        print('V4690 conservative garage envelope:', 'PASS' if fits else 'CHECK PLACEMENT')
    root['reference'] = 'User boat photographs; dimensions and trailer estimated'
    root['canopy'] = 'Raised' if BIMINI_RAISED else 'Folded for storage'
    root['parking_note'] = 'Bow toward west double door; stern toward east wall; no swept-path validation'
    root['vehicle_scale'] = VEHICLE_SCALE
    print('V4690 boat created; house, cameras, lighting and render settings unchanged.')
    return root


if __name__ == '__main__':
    build_vehicles()
