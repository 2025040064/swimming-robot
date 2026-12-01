import bpy, math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'cable_routing'/'主控舱_通孔与双桨走线.blend'),load_ui=True)
s=bpy.context.scene
# Restore the solid original-model deck; no holes or cutters remain.
old=next(o for o in bpy.data.objects if o.name.startswith('Existing wooden deck'))
oldcoll=list(old.users_collection); material=old.data.materials[0]; bpy.data.objects.remove(old,do_unlink=True)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,-.108,.038)); deck=bpy.context.object
for c in list(deck.users_collection): c.objects.unlink(deck)
for c in oldcoll: c.objects.link(deck)
deck.name='Existing wooden deck - intact no drilling'; deck.dimensions=(.228,.120,.006); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); deck.data.materials.append(material)
b=deck.modifiers.new('Edge softening','BEVEL'); b.width=.0008; b.segments=3; deck.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
C=bpy.data.collections['13 MOTOR WIRING - provisional']
for ob in list(C.objects):
 if 'motor wiring - indicative sleeve' in ob.name or ob.name.startswith('Deck wire grommet illustration'): bpy.data.objects.remove(ob,do_unlink=True)
blue=bpy.data.materials['Left motor wire path - blue']; red=bpy.data.materials['Right motor wire path - red']
def cable(name,pts,material):
 c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=.00125; c.bevel_resolution=4; c.resolution_u=1
 sp=c.splines.new('POLY'); sp.points.add(len(pts)-1)
 for a,co in zip(sp.points,pts): a.co=(*co,1)
 o=bpy.data.objects.new(name,c); C.objects.link(o); c.materials.append(material); return o
# Lift the core 5 mm on discrete spacers to create an underside cable passage.
# This is a proposed change; it slightly raises the mass of the core.
for collection_name in ('03 CORE enclosure open','04 Electronics and internal route','05 External entry reserved','06 Lid exploded','07 Optical window exploded','12 K230 screw mount - 65 x 41 mm'):
 for ob in bpy.data.collections[collection_name].objects: ob.location.z += .005
mounts=bpy.data.collections['02 CORE mounting - proposed']
for ob in mounts.objects:
 if ob.name.startswith('Enclosure mounting foot'): ob.location.z += .005
for x in (-.070,.070):
 for y in (-.054,.085):
  bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,.0485)); spacer=bpy.context.object
  for oldcoll in list(spacer.users_collection): oldcoll.objects.unlink(spacer)
  mounts.objects.link(spacer); spacer.name='5 mm core lift spacer'; spacer.dimensions=(.016,.016,.005); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); spacer.data.materials.append(bpy.data.materials['Proposed mounting tray'])
for ob in C.objects:
 if ob.name.startswith('Motor cable gland illustration'): ob.location.z += .005
# Cable descends behind the case, passes through the gap beneath the raised box,
# rounds the FRONT edge of the wood deck and goes beneath it to the motor front.
for sign,mat,label in [(-1,blue,'LEFT'),(1,red,'RIGHT')]:
 x=.047*sign; mx=.055*sign; ox=.073*sign
 pts=[(.040*sign,-.050,.079),(x,-.061,.088),(x,-.068,.091),(x,-.073,.091),
      (x,-.075,.070),(x,-.075,.052),(x,-.067,.0505),(x,-.040,.0505),
      (x,-.040,.030),(x,-.062,.028),(ox,-.066,.028),(ox,-.116,.028),
      (.064*sign,-.119,.025),(mx,-.120,.021),(mx,-.1275,.021)]
 o=cable(label+' motor wire over front deck edge',pts,mat)
 o['note']='Approximate route and the raised core require physical clearance and balance checks.'
 o['wiring']='One colored path represents one motor wire bundle, not a single conductor.'
# Save clear viewport orientation and keep complete K230 mount.
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
for scr in bpy.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active; v.overlay.show_extras=False; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'
   focus=Vector((0,-.060,.060)); v.region_3d.view_location=focus; v.region_3d.view_rotation=(Vector((.50,-.60,.48))-focus).to_track_quat('Z','Y'); v.region_3d.view_distance=.52; v.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'完整木板_螺旋桨绕线.blend'))
# Verify intact deck via ray casts at former hole locations.
inv=deck.matrix_world.inverted(); direction=(inv.to_3x3() @ Vector((0,0,-1))).normalized()
print('DECK_INTACT_RAYS',[(x,deck.ray_cast(inv @ Vector((x,-.085,.06)),direction)[0]) for x in (-.055,0,.055)])
# Three complete images, second shows deck temporarily hidden as a cutaway.
for n in ('06 Lid exploded','07 Optical window exploded'):
 for ob in bpy.data.collections[n].objects: ob.hide_render=True
s.render.engine='CYCLES'; s.cycles.samples=36; s.render.resolution_x=1500; s.render.resolution_y=1125; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'
def render(name,loc,target,scale):
 bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=scale; s.camera=cam; s.render.filepath=str(P/name); bpy.ops.render.render(write_still=True)
render('01_木板完整_船尾.png',(.38,-.57,.32),(0,-.105,.055),.36)
deck.hide_render=True
render('02_隐藏木板看绕线.png',(-.33,-.50,.24),(0,-.115,.045),.34)
