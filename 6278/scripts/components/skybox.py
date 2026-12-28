"""Procedural daylight world for Honor. Run directly or via honor.py."""
import bpy

CLOUD_SCALE = 4.5
CLOUD_THRESHOLD = 0.49  # Raise for clearer skies.

scene = bpy.context.scene
world = bpy.data.worlds.get('Honor daylight') or bpy.data.worlds.new('Honor daylight')
scene.world = world
scene.render.film_transparent = False
world.use_nodes = True
tree = world.node_tree
tree.nodes.clear()


def node(kind, x, y):
    n = tree.nodes.new('ShaderNode' + kind)
    n.location = x, y
    return n


link = tree.links.new
coord = node('TexCoord', -1100, 0)
direction = node('VectorMath', -900, 0)
direction.operation = 'SCALE'
direction.inputs['Scale'].default_value = -1
link(coord.outputs['Normal'], direction.inputs[0])
z = node('SeparateXYZ', -700, 300)
link(direction.outputs[0], z.inputs[0])
sky = node('ValToRGB', -430, 400)
sky.color_ramp.elements[0].color = (.67, .85, 1, 1)
sky.color_ramp.elements[1].color = (.035, .21, .65, 1)
sky.color_ramp.elements.new(.35).color = (.14, .49, .95, 1)
link(z.outputs['Z'], sky.inputs[0])
# Project rays onto a cloud layer, compressing distant clouds near the horizon.
height = node('Math', -700, -170)
height.operation = 'MAXIMUM'
height.inputs[1].default_value = .035
link(z.outputs['Z'], height.inputs[0])
plane = node('VectorMath', -490, -170)
plane.operation = 'DIVIDE'
link(direction.outputs[0], plane.inputs[0])
link(height.outputs[0], plane.inputs[1])
noise = node('TexNoise', -270, -170)
noise.inputs['Scale'].default_value = CLOUD_SCALE * .25
noise.inputs['Detail'].default_value = 6
noise.inputs['Roughness'].default_value = .58
link(plane.outputs[0], noise.inputs['Vector'])
cloud = node('ValToRGB', -50, -170)
cloud.color_ramp.interpolation = 'EASE'
cloud.color_ramp.elements[0].position = CLOUD_THRESHOLD
cloud.color_ramp.elements[1].position = CLOUD_THRESHOLD + .15
link(noise.outputs[0], cloud.inputs[0])
fade = node('Math', -40, 160)
fade.operation = 'MULTIPLY'
fade.use_clamp = True
fade.inputs[1].default_value = 7
link(z.outputs['Z'], fade.inputs[0])
mask = node('Math', 240, 0)
mask.operation = 'MULTIPLY'
link(fade.outputs[0], mask.inputs[0])
link(cloud.outputs[0], mask.inputs[1])
mix = node('MixRGB', 450, 300)
mix.inputs[2].default_value = (1, 1, 1, 1)
link(mask.outputs[0], mix.inputs[0])
link(sky.outputs[0], mix.inputs[1])
bg = node('Background', 660, 300)
link(mix.outputs[0], bg.inputs[0])
link(bg.outputs[0], node('OutputWorld', 870, 300).inputs[0])
