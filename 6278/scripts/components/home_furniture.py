"""Farmhouse collection. Run after honor.py. Joinery in inches, room in metres."""
import bpy, bmesh
from math import pi, sin, cos, sqrt, exp
from mathutils import Matrix

MATTRESS = (76, 80)  # US king; retain Farmhouse frame heights and trim allowances
name = 'HONOR | Primary furniture'
col = bpy.data.collections.get(name)
if not col:
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
for obj in list(col.objects):
    if obj.get('farmhouse'):
        bpy.data.objects.remove(obj, do_unlink=True)


def finish(label, color, grain=None, textile=False):
    key = 'Farmhouse | ' + label
    # Inch-based UVs: keep the stripe repeat visible in 1080p room views.
    repeats = {'X': .85, 'Y': .45}
    if bpy.data.materials.get(key):
        existing = bpy.data.materials[key]
        if textile:
            for node in existing.node_tree.nodes:
                if node.type == 'TEX_WAVE' and node.bands_direction in repeats:
                    node.inputs['Scale'].default_value = repeats[node.bands_direction]
        return existing
    m = bpy.data.materials.new(key)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = m.diffuse_color
    bs.inputs['Roughness'].default_value = .82 if textile else .48
    if grain or textile:
        coords = nodes.new('ShaderNodeTexCoord')
        scale = nodes.new('ShaderNodeVectorMath')
        scale.operation = 'MULTIPLY'
        scale.inputs[1].default_value = grain or (1,1,1)
        link(coords.outputs['UV' if textile else 'Object'], scale.inputs[0])
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 7 if textile else 1
        link(scale.outputs[0], noise.inputs[0])
        source = noise.outputs[0]
        if textile:
            waves = []
            for axis, freq in repeats.items():
                w = nodes.new('ShaderNodeTexWave')
                w.bands_direction = axis
                w.inputs['Scale'].default_value = freq
                w.inputs['Distortion'].default_value = 1.2
                w.inputs['Detail Scale'].default_value = .18
                link(scale.outputs[0], w.inputs[0])
                waves.append(w.outputs['Fac'])
            tick = nodes.new('ShaderNodeMath')
            tick.operation = 'GREATER_THAN'
            tick.inputs[1].default_value = .985
            link(waves[1], tick.inputs[0])
            mix = nodes.new('ShaderNodeMath')
            mix.operation = 'SUBTRACT'
            link(waves[0], mix.inputs[0]); link(tick.outputs[0], mix.inputs[1])
            source = mix.outputs[0]
        ramp = nodes.new('ShaderNodeValToRGB')
        a,b = ramp.color_ramp.elements
        a.position, b.position = (.43,.54) if textile else (.26,.74)
        a.color = (*color,1)
        b.color = (.91,.91,.86,1) if textile else (.63,.46,.29,1)
        link(source,ramp.inputs[0]); link(ramp.outputs[0],bs.inputs['Base Color'])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .23
        bump.inputs['Distance'].default_value = .0006
        link(noise.outputs[0],bump.inputs['Height']); link(bump.outputs[0],bs.inputs['Normal'])
    return m


oak, upright, side = [finish(k,(.24,.145,.078),g) for k,g in [('Oak',(.22,5,7)),('Stiles',(6,5,.22)),('Rails',(6,.22,6))]]
blue = finish('Indigo running stitch',(.075,.15,.255),textile=True)
white = finish('Cotton',(.88,.86,.82))
dark = finish('Shadow',(.032,.017,.009))


def add(label, mesh, parent=None, pos=(0,0,0), mat=None):
    o = bpy.data.objects.new(label,mesh)
    col.objects.link(o)
    o['farmhouse'] = True
    o.parent = parent
    o.location = pos
    if mat:
        mesh.materials.append(mat)
    return o


def piece(label,x,y,angle):
    o = add(label,None)
    base = next((a for a in bpy.context.scene.objects if a.name.startswith('Main foundation')),None)
    frame = base.matrix_world if base else Matrix.Identity(4)
    o.matrix_world = frame @ Matrix.Translation((x,y,3.368)) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Scale(.0254,4)
    return o


def part(root,label,x,y,z,w,d,h,mat=oak,r=.065):
    mesh = bpy.data.meshes.new(label)
    bm = bmesh.new()
    if r is None:
        bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=.5)
    else:
        bmesh.ops.create_cube(bm,size=1)
    bmesh.ops.scale(bm,vec=(w,d,h),verts=list(bm.verts))
    bm.to_mesh(mesh); bm.free()
    obj = add(label,mesh,root,(x,y,z),mat)
    if r:
        mod = obj.modifiers.new('Eased edge','BEVEL')
        mod.width = r; mod.segments = 6; mod.harden_normals = True
    else:
        for p in mesh.polygons: p.use_smooth = True
    return obj


