"""Bake static garage props once, rather than evaluating modifiers every frame."""
import bpy
import bmesh
from mathutils import Matrix


def batch(collection, label, budget, origin):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    parts = list(collection.objects)
    batches = {}
    offset = Matrix.Translation(origin)
    for obj in parts:
        if obj.hide_render:
            continue
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        if mesh.polygons:
            mat = obj.active_material
            if mat not in batches:
                batches[mat] = bmesh.new()
            mesh.transform(offset.inverted() @ evaluated.matrix_world)
            batches[mat].from_mesh(mesh)
        evaluated.to_mesh_clear()
    output = []
    for mat, bm in batches.items():
        name = label + ' | ' + (mat.name if mat else 'Detail')
        data = bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        if mat:
            data.materials.append(mat)
        obj = bpy.data.objects.new(name, data)
        collection.objects.link(obj)
        obj.matrix_world = offset
        output.append(obj)
    def count(o):
        return len(o.data.loop_triangles)
    total = sum(map(count, output))
    # Protect small material groups such as badges and lamp lenses.
    fixed = sum(count(o) for o in output if count(o)<1500)
    ratio = max(.28, min(1., (budget-fixed)/max(1,total-fixed)))
    for obj in output:
        if count(obj)>=1500 and ratio<1:
            obj.modifiers.new('Walkthrough reduction','DECIMATE').ratio = ratio
    bpy.context.view_layer.update()
    baked = [(o,bpy.data.meshes.new_from_object(o.evaluated_get(graph))) for o in output if o.modifiers]
    unused = set()
    for obj, data in baked:
        unused.add(obj.data)
        obj.modifiers.clear()
        obj.data = data
    for obj in parts:
        unused.add(obj.data)
    bpy.data.batch_remove(ids=parts)
    bpy.data.batch_remove(ids=[d for d in unused if d and not d.users])
    bpy.context.view_layer.update()
    print('Walkthrough',label,len(output),'objects',total,'to',sum(map(count,output)),'triangles')
