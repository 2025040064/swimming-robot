import bpy
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'no_deck_drill'/'完整木板_螺旋桨绕线.blend'),load_ui=True)
s=bpy.context.scene

def shift(cname,delta):
 for o in bpy.data.collections[cname].objects:
  o.location+=Vector(delta)
# Retain both hull floats as a visual base. Lift and spread other assemblies.
for o in bpy.data.collections['01 BOAT - approximate context'].objects:
 if o.name.startswith('Existing wooden deck'): o.location.z+=.045
 elif o.name.startswith('Reference timber bracket'): o.location.z+=.075
 elif o.name.startswith('Existing elevated motor plank'): o.location.z+=.110
for o in bpy.data.collections['02 CORE mounting - proposed'].objects:
 if o.name.startswith(('Enclosure mounting foot','5 mm core lift spacer')): o.location.z+=.120
 else: o.location.z+=.035
shift('03 CORE enclosure open',(0,0,.120))
shift('04 Electronics and internal route',(0,0,.240))
shift('05 External entry reserved',(0,0,.120))
shift('06 Lid exploded',(0,0,.340))
shift('07 Optical window exploded',(0,.065,.120))
shift('09 NET - removable mesh and clips',(0,.035,-.030))
shift('10 BALANCE - battery envelope',(0,-.015,.080))
shift('12 K230 screw mount - 65 x 41 mm',(0,0,.240))
for o in bpy.data.collections['11 PROPULSOR - 31.5 mm split clamps'].objects:
 # Some meshes have object origin at the world origin, so use their bounding-box center.
 ctr=sum((o.matrix_world @ Vector(v) for v in o.bound_box),Vector())/8
 o.location.x += -.045 if ctr.x<0 else .045
 o.location.y -= .025; o.location.z-=.018
for o in bpy.data.collections['13 MOTOR WIRING - provisional'].objects:
 if o.type=='CURVE': o.hide_render=True
 else: o.location.z+=.120
# Move the render floor down to accommodate the separated net.
bpy.data.objects['Background'].location.z=-.145
s.render.engine='CYCLES'; s.cycles.samples=48
s.render.resolution_x=1800; s.render.resolution_y=1800; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
bpy.ops.object.camera_add(location=(.70,.84,.88)); cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,.195))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'; cam.data.ortho_scale=.83; s.camera=cam
# Save a convenient editing viewport; keep the render camera and lights for rendering.
for ob in bpy.data.collections['08 Studio'].objects: ob.hide_set(True)
cam.hide_set(True)
for name in ('06 Lid exploded','07 Optical window exploded'):
 for ob in bpy.data.collections[name].objects: ob.hide_set(False)
for ob in bpy.data.collections['13 MOTOR WIRING - provisional'].objects:
 if ob.type=='CURVE': ob.hide_set(True)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
focus=Vector((0,0,.195))
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'; v.overlay.show_extras=False
   v.region_3d.view_location=focus; v.region_3d.view_rotation=(Vector((.70,.84,.88))-focus).to_track_quat('Z','Y'); v.region_3d.view_distance=.98; v.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'全船爆炸视图_可编辑.blend'))
