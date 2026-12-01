import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

output = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(output.parent / 'core_six_hooks' / '抽拉盖_单独.blend'))
lid = bpy.context.scene.objects[0]
assert len(bpy.context.scene.objects) == 1
assert all(abs(got - expected) < 1e-6 for got, expected in zip(lid.dimensions, (.174, .174, .0015)))
assert abs(min((lid.matrix_world @ Vector(v)).z for v in lid.bound_box)) < 1e-6
print('LID_CHECK', list(lid.dimensions))
bpy.ops.wm.open_mainfile(filepath=str(output / '核心舱_V形穿线管_支撑脚居中挂钩.blend'))
scene = bpy.context.scene
body = scene.objects[0]
assert len(scene.objects) == 1
with bpy.data.libraries.load(str(output.parent / 'core_six_hooks' / '抽拉盖_单独.blend'), link=False) as (_, dest):
    dest.objects = ['Sliding lid 174 × 174 × 1.5 mm']
lid = dest.objects[0]
scene.collection.objects.link(lid)


def tree(obj):
    graph = bpy.context.evaluated_depsgraph_get()
    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    verts = [evaluated.matrix_world @ v.co for v in mesh.vertices]
    faces = [tuple(p.vertices) for p in mesh.polygons]
    result = BVHTree.FromPolygons(verts, faces, epsilon=1e-7)
    evaluated.to_mesh_clear()
    return result


body_tree = tree(body)
for offset in (0, .020, .050, .085):
    lid.location = (0, .015 + offset, .139)
    bpy.context.view_layer.update()
    assert not body_tree.overlap(tree(lid)), offset
print('SLIDE_CHECK no intersection at 0, 20, 50 or 85 mm')
print('BODY_SIZE_MM', [round(axis * 1000, 1) for axis in body.dimensions])
