import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'no_deck_drill'/'完整木板_螺旋桨绕线.blend'),load_ui=True)
s=bpy.context.scene

def collection(name):
 c=bpy.data.collections.get(name)
 if not c: c=bpy.data.collections.new(name); s.collection.children.link(c)
 return c
active=None

def link(o):
 for c in list(o.users_collection): c.objects.unlink(o)
 collection(active).objects.link(o); return o

def mat(name,color):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=.48
 return m
tray=bpy.data.materials['Proposed mounting tray']; shell=bpy.data.materials['Core enclosure']; seal=bpy.data.materials['Seal']; metal=bpy.data.materials['Fasteners']; black=bpy.data.materials['Components']; cablemat=bpy.data.materials['K230 internal cable']; blue=bpy.data.materials['ESP32 envelope']
sensor=mat('Ultrasonic probe dark face',(.045,.075,.08)); orange=mat('Ultrasonic wires illustrative',(.9,.27,.06)); strapmat=mat('Retention strap',(0.15,.17,.18)); gasket=mat('Sliding seal illustrative',(.035,.11,.11))

def box(name,loc,dim,m,bevel=.00025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=link(bpy.context.object); o.name=name; o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
 if bevel:
  a=o.modifiers.new('Small edge rounding','BEVEL'); a.width=bevel; a.segments=2; o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o

def cyl(name,loc,r,h,m,axis='Z',verts=48):
 rot=(math.pi/2,0,0) if axis=='Y' else (0,0,0)
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=loc,rotation=rot); o=link(bpy.context.object); o.name=name; o.data.materials.append(m); return o

def subtract(o,cutter):
 bpy.context.view_layer.objects.active=o; v=o.modifiers.new('Actual clearance hole','BOOLEAN'); v.operation='DIFFERENCE'; v.solver='EXACT'; v.object=cutter
 bpy.ops.object.modifier_apply(modifier=v.name); bpy.data.objects.remove(cutter,do_unlink=True)

def line(name,pts,r,m,bezier=False):
 c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.resolution_u=20; c.bevel_depth=r; c.bevel_resolution=4
 if bezier:
  sp=c.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
  for a,co in zip(sp.bezier_points,pts): a.co=co; a.handle_left_type='AUTO'; a.handle_right_type='AUTO'
 else:
  sp=c.splines.new('POLY'); sp.points.add(len(pts)-1)
  for a,co in zip(sp.points,pts): a.co=(*co,1)
 o=bpy.data.objects.new(name,c); collection(active).objects.link(o); c.materials.append(m); return o
# Replace the cylindrical placeholder with a low rectangular box, dimension unknown.
for o in list(bpy.data.collections['10 BALANCE - battery envelope'].objects): bpy.data.objects.remove(o,do_unlink=True)
active='10 Rear light or battery box - assumed'
box('Rear box for battery and lights - placeholder',(0,-.122,.055),(.060,.075,.020),blue,.0015)
box('Rear box lid - placeholder',(0,-.122,.0655),(.061,.076,.001),shell,.0006)
# Main PCB raised on 40 mm supports, measured from top of case floor to PCB underside.
main=bpy.data.collections['04 Electronics and internal route']; rise=.0313
for o in list(main.objects):
 if o.name.startswith('Provisional M3 standoff') or o.name=='K230 to control board internal cable': bpy.data.objects.remove(o,do_unlink=True)
 elif o.name.startswith(('Main PCB','MCU board','OLED','Power module','MAIN 100','Mainboard cable plug')): o.location.z+=rise
active='14 MAINBOARD 40 mm posts'
for x in (-.0585,.0345):
 for y in (-.0515,.0415):
  p=cyl('40mm PCB post with provisional insert pocket',(x,y,.0765),.004,.040,shell)
  cutter=cyl('temporary insert pocket cutter',(x,y,.094),.0019,.005,shell)
  subtract(p,cutter)
  cyl('M3 screw schematic',(x,y,.09555),.0015,.0051,metal)
  cyl('M3 screw head schematic',(x,y,.0991),.0027,.002,metal)
