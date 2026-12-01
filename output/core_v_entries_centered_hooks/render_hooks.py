import bpy
from mathutils import Vector
from pathlib import Path

output = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(output / '核心舱_V形穿线管_支撑脚居中挂钩.blend'))
scene = bpy.context.scene
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get('Background')
background.inputs[0].default_value = (.43, .51, .55, 1)
background.inputs[1].default_value = .57
focus = Vector((0, .026, .067))
for position, power, size in [((.29, -.16, -.27), 11, .42), ((-.27, -.20, -.15), 10, .38),
                              ((.06, .34, .29), 12, .38)]:
    bpy.ops.object.light_add(type='AREA', location=position)
    light = bpy.context.object
    light.data.energy = power
    light.data.size = size
    light.rotation_euler = (focus - light.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(location=(.13, -.53, -.39))
camera = bpy.context.object
camera.rotation_euler = (focus - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = .390
scene.camera = camera
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1500
scene.render.resolution_y = 1120
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(output / '挂钩移到支撑脚中央_底视图.png')
bpy.ops.render.render(write_still=True)
