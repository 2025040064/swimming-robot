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
camera((.32,.62,.24),(0,.025,.075),.37); render('02_核心舱单独_左右外开挂钩.png')
# Full assembly photo. Replace original multi-piece shell by the exact unibody case.
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'core_v4'/'船体核心舱_抽拉盖_超声波_合盖.blend'),load_ui=True); s=set_render()
for n in ('03 CORE enclosure open','16 CASE WINGS and net anchors','17 LID SLIDE guides and seals'):
 for o in bpy.data.collections[n].objects: o.hide_render=True
for o in bpy.data.collections['14 MAINBOARD 40 mm posts'].objects:
 if o.name.startswith(('40mm PCB post','Post brace')): o.hide_render=True
for o in bpy.data.collections['12 K230 screw mount - 65 x 41 mm'].objects:
 if o.name.startswith('Internal boss - blind'): o.hide_render=True
for o in bpy.data.collections['18 ULTRASONIC holders and 3 wire routes'].objects:
 if 'holder with 19mm opening' in o.name or o.name.startswith(('Side sensor post','Center sensor support')): o.hide_render=True
net=bpy.data.collections['09 NET - removable mesh and clips']
for o in net.objects:
 if o.name.startswith(('Open removable net hook','Rail support strap')): o.hide_render=True
 if o.name.startswith('Net upper support rail'):
  center=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
  o.location.x += .009 if center.x<0 else -.009
with bpy.data.libraries.load(str(core_path),link=False) as (src,dst): dst.objects=['CORE - one-piece body with outward net hooks']
body=dst.objects[0]; s.collection.objects.link(body); body.location=(0,.015,.096); body.rotation_euler=(0,0,0); body.scale=(1,1,1)
# Flexible ties express how the wider net's hem reaches the narrowed rails.
netmat=bpy.data.materials['Net dark teal']
for sign in (-1,1):
 for y in (-.025,.030,.085,.130):
  curve=bpy.data.curves.new('Flexible net attachment','CURVE'); curve.dimensions='3D'; curve.bevel_depth=.0005; curve.bevel_resolution=3; sp=curve.splines.new('POLY'); sp.points.add(1)
  sp.points[0].co=(.060*sign,y,.031,1); sp.points[1].co=(.069*sign,y,.031,1)
  ob=bpy.data.objects.new('Flexible net attachment',curve); s.collection.objects.link(ob); ob.data.materials.append(netmat)
camera((.50,.65,.40),(0,0,.055),.54); render('01_整船装配_左右外开挂钩.png')