def cabinet(root,w,d,h,rows,base):
    def box(*args): return part(root,*args)
    front = 1-d/2
    span = max(width*n+(n-1)*1.25 for n,width,height in rows)
    box('Overhanging top',0,0,h-.5,w,d,1,oak,.105)
    box('Inset back',0,-front-.01,(base+h-1)/2,span,.45,h-1-base)
    box('Shadow behind fronts',0,front+.68,(base+h-1)/2,span,.12,h-1-base,dark)
    for s in (-1,1):
        x = s*(span/2+1)
        for t in (-1,1): box('Corner stile',x,t*(d/2-2),(h-1)/2,2,2,h-1,upright)
        box('Recessed side',x,0,(base+h-1)/2,1,d-6,h-1-base,upright)
        for z in (base/2,base+.5,h-1.5): box('Side stretcher',x,0,z,1.7,d-6,1,side)
    if w==66:
        box('Centre foot',0,0,base/2,2,2,base,upright)
        box('Long stretcher',0,0,base/2,span,1,1)
    rail = (h-1-base-sum(row[2]+.18 for row in rows))/(len(rows)+1)
    z = h-1
    for i,(n,width,height) in enumerate(rows):
        box('Face rail',0,front+.3,z-rail/2,span,.6,rail)
        z -= rail+height/2+.09
        # Leave .09 inch on each side of every drawer. Allocate all
        # remaining space in paired rows to the centre stile.
        if n == 1:
            width = span - .18
        gap = span - n*(width+.18)
        for j in range(n):
            x = (j-(n-1)/2)*(width+.18+gap)
            box('Drawer front' if height>1 else 'Pull-out tray',x,front+.31,z,width,.5,height)
            if i==0 or (h==55 and i==1):
                box('Escutcheon',x,front+.04,z+height*.23,.36,.09,.71,dark,.04)
                box('Lock inset',x,front-.011,z+height*.23,.15,.025,.45,oak,.01)
            for dx in ([0] if width<20 else [-width*.27,width*.27]):
                size = .74 if height<=1 else (1.08 if width<20 else 1.34)
                box('Pull neck',x+dx,front-.25,z,.62,.77,.62,oak,None)
                box('Turned oak pull',x+dx,front-.72,z,size,.85*size,size,oak,None)
        if n==2: box('Centre stile',0,front+.3,z,gap,.6,height+.18,upright)
        z -= height/2+.09
    box('Apron',0,front+.3,z-rail/2,span,.6,rail)


def cloth(root,label,n,m,point):
    vertices,uv,faces = [],[],[]
    for j in range(m+1):
        for i in range(n+1):
            xyz,st = point(2*i/n-1,j/m)
            vertices.append(xyz); uv.append(st)
            k = len(vertices)-1
            if i and j: faces.append((k-n-2,k-n-1,k,k-1))
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(vertices,[],faces); mesh.update()
    layer = mesh.uv_layers.new()
    for loop in mesh.loops: layer.data[loop.index].uv = uv[loop.vertex_index]
    for face in mesh.polygons: face.use_smooth = True
    o = add(label,mesh,root,mat=blue)
    hem = o.modifiers.new('Bound edges','SOLIDIFY'); hem.thickness = .13
    smooth = o.modifiers.new('Soft folds','SUBSURF'); smooth.render_levels = 1


def bed(root,w,l):
    def box(*args): return part(root,*args)
    for y,h,bottom in [(l/2+1.5,50,24),(-l/2-1.5,21.5,7)]:
        for s in (-1,1): box('Bed post',s*(w/2+1),y,(h-2)/2,4,4,h-2,upright)
        box('Inset panel',0,y,(h-2+bottom)/2,w-2,1,h-2-bottom)
        for z in (bottom+1.1,h-3.1): box('Panel rail',0,y,z,w-2,2.4,2.2)
        box('Crown',0,y,h-1.4,w+6.6,4.15,1.2)
        box('Cap',0,y,h-.4,w+7.5,4.5,.8,oak,.12)
    for s in (-1,1):
        for z,t,d in [(8,2,1.8),(12.25,6.5,1),(16.5,2,1.8)]: box('Side rail',s*(w/2+1),0,z,d,l-1,t,side)
    for i in range(10): box('Slat',0,(i-4.5)*(l+3)/10,15.5,w,(l+3)/10-4,1)
    box('Mattress',0,0,22.5,w,l,13,white,2.2)
    def drape(u,v):
        a = u*(w/2+12); b = l/2-1-(1-v)*(l+14)
        q = max(0,abs(a)-w/2+2); t = max(0,-b-l/2+2)
        def bend(f): return 5.9*(1-exp(-f/5))
        x = a+(-1 if a<0 else 1)*(bend(q)-q+.05*q*sin(.83*b+u))
        # Carry the hem beyond the projecting footboard crown.
        y = b+t-8.5*(1-exp(-t/6))+.028*t*sin(.74*a+v)
        z = 30.2-sqrt((q-bend(q))**2+(t-bend(t))**2)+.19*sin(.48*a+.2*b)+.14*cos(.73*b-.31*a)+.075*sin(2.7*b+.4*sin(a))
        return (x,y,z),(a,b)
    cloth(root,'Channel quilt',170,210,drape)
    for s in (-1,1):
        def sham(u,v):
            a = u*min(12,w*.235); b = 21*v
            puff = max(0,(1-u*u)*4*v*(1-v))**.52
            return (s*w*.245+a,l/2-9+.32*b-4.2*puff+.18*sin(2*a)*(1-puff),29.7+b+u*u*v-.6*v*sin(pi*v)),(a,b)
        cloth(root,'Flanged sham',60,50,sham)
        cloth(root,'Sham reverse',60,50,lambda u,v: (tuple(c+(7*max(0,(1-u*u)*4*v*(1-v))**.52 if i==1 else 0) for i,c in enumerate(sham(u,v)[0])),sham(u,v)[1]))


