import bpy, math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene; s.unit_settings.system='METRIC'; s.unit_settings.length_unit='MILLIMETERS'

def mat(n,c,metal=0,rough=.48):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
 return m
foam=mat('Reference foam',(.76,.80,.77)); wood=mat('Reference wood',(.48,.30,.16)); shell=mat('Core enclosure',(.66,.75,.76)); seal=mat('Seal',(.025,.045,.05)); pcb=mat('Control PCB',(.03,.31,.18)); chip=mat('Components',(.025,.04,.05)); vision=mat('K230',(.9,.39,.09)); metal=mat('Fasteners',(.45,.52,.53),.7); win=mat('Clear window representation',(.19,.46,.52),.05,.2); wire=mat('K230 internal cable',(.98,.64,.02)); red=mat('Wire connector',(.75,.10,.05)); blue=mat('ESP32 envelope',(.03,.18,.32)); support=mat('Proposed mounting tray',(.16,.32,.36)); floor=mat('Studio background',(.79,.83,.81)); white=mat('Text',(.92,.94,.88))

def coll(n):
 c=bpy.data.collections.get(n)
 if not c: c=bpy.data.collections.new(n); s.collection.children.link(c)
 return c
active=None

def move(o):
 if active:
  for c in list(o.users_collection): c.objects.unlink(o)
  coll(active).objects.link(o)
 return o

def box(n,loc,dim,m,b=.0008):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=move(bpy.context.object); o.name=n; o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
 if b:
  v=o.modifiers.new('Rounded edges','BEVEL'); v.width=b; v.segments=3; o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o

def cylinder(n,loc,r,h,m,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=h,location=loc,rotation=rot); o=move(bpy.context.object); o.name=n; o.data.materials.append(m); return o

def cable(n,pts,r,m):
 c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.resolution_u=24; c.bevel_depth=r; c.bevel_resolution=4; z=c.splines.new('BEZIER'); z.bezier_points.add(len(pts)-1)
 for p,co in zip(z.bezier_points,pts): p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,c); coll(active).objects.link(o); o.data.materials.append(m); return o

def label(n,loc,size):
 c=bpy.data.curves.new(n,'FONT'); c.body=n; c.size=size; c.extrude=.00005
 o=bpy.data.objects.new(n,c); coll(active).objects.link(o); o.location=loc; o.data.materials.append(white)
 return o

def pontoon(x):
 vs=[]
 for z in (0,.035):
  vs += [(x-.018,-.18,z),(x+.018,-.18,z),(x+.018,.15,z),(x+.009,.18,z),(x-.009,.18,z),(x-.018,.15,z)]
 fs=[(0,5,4,3,2,1),(6,7,8,9,10,11)]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
 me=bpy.data.meshes.new('foam shape'); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new('Reference float 360 mm',me); coll(active).objects.link(o); o.data.materials.append(foam)
 v=o.modifiers.new('Rounded','BEVEL'); v.width=.002; v.segments=3; o.modifiers.new('Normals','WEIGHTED_NORMAL')

def tri_support(x):
 # Simplified triangular web under the transverse fan mounting plank.
 v=[(x-.004,-.154,.041),(x-.004,-.095,.041),(x-.004,-.125,.097),(x+.004,-.154,.041),(x+.004,-.095,.041),(x+.004,-.125,.097)]
 f=[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]; me=bpy.data.meshes.new('triangle'); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('Reference timber bracket',me); coll(active).objects.link(o); o.data.materials.append(wood)
active='01 BOAT - approximate context'
for x in (-.096,.096): pontoon(x)
box('Existing wooden deck - estimate',(0,-.108,.038),(.228,.120,.006),wood)
for x in (-.057,.057): tri_support(x)
box('Existing elevated motor plank - estimate',(0,-.125,.100),(.225,.040,.006),wood)
active='02 CORE mounting - proposed'
# Additional tray bridges floats; exact fasteners not specified.
box('Proposed cross-float mounting tray',(0,.016,.0375),(.228,.173,.005),support,.001)
# Low feet separate the shell from the tray.
for x in (-.07,.07):
 for y in (-.054,.085): box('Enclosure mounting foot - concept',(x,y,.042),(.016,.016,.004),shell,.0005)
