## Rules For Performance

## Performance Best Practices

### Blender Side
- Use simple flat-color materials, with no Principled BSDF details beyond base color (**this is very important and brings massive performance gains!**)

Untested:
- Join objects that share the same material
- Keep polygon counts low
- Export as a `.glb` with Draco compression on

### ThreeJS Side
- Load objects as `MeshLambertMaterial`. There are three levels (see explanation [here](https://i.imgur.com/blAasLm.png)):
    - `MeshStandardMaterial`: Best lighting, "fancy" material, but most costly.
    - `MeshLambertMaterial`: Simple lighting
    - `MeshBasicMaterial`: No lighting, but most performative. But no contrast as all pixels are the same color.

## Misc. Tips
- To run local server via python: `python -m http.server 8000 --directory "C:\Users\timh\Downloads\tah\3D\docs"`, which will then be available at `http://localhost:8000`