# Small continuous base ties brace the tall posts, without closing the wire area.
for x in (-.0585,.0345): box('Post brace longitudinal',(x,-.005,.059),(.006,.093,.003),shell,.0004)
for y in (-.0515,.0415): box('Post brace transverse',(-.012,y,.059),(.093,.006,.003),shell,.0004)
# Reconnect K230 to raised PCB, retaining device and exact 65x41 mounting bracket.
active='04 Electronics and internal route'
line('K230 cable to raised mainboard - schematic',[(.044,.076,.095),(.055,.070,.106),(.061,.050,.110),(.050,.020,.110),(.034,.006,.105),(.027,.004,.1043)],.0014,cablemat,True)
# Existing rear box illustration and motor attachment remain on wood/foam surface.
# Two full-width loops around deck plus both floats; no foam is cut. Their bottom
# sections remain below the motor envelopes and are only illustrative tied straps.
active='15 MOTOR external strap concept'
for y in (-.088,-.160):
 line('Strap wrapping wood and floats - concept',[(-.116,y,.043),(.116,y,.043),(.116,y,-.003),(-.116,y,-.003),(-.116,y,.043)],.0012,strapmat)
for x in (-.075,.075): box('External strap to motor ring connection',(x,-.149,.0085),(.004,.026,.023),tray,.0005)
# Side wings physically contact case sides and rest on float tops; top face receives tape/straps.
active='16 CASE WINGS and net anchors'
for sign in (-1,1):
 x=.096*sign
 box('Float top adhesive wing',(x,.010,.0365),(.028,.100,.003),tray,.0004)
 box('Side wall to foam wing web',(.0845*sign,.010,.0455),(.003,.100,.019),tray,.0003)
 box('Forward sensor arm',(x,.100,.0365),(.028,.080,.003),tray,.0004)
for x in (-.069,.069):
 for y in (-.045,.085):
  line('Net rail to fixed case anchor',[(x,y,.031),(x,y,.0545)],.0016,tray)
# Three ultrasonic interface-board envelopes beneath the raised mainboard. Their
# dimensions are assumptions only; actual AJ-SR04M board and connector dimensions are unknown.
active='19 ULTRASONIC driver board envelopes'
for i,(x,y) in enumerate(((-.035,-.028),(.008,-.028),(-.035,0)),start=1):
 box('Ultrasonic driver '+str(i)+' - assumed 38x16x10',(x,y,.0645),(.038,.016,.010),blue,.0003)
 box('Driver '+str(i)+' mounting pad - conceptual',(x,y,.058),(.036,.014,.003),shell,.0003)
# Build sliding-lid guide tracks; remove the previous lid screw markers.
lidcoll=bpy.data.collections['06 Lid exploded']
for o in list(lidcoll.objects):
 if o.name.startswith('Lid screw indicator'): bpy.data.objects.remove(o,do_unlink=True)
lid=next(o for o in lidcoll.objects if o.name.startswith('Lid -'))
lid.name='SLIDING LID - opens toward bow +Y'; lid.hide_set(False)
for o in bpy.data.collections['07 Optical window exploded'].objects: o.hide_set(False)
active='17 LID SLIDE guides and seals'
for sign in (-1,1):
 box('Lid guide outer wall',(.0915*sign,.015,.139),(.003,.170,.004),tray,.0003)
 box('Lid guide lower lip',(.089*sign,.015,.1373),(.010,.170,.001),tray,.0002)
 box('Lid guide upper lip',(.089*sign,.015,.1407),(.010,.170,.001),tray,.0002)
 box('Lid sliding seal - conceptual',(.086*sign,.015,.1375),(.002,.165,.001),gasket,.0001)
box('Lid rear travel stop',(0,-.073,.139),(.174,.002,.005),tray,.0003)
# Actual housing holes and external sensor bodies. Bottom of front wall is z=.055.
active='18 ULTRASONIC holders and 3 wire routes'
frontobjs=[o for o in bpy.data.objects if o.name.startswith('Front wall')]
for x in (-.065,0,.065):
 # Drill 8mm provisional case cable entry at z=70mm; choose final size by gland.
 hit=[o for o in frontobjs if abs(o.location.x-x)<(o.dimensions.x/2-.005) and abs(o.location.z-.070)<(o.dimensions.z/2-.005)]
 if not hit: print('NO_FRONT_WALL_FOR_PORT',x); continue
 cut=cyl('temporary case port cutter',(x,.09925,.070),.004,.012,shell,'Y'); subtract(hit[0],cut)
 # Actual gland shown externally, illustrative open ring.
 ring=cyl('Sensor cable gland - representation',(x,.1015,.070),.0055,.003,seal,'Y')
 cut=cyl('temporary gland cut',(x,.1015,.070),.0025,.010,seal,'Y'); subtract(ring,cut)
