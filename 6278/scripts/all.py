"""Run in Blender to rebuild the complete Honor scene. Does not save or render."""
from pathlib import Path
import runpy
import bpy

folder = Path(r'C:\Users\timh\Downloads\tah\3D\6278\scripts')
if globals().get('__file__'):
    local = Path(bpy.path.abspath(__file__)).resolve().parent
    if (local / 'all.py').is_file():
        folder = local

folder = folder / 'components'
scripts = [p for p in folder.glob('*.py') if p.is_file()]
# Build the actual threshold before environment measures it, even on a clean load.
order = 'honor environment neighbors pool pool_water pool_animate pool_furniture grill appliances motorcycle vespa spawn skybox cameras animate'.split()
scripts.sort(key=lambda p: order.index(p.stem) if p.stem in order else order.index('cameras'))
for i, path in enumerate(scripts, 1):
    print(f'[Honor {i}/{len(scripts)}] {path.name}', flush=True)
    runpy.run_path(str(path), run_name='__main__')
    bpy.context.view_layer.update()
print(f'Honor build complete: {len(scripts)} scripts.')
