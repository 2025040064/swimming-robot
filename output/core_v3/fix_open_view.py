import bpy
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
source=P/'core_v3_boat_net_mount.blend'
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=True)
s=bpy.context.scene
# Hide photographic studio helpers in the modeling viewport only; retain them for rendering.
for ob in bpy.data.collections['08 Studio'].objects:
    ob.hide_set(True)
# Remove distracting active selection and keep individual model parts easy to select.
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=None
# Frame the boat on opening. Color the solid view by material, so no GPU render is required.
location=Vector((0.0, 0.0, .052))
view_rotation=(Vector((.50,.66,.61))-location).to_track_quat('Z','Y')
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active
   v.shading.type='SOLID'; v.shading.color_type='MATERIAL'
   v.overlay.show_extras=False
   v.region_3d.view_location=location
   v.region_3d.view_rotation=view_rotation
   v.region_3d.view_distance=.68
   v.region_3d.view_perspective='PERSP'
# Save clean exploded version, then move detachable objects into place and save assembly.
bpy.ops.wm.save_as_mainfile(filepath=str(P/'v3_拆解查看.blend'))
for ob in bpy.data.collections['06 Lid exploded'].objects: ob.location.x += .260
for ob in bpy.data.collections['07 Optical window exploded'].objects: ob.location.y -= .100
# Rename parts to avoid misleading directions after assembly.
for ob in bpy.data.collections['06 Lid exploded'].objects:
 if ob.name.startswith('LID - exploded'): ob.name='Lid - assembled'
for ob in bpy.data.collections['07 Optical window exploded'].objects:
 if ob.name.startswith('WINDOW - exploded'): ob.name='Window - assembled'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'v3_装配查看.blend'))
