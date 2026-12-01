import bpy
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'no_deck_drill'/'完整木板_螺旋桨绕线.blend'),load_ui=True)
for name in ('06 Lid exploded','07 Optical window exploded'):
 for o in bpy.data.collections[name].objects: o.hide_set(False)
for o in bpy.data.collections['08 Studio'].objects: o.hide_set(True)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
focus=Vector((0,0,.055))
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'; v.overlay.show_extras=False
   v.region_3d.view_location=focus; v.region_3d.view_rotation=(Vector((.5,.64,.51))-focus).to_track_quat('Z','Y'); v.region_3d.view_distance=.68; v.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'全船_舱盖盖合.blend'))
print('LID_CLOSED',[(o.name,tuple(round(k,3) for k in o.location)) for o in bpy.data.collections['06 Lid exploded'].objects if o.name.startswith('Lid -')])
