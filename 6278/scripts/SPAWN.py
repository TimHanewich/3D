"""Honor player spawn marker. Runs independently of sign.py in either order.
House/environment alignment is read when available; defaults work without them.
Rerun after changing house/environment placement or the matching sign controls.

Creates a geometry-free Empty named SPAWN in HONOR_Spawn.
Placed 1.5 meters in front of the 'Our future home!' sign at eye height.
Local -Z points toward the sign; local +Y is up, matching the player camera.
The position is already camera-eye height: the player must not add it again.
Include this Empty in the GLB export. No hiding is necessary: it has no
renderable geometry or materials. Custom Properties export is optional.
No automatic export/save and no changes to existing signs or house objects.
"""
import bpy
import math
from mathutils import Matrix, Vector

DISTANCE_IN_FRONT = 1.5
EYE_HEIGHT = 1.7
COLLECTION_NAME = 'HONOR_Spawn'
OWNER = 'honor_spawn_script'

# Independent controls matching sign.py. No sign objects are required.
SIGN_X = None
SIGN_Y = None
SIGN_Z = None
ANGLE_DEGREES = 0.0
ROAD_CLEARANCE = 2.0


def find_mesh(collection, prefix):
    return next((obj for obj in collection.all_objects
                 if obj.type == 'MESH' and obj.name.startswith(prefix)), None) if collection else None


bpy.context.view_layer.update()
house = bpy.data.collections.get('HONOR_FH1')
foundation = find_mesh(house, 'Main foundation')
anchor = foundation.matrix_world.copy() if foundation else Matrix.Identity(4)
if abs(anchor.determinant()) < 1e-9:
    raise RuntimeError('House transform is singular; restore nonzero scale.')
inverse = anchor.inverted()


def frame_points(obj):
    return [inverse @ (obj.matrix_world @ vertex.co) for vertex in obj.data.vertices]


x0, x1, front_y, base = 0.0, 10.06, 0.0, 0.0
if foundation:
    points = frame_points(foundation)
    x0, x1, base = min(p.x for p in points), max(p.x for p in points), min(p.z for p in points)
right_garage = house.get('garage_side_from_street', 'right') == 'right' if house else True
gx0, gx1 = (x1 - 5.97, x1) if right_garage else (x0, x0 + 5.97)
garage = find_mesh(house, 'Projecting garage foundation')
if garage:
    points = frame_points(garage)
    gx0, gx1, front_y = min(p.x for p in points), max(p.x for p in points), min(p.y for p in points)
sx = ((x0 + gx0) / 2 if right_garage else (gx1 + x1) / 2) if SIGN_X is None else SIGN_X
road_y = front_y - 7.0 - (sx - (x0 + x1) / 2) ** 2 / (2 * 185.0)
road = find_mesh(bpy.data.collections.get('HONOR_ENVIRONMENT'),
                 'Environment | gently curved unmarked residential road')
if road:
    columns = {}
    for point in frame_points(road):
        key = round(point.x, 6)
        columns[key] = max(columns.get(key, -float('inf')), point.y)
    xs = sorted(columns)
    for a, b in zip(xs[:-1], xs[1:]):
        if a <= sx <= b:
            t = (sx - a) / (b - a)
            road_y = columns[a] * (1 - t) + columns[b] * t
            break
sy = road_y + ROAD_CLEARANCE if SIGN_Y is None else SIGN_Y
sz = base - 0.035 if SIGN_Z is None else SIGN_Z
frame = (anchor @ Matrix.Translation((sx, sy, sz)) @
         Matrix.Rotation(math.radians(ANGLE_DEGREES), 4, 'Z'))
if DISTANCE_IN_FRONT <= 0 or EYE_HEIGHT <= 0:
    raise ValueError('Spawn distance and eye height must be positive.')
existing = bpy.data.objects.get('SPAWN')
if existing is not None and existing.get('spawn_owner') != OWNER:
    raise RuntimeError('An unrelated object is already named SPAWN; left untouched.')

# The independently calculated sign frame has its origin at lawn level.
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
