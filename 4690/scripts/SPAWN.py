"""Player spawn marker for 4690. Run manually AFTER sign.py.

Creates a geometry-free Empty named exactly SPAWN in its own collection.
Position is the player's CAMERA/eye position, not the player's feet.
Local -Z is forward and local +Y is up (camera convention).
Include this collection/Empty in your GLB export; do not hide it to make
it invisible. It already has no renderable geometry or materials.
Enable export Custom Properties if you want the optional metadata.
No scene generation, automatic export, save, or player-page changes.
"""
import bpy
from mathutils import Vector

DISTANCE_IN_FRONT = 1.5  # Meters from sign panel toward the road.
EYE_HEIGHT = 1.7        # Meters above the sign's lawn ground level.
GROUND_Z = -.055        # Same ground elevation as sign.py.
COLLECTION_NAME = 'H4690_Spawn'
OWNER = '4690_spawn_script'

panel = bpy.data.objects.get('H4690_AddressSign_Address panel')
if panel is None or panel.type != 'MESH':
    raise RuntimeError('Address panel not found. Run sign.py before SPAWN.py.')
if DISTANCE_IN_FRONT <= 0 or EYE_HEIGHT <= 0:
    raise ValueError('Spawn distance and eye height must be positive.')

existing = bpy.data.objects.get('SPAWN')
if existing is not None and existing.get('spawn_owner') != OWNER:
    raise RuntimeError('An unrelated object already has the name SPAWN; left untouched.')

bpy.context.view_layer.update()
# The panel's local -Y faces the road. Follow the actual panel transform
# so moving/rotating the sign before running this script is respected.
front = panel.matrix_world.to_quaternion() @ Vector((0, -1, 0))
front.z = 0
if front.length < 1e-6:
    raise RuntimeError('The address sign must face horizontally.')
front.normalize()
center = panel.matrix_world.translation.copy()
# Follow any vertical translation of the sign relative to sign.py's
# original panel center (.975 m), while retaining eye-level placement.
ground = GROUND_Z + center.z - (GROUND_Z + 1.03)
position = center + front * DISTANCE_IN_FRONT
position.z = ground + EYE_HEIGHT
forward = -front  # Level gaze toward sign, not a downward camera tilt.

collection = bpy.data.collections.get(COLLECTION_NAME)
if collection is None:
    collection = bpy.data.collections.new(COLLECTION_NAME)
if collection.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(collection)

marker = existing
if marker is None:
    marker = bpy.data.objects.new('SPAWN', None)
    collection.objects.link(marker)
elif collection not in marker.users_collection:
    collection.objects.link(marker)
marker.parent = None
marker.location = position
marker.rotation_mode = 'QUATERNION'
marker.rotation_quaternion = forward.to_track_quat('-Z', 'Y')
marker.scale = (1, 1, 1)
marker.empty_display_type = 'ARROWS'
marker.empty_display_size = .35
marker.hide_render = False
marker.hide_viewport = False
marker.hide_set(False)
marker['spawn_owner'] = OWNER
marker['spawn_position_type'] = 'camera_eye'
marker['eye_height_m'] = EYE_HEIGHT
marker['forward_axis'] = '-Z'
marker['up_axis'] = '+Y'
marker['reference'] = 'In front of address sign, facing sign; level gaze'
print('SPAWN eye position:', tuple(round(v, 3) for v in position))
print('Include SPAWN in GLB export. Player should use its world position and rotation.')
