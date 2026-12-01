import bpy
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'no_deck_drill'/'完整木板_螺旋桨绕线.blend'),load_ui=True)
s=bpy.context.scene
# Use a separate temporary camera; do not modify the user's editable model.
s.render.engine='CYCLES'; s.cycles.samples=48
s.render.resolution_x=1800; s.render.resolution_y=1350; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
def render(name,location,target,scale):
 bpy.ops.object.camera_add(location=location); c=bpy.context.object
 c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler(); c.data.type='ORTHO'; c.data.ortho_scale=scale; s.camera=c
 s.render.filepath=str(P/name); bpy.ops.render.render(write_still=True)
render('全船整体展示_船头.png',(.50,.64,.51),(0,0,.045),.54)
render('全船整体展示_船尾.png',(.48,-.62,.43),(0,0,.045),.54)
