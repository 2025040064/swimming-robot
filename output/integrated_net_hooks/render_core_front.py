import bpy
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
core_path=P/'核心舱_左右外开一体网钩.blend'
def set_render():
 s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=40; s.render.resolution_x=1600; s.render.resolution_y=1200; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; return s

def camera(loc,target,scale):
 bpy.ops.object.camera_add(location=loc); c=bpy.context.object; c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler(); c.data.type='ORTHO'; c.data.ortho_scale=scale; bpy.context.scene.camera=c

def render(filename):
 s=bpy.context.scene; s.render.filepath=str(P/filename); bpy.ops.render.render(write_still=True)
# Standalone core photograph. The separate lid is hidden only for this image.
bpy.ops.wm.open_mainfile(filepath=str(core_path),load_ui=True); s=set_render(); bpy.data.objects['Sliding lid - separate part'].hide_render=True
s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.76,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.7
for loc,power,size in [((-.3,.3,.65),8,.55),((.45,-.25,.5),5,.45)]:
 bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=power; o.data.shape='DISK'; o.data.size=size; o.rotation_euler=(Vector((0,.02,.07))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,.018)); bg=bpy.context.object; m=bpy.data.materials.new('Background'); m.diffuse_color=(.78,.83,.81,1); bg.data.materials.append(m)
camera((0,.68,.24),(0,.025,.070),.34); render('02_核心舱单独_左右外开挂钩.png')
