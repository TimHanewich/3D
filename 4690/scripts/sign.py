"""4690 address sign beside the driveway at the road.
Run manually in Blender after environment.py. Coordinates are world meters,
matching house.py. Replaces only the H4690_AddressSign collection on rerun.
No changes to house, landscaping, street sign, lighting or render settings.
Placement and dimensions are illustrative estimates; no automatic save.
"""
import math
import bpy

PREFIX = 'H4690_AddressSign'
# East edge of widened driveway is x=-10.5; road frontage is y=-15.
# Set the sign in the lawn beside that entrance, facing south toward road.
SIGN_POSITION = (-9.45, -14.25)
GROUND_Z = -.055
SIGN_WIDTH = 1.65
SIGN_HEIGHT = .38
SIGN_CENTER_HEIGHT = 1.03
TEXT = '4690 Deer Creek Blvd'

if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
old = bpy.data.collections.get(PREFIX)
if old:
    for ob in list(old.all_objects):
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data is not None and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Curve):
                bpy.data.curves.remove(data)
    bpy.data.collections.remove(old)
root = bpy.data.collections.new(PREFIX)
bpy.context.scene.collection.children.link(root)


def material(name, color, roughness=.5, metallic=0):
    mat = bpy.data.materials.get(PREFIX+'_'+name)
    if mat is None:
        mat = bpy.data.materials.new(PREFIX+'_'+name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial')
    shader = nodes.new('ShaderNodeBsdfPrincipled')
    mat.node_tree.links.new(shader.outputs['BSDF'],output.inputs['Surface'])
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metallic
    return mat


paint = material('Deep green enamel', (.025, .075, .044), .42)
ivory = material('Ivory border and lettering', (.94, .91, .79), .48)
postmat = material('Dark bronze posts', (.075, .065, .044), .48, .4)
sx, sy = SIGN_POSITION
cz = GROUND_Z+SIGN_CENTER_HEIGHT


def box(name, center, size, mat, bevel=.004):
    x, y, z = (value/2 for value in size)
    verts = [(a*x,b*y,c*z) for a,b,c in
             [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
              (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    data = bpy.data.meshes.new(PREFIX+'_'+name)
    data.from_pydata(verts, [], [(0,3,2,1),(4,5,6,7),(0,1,5,4),
                               (1,2,6,5),(2,3,7,6),(3,0,4,7)])
    data.update()
    data.materials.append(mat)
    ob = bpy.data.objects.new(PREFIX+'_'+name, data)
    root.objects.link(ob)
    ob.location = center
    if bevel:
        mod = ob.modifiers.new('Soft sign edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
    return ob


# Twin posts sit behind the panel so neither intersects its lettering.
for side in (-1, 1):
    px = sx+side*SIGN_WIDTH*.36
    top = cz+SIGN_HEIGHT/2+.015
    bottom = GROUND_Z-.12
    box('Support post', (px,sy+.085,(bottom+top)/2),
        (.055,.055,top-bottom), postmat)
    box('Post cap', (px,sy+.085,top+.012), (.073,.073,.024), postmat)
    box('Mounting spacer', (px,sy+.045,cz), (.07,.06,.085), postmat)
box('Address panel', (sx,sy,cz), (SIGN_WIDTH,.045,SIGN_HEIGHT), paint, .009)
# Thin cream frame on the road-facing side of the panel.
front_y = sy-.028
for z in (cz-SIGN_HEIGHT/2+.018,cz+SIGN_HEIGHT/2-.018):
    box('Horizontal border', (sx,front_y,z), (SIGN_WIDTH-.025,.012,.018), ivory)
for x in (sx-SIGN_WIDTH/2+.018,sx+SIGN_WIDTH/2-.018):
    box('Vertical border', (x,front_y,cz), (.018,.012,SIGN_HEIGHT-.045), ivory)

text = bpy.data.curves.new(PREFIX+'_Address lettering', type='FONT')
text.body = TEXT
text.align_x = 'CENTER'
text.align_y = 'CENTER'
text.size = .14
text.extrude = .0008
text.resolution_u = 8
text.materials.append(ivory)
ob = bpy.data.objects.new(PREFIX+'_Address lettering', text)
root.objects.link(ob)
ob.location = (sx,sy-.036,cz)
# Text local +Z normal points toward -world Y, toward the road.
ob.rotation_euler = (math.pi/2,0,0)
bpy.context.view_layer.update()
# Fit exact wording without assuming a particular installed font width.
if ob.dimensions.x > SIGN_WIDTH-.16:
    text.size *= (SIGN_WIDTH-.16)/ob.dimensions.x
root['Address'] = TEXT
root['Placement'] = 'Lawn east of driveway entrance, beside road; faces south'
print('4690 address sign created; existing scene geometry unchanged.')
