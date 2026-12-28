"""Run after honor.py. Listing cameras only; no render or timeline changes."""
import bpy
from mathutils import Matrix, Vector

RIGHT_GARAGE = True  # Fallback when the garage slab is unavailable.
SHOW_FIRST = False   # Keep the active camera unless there isn't one.
# Plan coordinates before mirroring: name, eye, point of interest, lens in mm.
# Level interiors keep the door jambs and windows vertical.
VIEWS = [
    ('Curb appeal', (5,-17,1.8), (5,2,3.1), 36),
    ('Front three quarter', (14,-12,2.5), (4.8,4,3), 32),
    ('Porch approach', (7.8,1.3,1.55), (8.35,6,1.55), 24),
    ('Foyer', (8.04,6.85,1.6), (8,12,1.6), 18),
    ('Den', (4.13,6.87,1.54), (6.4,9.45,1.54), 17),
    ('Cafe to living', (4.13,10.65,1.62), (7.5,15,1.62), 20),
    ('Great room', (9.48,16.42,1.62), (4.6,13.4,1.62), 19),
    ('Living to lanai', (9.5,12.65,1.6), (5.7,16.6,1.6), 20),
    ('Kitchen island', (6.4,16.4,1.68), (1.7,14.1,1.68), 23),
    ('Kitchen reverse', (1.1,13.05,1.68), (5,15.25,1.68), 18),
    ('Garage', (.62,.62,1.62), (3.35,6,1.62), 18),
    ('Loft', (6.22,6.89,4.78), (8.3,10.3,4.78), 18),
    ('Primary suite', (9.47,16.36,4.78), (6.35,12.9,4.78), 18),
    ('Primary windows', (6.2,12.92,4.78), (9,16.15,4.78), 18),
    ('Primary bath', (3.12,15.23,4.77), (5.25,15.33,4.48), 16),
    ('Bedroom two', (3.24,9.28,4.74), (.85,6.98,4.74), 17),
    ('Bedroom three', (3.22,11.55,4.74), (.82,14.1,4.74), 17),
    ('Guest bath', (4.26,9.32,4.76), (4.54,6.98,4.35), 16),
    ('Covered lanai', (.48,17.6,1.6), (4.5,23.0,1.2), 14),
    ('Backyard retreat', (10.0,29,2.3), (5.3,22.3,1.1), 16),
    ('Elevated rear', (-5,32,8.4), (7,17.3,0.5), 19),
    ('Pool deck toward house', (.42,25.76,1.95), (5.4,19.9,1.05), 14),
    ('Pool deck left toward house', (9.64,25.76,1.95), (5.4,19.9,1.05), 14),
]


def install():
    scene = bpy.context.scene
    tag = 'honor_listing_camera_v1'
    house = bpy.data.collections.get('HONOR_FH1')
    meshes = list(house.all_objects) if house else []
    def slab(prefix):
        return next((o for o in meshes if o.name.startswith(prefix)), None)
    foundation = slab('Main foundation')
    garage = slab('Projecting garage foundation')
    frame = foundation.matrix_world.copy() if foundation else Matrix.Identity(4)
    right = RIGHT_GARAGE
    if garage:
        local = frame.inverted() @ garage.matrix_world
        right = sum((local @ Vector(v)).x for v in garage.bound_box)/8 > 5.03
    def world(p):
        x,y,z = p
        return frame @ Vector((10.06-x if right else x,y,z))

    group = next((c for c in scene.collection.children if c.get(tag)), None)
    if not group:
        group = bpy.data.collections.new('HONOR | Listing cameras')
        group[tag] = True
        scene.collection.children.link(group)
    existing = {o[tag]: o for o in group.objects if o.type == 'CAMERA' and o.get(tag)}
    for number,(title,eye,focus,lens) in enumerate(VIEWS,1):
        name = 'Listing %02d | %s' % (number,title)
        cam = existing.pop(number,None)
        if cam is None:
            cam = bpy.data.objects.new(name,bpy.data.cameras.new(name))
            group.objects.link(cam)
            cam[tag] = number
        cam.name = name
        cam.data.sensor_width = 36
        cam.data.lens = lens
        cam.data.clip_start = .035
        cam.data.clip_end = 500
        cam.data.display_size = .23
        cam.location = world(eye)
        cam.rotation_euler = (world(focus)-world(eye)).to_track_quat('-Z','Y').to_euler()
        if number == 1 and (SHOW_FIRST or not scene.camera):
            scene.camera = cam
    bpy.context.view_layer.update()
    print('Honor: %d listing cameras ready.' % len(VIEWS))


install()
