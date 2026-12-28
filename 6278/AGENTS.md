# AGENTS.md

First, read [the root AGENTS.md](../AGENTS.md) to know what this repo is and your role.

## Info
- In [here](./scripts/components/) are a series of .py scripts meant to be run in blender to 3D model out a home.
    - [cameras.py](./scripts/components/cameras.py) creates multiple cameras in the scene.
- [all.py](./scripts/all.py) is one script that will run them all, assembling the full scene in blender.

## Rendering
You may be asked to render the scene and create some stills. If you do, you will have to judge how "life-like" to make the scene. For example, perhaps you make the water in the pool look super real, with ripples,  along water appearing to flow from a waterfall. Same with lighting.

If you are asked to render, there are several methods you can take. But one straightforward one is to write a `.py` script that will do this all for you, and then run it. Below is an example of one:

```py
import bpy,runpy,pathlib
root=pathlib.Path('C:/Users/timh/Downloads/tah/3D/6278/scripts/components');dest=root.parents[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in 'honor environment neighbors pool pool_furniture grill appliances motorcycle vespa spawn skybox cameras'.split():
 print('Building',n,flush=True);runpy.run_path(str(root/(n+'.py')),run_name='__main__');bpy.context.view_layer.update()
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=256;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=True;s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
cams=[next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('Listing '+str(i))) for i in (19,20,21)]
s.camera=cams[0];s.render.filepath=str(dest/'Honor6278_19.png')
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D': area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(dest/'Honor6278.blend'),compress=True)
for i,c in enumerate(cams,19):
 s.camera=c;s.render.filepath=str(dest/f'Honor6278_{i}.png');bpy.ops.render.render(write_still=True)
```