# centre y .015; 170 x 170 x 82, bottom z .044, 4 mm walls
C=.015; z0=.044; ztop=.126
active='03 CORE enclosure open'
box('Enclosure floor 170x170',(0,C,z0+.002),(.170,.170,.004),shell)
for x in (-.083,.083): box('Enclosure side wall',(x,C,(z0+ztop)/2),(.004,.170,.078),shell)
rear=box('Enclosure rear wall - provisional cable entry holes',(0,C-.083,(z0+ztop)/2),(.162,.004,.078),shell)
for x in (-.047,-.018,.018,.047):
 cutter=cylinder('temporary cable-entry cutter',(x,C-.083,.080),.004,.014,chip,(math.pi/2,0,0))
 bpy.context.view_layer.objects.active=rear; mod=rear.modifiers.new('Provisional 8 mm cable-entry bore','BOOLEAN'); mod.object=cutter
 bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(cutter,do_unlink=True)
# front wall uses perimeter pieces around a real 40x40 aperture for the optical window
front=C+.083
for x in (-.0525,.0525): box('Front wall beside optical aperture',(x,front,.085),(.057,.004,.078),shell)
for z,h in ((.062,.032),(.121,.006)): box('Front wall above or below optical aperture',(0,front,z),(.048,.004,h),shell)
# gasket around upper edge
for x in (-.081,.081): box('Lid gasket long',(x,C,.125),(.003,.164,.002),seal,.0002)
for y in (C-.081,C+.081): box('Lid gasket short',(0,y,.125),(.159,.003,.002),seal,.0002)
# Main board and M3 holes. Exact hole spacing unknown.
active='04 Electronics and internal route'
BX=-.012; BY=C-.020; ZB=.055
for x in (BX-.0465,BX+.0465):
 for y in (BY-.0465,BY+.0465): cylinder('Provisional M3 standoff',(x,y,.051),.003,.006,metal)
board=box('Main PCB 100 x 100 mm 3.3mm holes',(BX,BY,ZB),(.1,.1,.0016),pcb,.0001)
for x in (BX-.0465,BX+.0465):
 for y in (BY-.0465,BY+.0465):
  cutter=cylinder('cut tool',(x,y,ZB),.00165,.01,chip)
  bpy.context.view_layer.objects.active=board; v=board.modifiers.new('M3 clearance 3.3mm','BOOLEAN'); v.object=cutter; bpy.ops.object.modifier_apply(modifier=v.name); bpy.data.objects.remove(cutter,do_unlink=True)
box('MCU board - approximate',(BX-.022,BY+.012,.060),(.055,.025,.008),blue,.0005)
box('OLED - approximate',(BX+.027,BY-.018,.060),(.025,.025,.008),chip,.0005)
box('Power module - approximate',(BX+.030,BY+.032,.061),(.018,.018,.010),metal,.0005)
box('ESP32 envelope assumed 25x50',(.059,BY-.014,.059),(.025,.050,.008),blue,.0004)
label('MAIN 100 x 100',(BX-.045,BY-.038,.056),.006)
# K230 body exact bounding dimensions; camera side toward bow (+Y); port locations schematic.
ky=C+.061; kz=.087
box('K230 envelope 74 x 19 x 49',(0,ky,kz),(.074,.019,.049),vision,.0006)
for x in (-.0325,.0325): box('K230 mounting rail - provisional',(x,ky-.011,.084),(.005,.004,.052),metal,.0004)
cylinder('K230 lens approximate',(0,ky+.0105,kz+.011),.004,.003,chip,(math.pi/2,0,0))
cylinder('K230 lens glass',(0,ky+.0123,kz+.011),.0025,.001,win,(math.pi/2,0,0))
# Cable fully inside common enclosure. Rendering illustrates only path, not actual connectors/pinout.
box('K230 cable plug schematic',(.040,ky,.084),(.008,.011,.009),red,.0003)
cable('K230 to control board internal cable',[(.044,ky,.084),(.057,ky-.004,.083),(.061,ky-.023,.080),(.057,C+.020,.078),(.047,C+.001,.073),(.034,C-.005,.065),(.027,C-.011,.063)],.0014,wire)
box('Mainboard cable plug schematic',(.027,C-.011,.062),(.008,.008,.005),red,.0003)
# External cable entry reserved at rear; actual drill/gland sizes depend on chosen part.
active='05 External entry reserved'
for x in (-.047,-.018,.018,.047):
 cylinder('Rear sealed gland placeholder',(x,C-.086,.080),.005,.006,seal,(math.pi/2,0,0))