for i,(x,z) in enumerate(((-.096,.069),(0,.050),(.096,.069)),start=1):
 prior=set(collection(active).objects)
 # 19mm provisional clearance for an 18.6mm body; 23.4mm flange stays outside.
 plate=box('ULTRASONIC '+str(i)+' holder with 19mm opening',(x,.139,z),(.028,.003,.028),tray,0)
 cut=cyl('temporary probe bore',(x,.139,z),.0095,.010,tray,'Y'); subtract(plate,cut)
 cyl('ULTRASONIC '+str(i)+' body 18.6mm x 20mm',(x,.128,z),.0093,.020,sensor,'Y')
 cyl('ULTRASONIC '+str(i)+' flange 23.4mm',(x,.1415,z),.0117,.002,sensor,'Y')
 cyl('ULTRASONIC '+str(i)+' face',(x,.1427,z),.0085,.0006,metal,'Y')
 if x:
  box('Side sensor post',(x,.137,.046),(.025,.006,.018),tray,.0004)
  line('Ultrasonic wire '+str(i),[((x-.007 if x>0 else x+.007),.1193,z),(x,.112,z),(.082 if x>0 else -.082,.110,.070),(.065 if x>0 else -.065,.103,.070),(.065 if x>0 else -.065,.097,.070)],.0012,orange)
 else:
  box('Center sensor support under body',(0,.120,.0385),(.020,.040,.003),tray,.0004)
  box('Center sensor support vertical attachment',(0,.103,.0465),(.020,.006,.019),tray,.0004)
  line('Ultrasonic wire '+str(i),[(0,.118,z),(0,.113,.052),(0,.108,.059),(0,.103,.070),(0,.097,.070)],.0012,orange)
 if x:
  # Left and right probes point outward by 20 degrees around their face centres.
  angle=math.radians(-20 if x>0 else 20); pivot=Vector((x,.139,z))
  transform=Matrix.Translation(pivot) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Translation(-pivot)
  for obj in set(collection(active).objects)-prior:
   if obj.type=='MESH': obj.matrix_world=transform @ obj.matrix_world
# Provisional internal routes from the three front-wall glands to the controller-board envelopes.
active='18 ULTRASONIC holders and 3 wire routes'
line('Ultrasonic internal route LEFT',[(-.065,.097,.070),(-.068,.060,.072),(-.068,-.028,.076),(-.035,-.028,.071)],.001,orange)
line('Ultrasonic internal route CENTER',[(0,.097,.070),(0,.060,.070),(-.010,.020,.075),(-.035,0,.071)],.001,orange)
line('Ultrasonic internal route RIGHT',[(.065,.097,.070),(.075,.060,.075),(.075,-.028,.078),(.008,-.028,.071)],.001,orange)
# Saved model remains fully editable and opens without studio overlays.
for o in bpy.data.collections['08 Studio'].objects: o.hide_set(True)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
focus=Vector((0,0,.065))
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'; v.overlay.show_extras=False
   v.region_3d.view_location=focus; v.region_3d.view_rotation=(Vector((.50,.65,.58))-focus).to_track_quat('Z','Y'); v.region_3d.view_distance=.65; v.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'船体核心舱_抽拉盖_超声波_合盖.blend'))
# Open version: lid moves toward bow +Y, leaving 85mm of roof access.
lid.location.y+=.085
bpy.ops.wm.save_as_mainfile(filepath=str(P/'船体核心舱_抽拉盖_超声波_开盖.blend'))
# Render three images; saved model is unaffected by render-only changes.
s.render.engine='CYCLES'; s.cycles.samples=28; s.render.resolution_x=1500; s.render.resolution_y=1125; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'
def render(name,loc,target,scale):
 bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=scale; s.camera=cam; s.render.filepath=str(P/name); bpy.ops.render.render(write_still=True)
render('02_抽拉开盖与三探头.png',(.50,.65,.65),(0,.015,.072),.51)
# Fully remove lid for a clear view of the raised PCB posts.
lid.hide_render=True
render('03_舱内主板螺柱.png',(-.32,.38,.74),(0,.005,.082),.37)
lid.hide_render=False; lid.location.y-=.085
render('01_整体合盖效果.png',(.50,.65,.54),(0,0,.055),.55)

# Reveal the boards below the raised main PCB for a separate inspection preview.
for ob in main.objects:
 if ob.name.startswith(('Main PCB','MCU board','OLED','Power module','MAIN 100','Mainboard cable plug')): ob.hide_render=True
lid.hide_render=True
render('04_主板下方超声波控制板预留.png',(-.25,.30,.72),(0,-.005,.065),.32)
