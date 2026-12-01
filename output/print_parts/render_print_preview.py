import bpy
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'核心舱一体试制件_可编辑.blend'),load_ui=True)
s=bpy.context.scene; s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.76,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.7
for loc,power,size in [((-.3,.3,.65),8,.55),((.45,-.25,.5),5,.45)]:
 bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=power; o.data.shape='DISK'; o.data.size=size; o.rotation_euler=(Vector((0,0,.07))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,.025)); plane=bpy.context.object; mat=bpy.data.materials.new('Backdrop'); mat.diffuse_color=(.78,.83,.81,1); plane.data.materials.append(mat)
bpy.ops.object.camera_add(location=(.42,.52,.47)); cam=bpy.context.object; cam.rotation_euler=(Vector((0,.025,.075))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=.37; s.camera=cam
s.render.engine='CYCLES'; s.cycles.samples=36; s.render.resolution_x=1500; s.render.resolution_y=1125; s.render.resolution_percentage=100; s.render.filepath=str(P/'核心舱试制件预览.png'); bpy.ops.render.render(write_still=True)
