"""Honor player spawn marker. Run manually AFTER sign.py.

Creates a geometry-free Empty named SPAWN in HONOR_Spawn.
Placed 1.5 meters in front of the 'Our future home!' sign at eye height.
Local -Z points toward the sign; local +Y is up, matching the player camera.
The position is already camera-eye height: the player must not add it again.
Include this Empty in the GLB export. No hiding is necessary: it has no
renderable geometry or materials. Custom Properties export is optional.
No automatic export/save and no changes to existing signs or house objects.
"""
import bpy
from mathutils import Vector

DISTANCE_IN_FRONT = 1.5
EYE_HEIGHT = 1.7
COLLECTION_NAME = 'HONOR_Spawn'
OWNER = 'honor_spawn_script'

signs = bpy.data.collections.get('HONOR_SIGN')
panel = next((obj for obj in signs.all_objects
              if obj.type == 'MESH' and
              obj.name.startswith('Sign | charcoal outer frame') and
              obj.get('honor_sign_generated')), None) if signs else None
if panel is None:
    raise RuntimeError('Honor message sign not found. Run sign.py before SPAWN.py.')
if DISTANCE_IN_FRONT <= 0 or EYE_HEIGHT <= 0:
    raise ValueError('Spawn distance and eye height must be positive.')
existing = bpy.data.objects.get('SPAWN')
if existing is not None and existing.get('spawn_owner') != OWNER:
    raise RuntimeError('An unrelated object is already named SPAWN; left untouched.')

bpy.context.view_layer.update()
# Honor sign meshes store their geometry in SIGN_FRAME coordinates.
# Its local origin is at lawn level, unlike a centered panel object.
frame = panel.matrix_world
up = (frame.to_quaternion() @ Vector((0, 0, 1))).normalized()
front = frame.to_quaternion() @ Vector((0, -1, 0))
front -= up * front.dot(up)
if front.length < 1e-6:
    raise RuntimeError('Cannot determine the sign facing direction.')
front.normalize()
position = frame.translation + front * DISTANCE_IN_FRONT + up * EYE_HEIGHT
forward = -front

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
marker['reference'] = 'In front of Honor message sign, facing sign'
print('Honor SPAWN eye position:', tuple(round(v, 3) for v in position))
print('Include SPAWN in your GLB export for the scene explorer.')
