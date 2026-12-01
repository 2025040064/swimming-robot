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
bpy.ops.wm.open_mainfile(filepath=str(output / '核心舱_20mm螺柱_六个上仰挂钩.blend'))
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
bpy.data.objects.remove(lid, do_unlink=True)
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get('Background')
background.inputs[0].default_value = (.55, .61, .67, 1)
background.inputs[1].default_value = .62


def light(position, power, size):
    bpy.ops.object.light_add(type='AREA', location=position)
    obj = bpy.context.object
    obj.data.energy = power
    obj.data.shape = 'DISK'
    obj.data.size = size
    obj.rotation_euler = (Vector((0, .025, .06)) - obj.location).to_track_quat('-Z', 'Y').to_euler()


light((.35, .1, -.24), 12, .50)
light((-.35, .3, .25), 18, .40)
light((.06, -.45, .22), 10, .36)
bpy.ops.object.camera_add(location=(.40, .58, -.11))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, .035, .08)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = .435
scene.camera = camera
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1500
scene.render.resolution_y = 1050
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(output / '核心舱_六个上仰挂钩预览.png')
bpy.ops.render.render(write_still=True)
