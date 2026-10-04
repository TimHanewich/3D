## Rules For Performance

## Performance Best Practices

### Blender Side
- Use simple flat-color materials, with no Principled BSDF details beyond base color (**this is very important and brings massive performance gains!**)

Untested:
- Join objects that share the same material
- Keep polygon counts low
- Export as a `.glb` with Draco compression on

### ThreeJS Side