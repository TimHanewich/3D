## To Change:

## When Rendering
Prompt:
```
In [here](C:\Users\timh\Downloads\tah\3D\6278\scripts) are a series of .py scripts meant to be run in blender to 3D model out a home. Please use shell commands to run them all in blender and then save the resulting `.blend` file as `6278.blend` in my Downloads folder please. After doing so, please continue to use shell commands to render highly realistic renderings of the home in various places in it. One for every room at least. But for the pool, take a photo from 10 different positions. Capture at least 30 photos during the day like this, and then do another 30 at night time. I want the scene to look as realistic as possible. Highly realistic, great lighting, high resolution. For the pool water, use clear, refractive water, with subtle ripples. Save all the renderings to a folder called "RENDERINGS" in my Downloads please.
```

It is recommended the AI writes one big `.py` file to perform the building and camera capturing. Here is one for example:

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

### Quality Key
| Aspect | Low (fast, rougher) | High (slow, better) |
|---|---|---|
| Engine | Eevee | Cycles |
| Resolution | 960×540 | 3840×2160 (4K); 1920×1080 is a good middle |
| Samples (Cycles) | 32–64 | 500–2000+ |
| Noise threshold (Cycles) | 0.1 | 0.005 |
| Samples (Eevee) | 16 | 128+ |
| Light bounces (Cycles) | 2–4 total | 12+ total |
| Frame rate | 24 fps | 60 fps (smoother, not sharper) |
| Motion blur | Off | On |
| Volumetrics (smoke, fog) | Coarse or off | Fine detail |
| Geometry and textures | Simplified, 1K textures | Full detail, 4K textures |


### Quality Key: my own list
- Engine: Eevee vs. Cycles
- Resolution
- Frame rate (FPS)
- Step (frames to skip): *can lower for previews, but set to `1` for real thing*
- Samples: 
    - Eevee: 16 is very low, 32 is low, 64 is avg, 128+ is high
    - Samples (cycles): 32-64 is low, 500-2000+ is high

## Paint Codes
- Body = Delicate White (R: 241 G: 242 B: 238 LRV: 88)
- Trim = Delicate White (R: 241 G: 242 B: 238 LRV: 88)
- Secondary Body = Delicate White (R: 241 G: 242 B: 238 LRV: 88)
- Accent = SkyDiving = (R: 198 G: 214 B: 215 LRV: 65)
- Accent = Witchcraft = (R: 71 G: 76 B: 80 LRV: 7)

## Possible Pool Furniture
- [Lounge Chairs from walmart](https://www.walmart.com/ip/Noble-House-Bexley-Cushion-Acacia-Wood-Outdoor-Chaise-Lounge-Set-of-2-Teak-Cream/752363684?utm_medium=feed&utm_source=chatgpt.com&oppcref=ea26563c-833e-4efc-90ee-cc12b980eb32&sid=fcb2efb9-9217-4e39-b26a-0f083c5f6e1e), [pics](https://imgur.com/a/Jy0QANE)
- [Dining table and chairs from walmart](https://www.walmart.com/ip/Christopher-Knight-Home-7-Piece-Wood-Outdoor-Dining-Set-69-Table-Cushioned-Armchairs-Natural-Beige/20623659045), [pics](https://imgur.com/a/CnjFDQF)

## Grill
[On Amazon](https://a.co/d/0hB9trne), [pics](https://imgur.com/a/TnoItyz)

## Appliances
- All
    - Gas range: GGS600AVFS
    - Microwave: JVM7195SKSS
    - Dishwasher: GDT670SYVFS
    - French-door refrigerator: GFE26JYMFS
- Pics: https://imgur.com/a/SOYGuSW