# exploded lid and glazing. position groups allow reassembly after moving offsets listed in README.
active='06 Lid exploded'
lid=[]
lid.append(box('LID - exploded move X +260 mm',(-.260,C,.128),(.174,.174,.004),shell,.0015))
for x in (-.337,-.260,-.183):
 for y in (C-.077,C+.077): lid.append(cylinder('Lid screw indicator',(x,y,.131),.0025,.002,metal))
# window placed exploded +100mm along +Y, for visibility; pane and frame represent window assembly.
active='07 Optical window exploded'
window=[]
window.append(box('WINDOW - exploded move Y -100 mm',(0,front+.103,.098),(.047,.003,.047),win,.0004))
for x in (-.024,.024): window.append(box('Optical gasket vertical',(x,front+.100,.098),(.003,.002,.051),seal,.0003))
for z in (.074,.122): window.append(box('Optical gasket horizontal',(0,front+.100,z),(.045,.002,.003),seal,.0003))
# Raise the proposed tray and core above the existing 6 mm wooden deck;
# add supports spanning from the foam floats up to the tray underside.
for name in ('02 CORE mounting - proposed','03 CORE enclosure open','04 Electronics and internal route','05 External entry reserved','06 Lid exploded','07 Optical window exploded'):
 for ob in coll(name).objects: ob.location.z += .006
active='02 CORE mounting - proposed'
for x in (-.096,.096): box('Tray support spacer on foam float',(x,.027,.038),(.028,.150,.006),support,.0003)
# backdrop, lighting and cameras
active='08 Studio'
box('Background',(0,0,-.008),(2,2,.01),floor,0)
s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.76,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.7
for loc,power,size in [((-.35,.3,.65),8,.55),((.45,-.25,.5),5,.45)]:
 bpy.ops.object.light_add(type='AREA',location=loc); o=move(bpy.context.object); o.data.energy=power; o.data.shape='DISK'; o.data.size=size; o.rotation_euler=(Vector((0,0,.04))-o.location).to_track_quat('-Z','Y').to_euler()
def camera(n,loc,target,scale):
 bpy.ops.object.camera_add(location=loc); o=move(bpy.context.object); o.name=n; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler(); o.data.type='ORTHO'; o.data.ortho_scale=scale; return o
cam1=camera('Camera assembly',(.50,.66,.61),(-.01,0,.05),.56)
cam2=camera('Camera interior exploded',(-.48,.56,.65),(-.065,.02,.065),.55)
s.render.engine='CYCLES'; s.cycles.samples=48; s.render.resolution_x=1600; s.render.resolution_y=1200; s.render.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='PNG'
# Save the editable exploded arrangement with the boat visible.
s.camera=cam2
for sc in bpy.data.screens:
 for a in sc.areas:
  if a.type=='VIEW_3D': a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'core_v2_on_boat.blend'))
s.render.filepath=str(P/'02_core_exploded.png'); bpy.ops.render.render(write_still=True)
# Closed-configuration preview only; saved file remains exploded.
for o in lid: o.location.x += .260
for o in window: o.location.y -= .100
s.camera=cam1; s.render.filepath=str(P/'01_boat_placement.png'); bpy.ops.render.render(write_still=True)
