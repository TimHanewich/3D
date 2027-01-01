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
    ('Den', (4.13000017, 6.86999989, 1.53999996), (6.65618402, 9.95169735, 1.888623), 12.0),
    ('Cafe to living', (4.13,10.65,1.62), (7.5,15,1.62), 20),
    ('Great room', (9.48,16.42,1.62), (4.6,13.4,1.62), 19),
    ('Living to lanai', (9.5, 12.64999962, 1.60000002), (6.23223954, 14.94737148, 1.80934429), 15.0),
    ('Kitchen island', (6.4,16.4,1.68), (1.7,14.1,1.68), 23),
    ('Kitchen reverse', (1.09999996, 13.05000019, 1.67999995), (3.15583282, 16.395298, 0.9167642), 14.0),
    ('Garage', (0.62000042, 0.62, 1.62), (3.17629295, 3.6767683, 1.2713778), 14.0),
    ('Loft', (6.22,6.89,4.78), (8.3,10.3,4.78), 18),
    ('Primary suite', (9.54169529, 16.45745087, 5.49529696), (7.04909187, 13.70772266, 4.00334406), 14.0),
    ('Primary windows', (5.98169189, 12.6956749, 5.29381227), (8.71470529, 15.48933697, 4.4417038), 14.0),
    ('Primary bath', (3.2761274, 15.05985737, 5.32107973), (6.85743862, 16.32716751, 4.06882858), 12.0),
    ('Bedroom two', (3.246555386, 9.291542053, 5.437365532), (-0.040776672, 7.217288971, 4.493478298), 12.0),
    ('Bedroom three', (3.133472977, 14.089697838, 5.418200016), (0.685441551, 11.321298599, 3.887477875), 12.0),
    ('Guest bath', (4.26,9.32,4.76), (4.54,6.98,4.35), 16),
    ('Covered lanai', (0.48000008, 17.60000038, 1.60000002), (3.35640579, 20.22048378, 0.67298371), 10.0),
    ('Backyard retreat', (10.0,29,2.3), (5.3,22.3,1.1), 16),
    ('Elevated rear', (-5,32,8.4), (7,17.3,0.5), 19),
    ('Pool deck toward house', (0.16788822, 25.80387497, 2.18654847), (3.09532791, 23.20101166, 1.37710583), 12.0),
    ('Pool deck left toward house', (9.64,25.76,1.95), (5.4,19.9,1.05), 14),
    ('Kitchen island to cabinets', (3.07086426, 14.73394012, 2.11854506), (-0.74865574, 14.29161835, 1.01599503), 14.0),
    ('Primary bath alternate', (4.52472263, 14.58917046, 5.21454144), (2.92192274, 18.16315842, 4.40358782), 12.0),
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
        if number == 24 and cam is None:
            source = scene.objects.get('Camera')
            if (source is not None and source.type == 'CAMERA' and not source.get(tag)
                    and (source.matrix_world.translation-world(eye)).length < .0001
                    and (-source.matrix_world.col[2].xyz-(world(focus)-world(eye)).normalized()).length < .0001
                    and abs(source.data.lens-lens) < .0001):
                cam = source
                if cam.name not in group.objects:
                    group.objects.link(cam)
                cam[tag] = number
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