center = 14.68
bed(piece('Farmhouse bed',.25+(MATTRESS[1]+7.5)*.0127,center,pi/2),*MATTRESS)
for sign in (-1,1):
    cabinet(piece('Nightstand',.49,center+sign*(MATTRESS[0]/2+21)*.0254,pi/2),28.5,18.5,27,[(2,10.5,5),(1,22,5),(1,22,5)],5.5)
cabinet(piece('Double dresser',4.08,13.88,-pi/2),66,21,36,[(2,29.5,6),(2,29.5,8.5),(2,29.5,8.5)],6)
# Rear glazing centres in mirrored plan coordinates; leave room for baseboard.
cabinet(piece('Tall chest',10.06-(6.48+9.08)/2,16.54,0),38.5,21,55,[(2,15.5,5)]*2+[(1,32.5,1),(1,32.5,7.5)]+[(1,32.5,10)]*2,6.5)


def turned(parent,label,profile,material):
    # Radius / height pairs in inches from the tabletop.
    verts, faces = [], []
    for j,(r,z) in enumerate(profile):
        for i in range(96):
            a = i*pi/48
            verts.append((r*cos(a),r*sin(a),z))
            if j:
                k = j*96+i
                nxt = j*96+(i+1)%96
                faces.append((k-96,nxt-96,nxt,k))
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(verts,[],faces); mesh.update()
    for face in mesh.polygons: face.use_smooth = True
    return add(label,mesh,parent,mat=material)


linen = finish('Natural linen',(.82,.71,.54))
tree = linen.node_tree
if tree.nodes.get('Shade transmission'):
    tree.nodes['Shade transmission'].inputs[0].default_value = .68
else:
    blend = tree.nodes.new('ShaderNodeMixShader')
    blend.name = 'Shade transmission'
    blend.inputs[0].default_value = .68
    diffuse = tree.nodes.new('ShaderNodeBsdfTranslucent')
    diffuse.inputs[0].default_value = (.95,.83,.65,1)
    tree.links.new(tree.nodes.get('Principled BSDF').outputs[0],blend.inputs[1])
    tree.links.new(diffuse.outputs[0],blend.inputs[2])
    tree.links.new(blend.outputs[0],tree.nodes.get('Material Output').inputs[0])


def lamp(table):
    root = add('Bedside lamp',None,table,(0,1,27))
    turned(root,'Turned baluster',[(0,0),(3.5,0),(3.6,.12),(3.6,.45),(3.5,.55),(3.2,.58),(3.2,.83),(3,1),(2,1.25),(1.3,1.6),(.92,2),(.85,2.45),(1.35,2.58),(1.4,2.8),(1.22,3),(1.65,3.35),(1.97,3.9),(2.1,4.6),(2,5.4),(1.7,6.3),(1.15,7.6),(.86,8.8),(.76,10.4),(1.05,10.55),(1.07,10.78),(.8,11),(.73,12.4),(.83,13.5),(1.17,14.1),(1.38,14.3),(1.38,14.55),(.65,14.8),(.65,17),(0,17)],upright)
    turned(root,'Tapered linen',[(7,15),(5.65,25)],linen)
    for r,z in [(7,15),(5.704,24.6)]:
        turned(root,'Folded binding',[(r, z),(r+.045,z),(r-.009,z+.4),(r-.054,z+.4)],linen)
    for angle in (0,2*pi/3,4*pi/3):
        spoke = part(root,'Shade spider',3.25*cos(angle),3.25*sin(angle),16,6.8,.06,.06,dark,.015)
        spoke.rotation_euler.z = angle
    light = bpy.data.lights.new('Warm bedside bulb','POINT')
    light.energy = 30.0
    light.color = (1,.61,.32)
    light.shadow_soft_size = .045
    add('Bedside bulb',light,root,(0,0,19.5))


for table in list(col.objects):
    if table.get('farmhouse') and table.name.startswith('Nightstand'):
        lamp(table)
