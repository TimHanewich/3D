"""Animate pool_water.py's pool ripples and flowing waterfall in Blender.

Run pool.py and pool_water.py first. Re-running updates only the animation
created here; it does not change the timeline, cameras, or other objects.
The motion is procedural, not a fluid simulation. Shape-key drivers deform
both the surface and its impact bubbles; moving shader coordinates carry the
waterfall highlights downward. Drivers use the scene FPS at build time.
Blender shader drivers do not automatically export as animated glTF shaders.
"""
import math
import bpy

FT = 0.3048
PREFIX = 'Pool animation | '
OWNER = 'honor_pool_water_generated'
collection = bpy.data.collections.get('HONOR_POOL_WATER')
if collection is None or not collection.get(OWNER):
    raise RuntimeError('Run pool.py and pool_water.py before pool_animate.py.')


def owned_object(name):
    obj = collection.objects.get(name)
    if obj is None or obj.type != 'MESH' or not obj.get(OWNER):
        raise RuntimeError('Missing pool_water.py object: ' + name)
    return obj

surface = owned_object('Pool water | rippled L-shaped surface')
bubbles = owned_object('Pool water | delicate impact bubbles')
fall = owned_object('Pool water | 36 inch sheer descent')
if not fall.data.materials or not fall.data.materials[0].get(OWNER):
    raise RuntimeError('Missing owned waterfall material from pool_water.py.')
mat = fall.data.materials[0]
scene = bpy.context.scene
fps = scene.render.fps / scene.render.fps_base
if fps <= 0:
    raise RuntimeError('Scene FPS must be positive.')


def prepare_keys(obj, names):
    # Remove only this script's keys, preserving unrelated artist shape keys.
    if obj.data.shape_keys:
        keys = obj.data.shape_keys.key_blocks
        for name in names:
            key = keys.get(PREFIX + name)
            if key:
                obj.shape_key_remove(key)
    if obj.data.shape_keys is None:
        obj.shape_key_add(name='Basis', from_mix=False)
    result = []
    for name in names:
        key = obj.shape_key_add(name=PREFIX + name, from_mix=False)
        key.slider_min, key.slider_max = -2.0, 2.0
        result.append(key)
    return result


def drive(key, expression):
    fcurve = key.driver_add('value')
    fcurve.driver.type = 'SCRIPTED'
    fcurve.driver.expression = expression


def surface_motion(obj):
    keys = prepare_keys(obj, ('wind cosine', 'wind sine', 'impact cosine', 'impact sine'))
    basis = obj.data.shape_keys.key_blocks[0]
    for i, base in enumerate(basis.data):
        x, y = base.co.x / FT, base.co.y / FT
        # Match the still's spatial frequencies, then travel away from the
        # waterfall. Frame 1 equals the original mesh exactly.
        a = 2.1*x + 1.3*y
        b = 3.8*y - 1.4*x
        r = math.hypot((x - 18.0)*0.8, (y - 26.39)*1.15)
        impact = 0.045 * math.exp(-0.8*r)
        zsin = FT * (0.019*math.sin(a) + 0.012*math.sin(b))
        zcos = FT * (0.019*math.cos(a) + 0.012*math.cos(b))
        radsin = FT * impact * math.sin(9.5*r)
        radcos = FT * impact * math.cos(9.5*r)
        for key, dz in zip(keys, (zsin, zcos, radsin, radcos)):
            key.data[i].co.z = base.co.z + dz
    t = '((frame-1)/%.12g)' % fps
    for key, expr in zip(keys, ('cos(1.3*%s)-1' % t, '-sin(1.3*%s)' % t,
                                'cos(3.4*%s)-1' % t, '-sin(3.4*%s)' % t)):
        drive(key, expr)


surface_motion(surface)
surface_motion(bubbles)

# Subtle travelling corrugations, pinned at the outlet so the sheet does not
# detach. Its lowest row remains below the pool surface throughout the motion.
keys = prepare_keys(fall, ('sheet cosine', 'sheet sine'))
basis = fall.data.shape_keys.key_blocks[0]
for i, base in enumerate(basis.data):
    x, y = base.co.x/FT, base.co.y/FT
    t = min(1.0, max(0.0, (26.90-y)/0.51))
    phase = (x-16.5)*42.0 + t*14.0
    amplitude = FT * 0.018 * math.sin(math.pi*t)**0.7
    keys[0].data[i].co.y = base.co.y + amplitude * math.sin(phase)
    keys[1].data[i].co.y = base.co.y + amplitude * math.cos(phase)
time = '((frame-1)/%.12g)' % fps
drive(keys[0], 'cos(4.0*%s)-1' % time)
drive(keys[1], '-sin(4.0*%s)' % time)

# Insert a named coordinate offset ahead of each object-coordinate consumer.
# +Z in texture space makes the visible streaks travel downward in world Z.
nodes, links = mat.node_tree.nodes, mat.node_tree.links
for coord in [n for n in nodes if n.type == 'TEX_COORD']:
    label = 'Pool flow offset | ' + coord.name
    offset = nodes.get(label)
    if offset is None:
        targets = [(link.to_node, link.to_socket) for link in list(coord.outputs['Object'].links)]
        if not targets:
            continue
        offset = nodes.new('ShaderNodeVectorMath')
        offset.name = label
        offset.label = 'Downward waterfall flow'
        offset.operation = 'ADD'
        links.new(coord.outputs['Object'], offset.inputs[0])
        for node, socket in targets:
            links.new(offset.outputs[0], socket)
    offset.inputs[1].default_value = (0.0, 0.0, 0.0)
    fcurve = offset.inputs[1].driver_add('default_value', 2)
    fcurve.driver.type = 'SCRIPTED'
    fcurve.driver.expression = '0.24*((frame-1)/%.12g)' % fps

bpy.context.view_layer.update()
print('Pool animation added: travelling surface ripples and downward waterfall flow.')
