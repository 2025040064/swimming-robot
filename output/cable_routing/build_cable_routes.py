import bpy, math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'k230_mount'/'K230支架_船体装配.blend'),load_ui=True)
s=bpy.context.scene
C=bpy.data.collections.new('13 MOTOR WIRING - provisional'); s.collection.children.link(C)
def material(name,color):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=.4; return m
left=material('Left motor wire path - blue',(.04,.38,.85)); right=material('Right motor wire path - red',(.78,.07,.04)); rubber=material('Grommet and gland concept',(.035,.10,.12))
def link(o):
 for c in list(o.users_collection): c.objects.unlink(o)
 C.objects.link(o); return o

def cylinder(name,loc,r,depth,mat,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth,location=loc,rotation=rot); o=link(bpy.context.object); o.name=name; o.data.materials.append(mat); return o

def subtract(target,cutter):
 bpy.context.view_layer.objects.active=target; v=target.modifiers.new('Cable opening','BOOLEAN'); v.operation='DIFFERENCE'; v.solver='EXACT'; v.object=cutter
 bpy.ops.object.modifier_apply(modifier=v.name); bpy.data.objects.remove(cutter,do_unlink=True)

def cable(name,coords,mat):
 c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.resolution_u=1; c.bevel_depth=.00125; c.bevel_resolution=4
 sp=c.splines.new('POLY'); sp.points.add(len(coords)-1)
 for p,co in zip(sp.points,coords): p.co=(*co,1)
 o=bpy.data.objects.new(name,c); C.objects.link(o); c.materials.append(mat); return o

def annulus(name,loc,ro,ri,thick,axis,mat):
 rot=(math.pi/2,0,0) if axis=='Y' else (0,0,0)
 o=cylinder(name,loc,ro,thick,mat,rot); cut=cylinder('temporary annulus cutter',loc,ri,thick+.004,mat,rot); subtract(o,cut); return o
# Four rear holes already exist as actual 8 mm bores. Remove solid black placeholders that visually blocked them.
for o in list(bpy.data.objects):
 if o.name.startswith('Rear sealed gland placeholder'): bpy.data.objects.remove(o,do_unlink=True)
rear=next(o for o in bpy.data.objects if o.name.startswith('Enclosure rear wall'))
# Outer two are provisionally used by motors. The other two are left visibly open to show bores.
# Rings and grommets are visualization only, not manufactured watertight glands.
for x in (-.047,.047):
 annulus('Motor cable gland illustration - select real waterproof gland',(x,-.072,.086),.0055,.003,.004,'Y',rubber)
# Two actual 6 mm wooden-deck holes provide a protected route below the deck.
deck=next(o for o in bpy.data.objects if o.name.startswith('Existing wooden deck'))
for x in (-.055,.055):
 cutter=cylinder('Temporary deck drill',(x,-.085,.038),.003,.020,rubber); subtract(deck,cutter)
 annulus('Deck wire grommet illustration',(x,-.085,.0415),.0048,.003,.001,'Z',rubber)
for sign,mat,label in [(-1,left,'left'),(1,right,'right')]:
 x=.047*sign; mx=.055*sign
 # One colored tube per motor represents its pair of conductors or protective sleeve.
 # Straight segments keep the sheath on the centerline of both perforations.
 pts=[(.040*sign,-.050,.074),(x,-.061,.083),(x,-.068,.086),(x,-.073,.086),
      (.052*sign,-.079,.077),(mx,-.085,.056),(mx,-.085,.046),(mx,-.085,.032),
      (mx,-.097,.028),(mx,-.111,.023),(mx,-.1275,.021)]
 o=cable(label+' motor wiring - indicative sleeve',pts,mat)
 o['purpose']='One route for a motor cable or two-wire sleeve; no pinout implied.'
 o['shell hole diameter mm']=8.0; o['deck hole diameter mm']=6.0
# Save a clean integrated model. The K230 mounting and original objects are retained.
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'; v.overlay.show_extras=False
   focus=Vector((0,-.035,.060)); v.region_3d.view_location=focus; v.region_3d.view_rotation=(Vector((.50,-.60,.48))-focus).to_track_quat('Z','Y'); v.region_3d.view_distance=.56; v.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'主控舱_通孔与双桨走线.blend'))
# Verify centerlines hit no solid rear wall / deck, while nearby controls do hit.
for name,obj,points,direction in [
 ('REAR',rear,[(x,-.03,.086) for x in (-.047,-.018,0,.018,.047)],(0,-1,0)),
 ('DECK',deck,[(x,-.085,.06) for x in (-.055,0,.055)],(0,0,-1))]:
 inv=obj.matrix_world.inverted(); direction_local=(inv.to_3x3() @ Vector(direction)).normalized()
 print(name+'_RAY_TEST',[(tuple(round(v*1000,1) for v in p),obj.ray_cast(inv@Vector(p),direction_local)[0]) for p in points])
# Preview with cover hidden in render only, keeping complete editable model in the blend.
for n in ('06 Lid exploded','07 Optical window exploded'):
 for ob in bpy.data.collections[n].objects: ob.hide_render=True
s.render.engine='CYCLES'; s.cycles.samples=40; s.render.resolution_x=1600; s.render.resolution_y=1200; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'
def render(name,loc,target,scale):
 bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=scale; s.camera=cam; s.render.filepath=str(P/name); bpy.ops.render.render(write_still=True)
render('01_船尾线缆.png',(.36,-.55,.30),(0,-.085,.065),.37)
render('02_舱内线缆.png',(-.40,.50,.55),(0,-.015,.065),.46)
