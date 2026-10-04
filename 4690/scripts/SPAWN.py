"""Player spawn marker for 4690. Runs independently of sign.py in either order.
Uses the matching default sign coordinates; no other script must run first.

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

# Independent placement, matching sign.py's default address-sign location.
# Update this setting too if you customize the sign position.
SIGN_POSITION = (-9.45, -14.25)
if DISTANCE_IN_FRONT <= 0 or EYE_HEIGHT <= 0:
    raise ValueError('Spawn distance and eye height must be positive.')

existing = bpy.data.objects.get('SPAWN')
if existing is not None and existing.get('spawn_owner') != OWNER:
    raise RuntimeError('An unrelated object already has the name SPAWN; left untouched.')

front = Vector((0, -1, 0))
position = Vector((SIGN_POSITION[0], SIGN_POSITION[1], GROUND_Z))
position += front * DISTANCE_IN_FRONT
position.z += EYE_HEIGHT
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
