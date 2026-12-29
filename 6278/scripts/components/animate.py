"""Honor walkthrough. Run after cameras.py; no rendering or saving."""
import bpy
from math import pi, atan2, hypot
from mathutils import Vector

s = bpy.context.scene
fps = s.render.fps / s.render.fps_base
views = {int(o.name[8:10]): o for o in s.objects if o.type == 'CAMERA' and o.name.startswith('Listing ')}
bpy.context.view_layer.update()
# Intermediate points in brochure coordinates. Retrace the narrow passages.
garage = [(1.23,12.55),(1.23,10.05),(1.45,5)]
hall = [(5.65,10.43),(4.22,10.43)]
route = [2, 1, (6.95,-4,1.65),(6.95,-1,1.6), 3, (8.04,5.6), 4,
         (8,9.3),(6,9.3),5,(6,9.3),(8,9.3),(8,11.2),(5,11.3),6,
         (4.25,12.8), (3.55,13), 10,*garage,11,*garage[::-1],
         (1.4,13),(3.6,13),24,(4,15.9),9,
         # Cross the slider's middle panel straight on, then circle the pool.
         (2.36,16.2),(2.36,17.9),19,(.65,20),(.65,24.8),22,
         (5,25.76),23,(9.4,20),(9.4,18.6),(2.36,18.6),(2.36,16.1),7,8,
         (9.32,12.15,1.7),(9.32,7.55,4.78),(9.32,6.98,4.78),12,
         (6.4,10.43),*hall,(4.22,9.87),18,(4.22,10.43),(3.04,10.43),16,
         (3.04,10.43),17,(3.04,10.43),*hall[::-1],(6.18,10.5),(6.18,12.4),14,
         (7,14),(7,15.32),15,(7,15.32),13]
name = 'Honor | Walkthrough'
cam = next((o for o in s.objects if o.get('honor_tour')), None)
if cam is None:
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    cam['honor_tour'] = True
    s.collection.objects.link(cam)
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.data.clip_start = .025
cam.data.sensor_width = views[1].data.sensor_width
cam.rotation_mode = 'XYZ'
for m in list(s.timeline_markers):
    if m.name.startswith('Tour: '):
        s.timeline_markers.remove(m)


def pose(n):
    obj = views[n]
    mat = obj.matrix_world
    d = -mat.col[2].xyz
    return mat.translation, atan2(d.z, hypot(d.x,d.y)) + pi/2, atan2(-d.x,d.y), obj.data.lens


def key(frame, p, pitch, yaw, lens):
    cam.location = p
    cam.rotation_euler = (pitch,0,yaw)
    cam.data.lens = lens
    cam.keyframe_insert('location', frame=frame)
    cam.keyframe_insert('rotation_euler', frame=frame)
    cam.data.keyframe_insert('lens', frame=frame)


def ease(t):
    return t*t*(3-2*t)


frame = 1
points = []
for item in route:
    if not isinstance(item,int):
        x,y,*height = item
        points.append(Vector((10.06-x,y,height[0] if height else points[-1].z)))
        continue
    end, pitch, yaw, lens = pose(item)
    if points:
        points.append(end)
        # Chaikin corner rounding; preserve endpoints and straight door runs.
        for _ in range(3):
            points = [points[0]] + [a.lerp(b,t) for a,b in zip(points,points[1:]) for t in (.25,.75)] + [end]
        lengths = [0.0]
        for a,b in zip(points,points[1:]):
            lengths.append(lengths[-1]+(b-a).length)
        yaw = old_yaw + (yaw-old_yaw+pi)%(2*pi)-pi
        frames = round(fps*max(2, lengths[-1]/(2.5 if item<=3 else 1.24), abs(yaw-old_yaw)/.62))
        j = 1
        for i in range(1,frames):
            t = ease(i/frames)
            distance = t*lengths[-1]
            while lengths[j] < distance:
                j += 1
            p = points[j-1].lerp(points[j],(distance-lengths[j-1])/(lengths[j]-lengths[j-1]))
            pan = old_yaw+t*(yaw-old_yaw)
            tilt = old_pitch+t*(pitch-old_pitch)
            if item == 12:
                # Look up the flight, then turn toward the loft at the landing.
                stair = old_yaw + (-old_yaw)%(2*pi)-pi
                yaw = stair + (yaw-stair+pi)%(2*pi)-pi
                enter = ease(min(1, i/frames*3))
                leave = ease(max(0, (i/frames-.63)/.37))
                pan = old_yaw + enter*(stair-old_yaw) + leave*(yaw-stair)
                tilt += .32*enter*(1-leave)
            key(frame+i,p,tilt,pan,old_lens+t*(lens-old_lens))
        frame += frames
    s.timeline_markers.new('Tour: '+views[item].name,frame=frame)
    key(frame,end,pitch,yaw,lens)
    frame += round(fps*(3 if item in (2,13) else 2))
    key(frame,end,pitch,yaw,lens)
    points = [end]
    old_pitch,old_yaw,old_lens = pitch,yaw,lens
s.camera = cam
s.frame_start, s.frame_end = 1, frame
s.frame_set(1)
print('Honor tour:',frame,'frames',round(frame/fps),'seconds')
