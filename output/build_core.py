import bpy, math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != 'Collection': bpy.data.collections.remove(c)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.length_unit='MILLIMETERS'

def material(name,color,metal=0,rough=.45):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    return m
blue=material('Hull - marine blue',(.035,.17,.30),.2); deckmat=material('Deck - light blue',(.18,.42,.55),.15)
white=material('Enclosure - warm grey',(.76,.81,.79)); lidmat=material('Lid - pale grey',(.64,.75,.76)); gasket=material('Gasket - dark rubber',(.025,.045,.047)); green=material('Main PCB',(.035,.31,.19)); black=material('Electronics',(.025,.045,.05)); chipblue=material('MCU PCB',(.025,.12,.30)); copper=material('Metal',(.53,.59,.57),.65); orange=material('K230 vision module',(.95,.43,.10)); glass=material('Optical window (illustrative)',(.11,.32,.37),.1,.18); accent=material('ESP32 reserved',(.18,.37,.29)); floor=material('Backdrop',(.84,.88,.86))

def box(n,loc,dim,mat,bevel=.001):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new('Edge softening','BEVEL'); mod.width=bevel; mod.segments=3
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

def cyl(n,loc,r,depth,mat,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=depth,location=loc,rotation=rot); o=bpy.context.object; o.name=n; o.data.materials.append(mat); o.modifiers.new('Soft edges','BEVEL').width=.0005; o.modifiers[-1].segments=2; o.modifiers.new('Normals','WEIGHTED_NORMAL'); return o

def pontoon(x):
    # 360 mm long, 35 mm wide and 35 mm tall; tapered bow, all other hull dimensions provisional.
    verts=[]
    for z in (0,.035):
        verts += [(x-.0175,-.18,z),(x+.0175,-.18,z),(x+.0175,.145,z),(x+.009,.18,z),(x-.009,.18,z),(x-.0175,.145,z)]
    faces=[(0,5,4,3,2,1),(6,7,8,9,10,11)] + [(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
    me=bpy.data.meshes.new('Pontoon geometry'); me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new('Reference pontoon',me); bpy.context.collection.objects.link(o); o.data.materials.append(blue)
    mod=o.modifiers.new('Rounded edges','BEVEL'); mod.width=.002; mod.segments=3; o.modifiers.new('Normals','WEIGHTED_NORMAL')
for x in (-.095,.095): pontoon(x)
box('Reference rear deck',(0,-.07,.0375),(.225,.18,.005),deckmat,.002)
# Electronics enclosure: separate walls so the inner cavity is visible and editable.
cx,cy=0,-.068
box('Core enclosure bottom',(cx,cy,.042),(.15,.155,.004),white)
for x in (-.073,.073): box('Core enclosure side wall',(x,cy,.069),(.004,.155,.05),white)
for y in (cy-.0755,cy+.0755): box('Core enclosure end wall',(0,y,.069),(.142,.004,.05),white)
# Board on four provisional standoffs.
for x in (-.0585,.0345):
 for y in (cy-.0465,cy+.0465): cyl('Mainboard provisional standoff',(x,y,.047),.003,.006,copper)
board=box('Mainboard 100 x 100 mm',(-.012,cy,.051),(.100,.100,.0016),green,.0005)
# 3.3 mm clearance holes. 93 mm centre spacing is only a placeholder.
for x in (-.0585,.0345):
 for y in (cy-.0465,cy+.0465):
  cutter=cyl('Temporary 3.3mm cutter',(x,y,.051),.00165,.008,black)
  bpy.context.view_layer.objects.active=board
  mod=board.modifiers.new('M3 clearance diameter 3.3 mm','BOOLEAN'); mod.object=cutter
  bpy.ops.object.modifier_apply(modifier=mod.name)
  bpy.data.objects.remove(cutter,do_unlink=True)

box('STM32 board simplified',(-.032,cy+.008,.055),(.057,.025,.004),chipblue,.0006)
box('STM32 processor',(-.032,cy+.008,.058),(.012,.012,.002),black,.0002)
box('OLED screen simplified',(.013,cy-.022,.056),(.025,.026,.007),black,.0005)
box('Power converter simplified',(.027,cy+.031,.056),(.019,.018,.008),copper,.0005)
box('Switch simplified',(.025,cy-.043,.057),(.014,.012,.01),black,.0005)
box('ESP32 reserved envelope - assumed 25 x 50 mm',(.055,cy,.054),(.025,.050,.006),accent,.0005)
box('ESP32 radio shield illustrative',(.055,cy+.006,.058),(.014,.017,.003),copper,.0003)
# Gasket is shown fitted to open rim, lid exploded aside.
for x in (-.071,.071): box('Gasket side',(x,cy,.095),(.003,.149,.002),gasket,.0003)
for y in (cy-.073,cy+.073): box('Gasket end',(0,y,.095),(.139,.003,.002),gasket,.0003)
# Exploded lid placed beside boat for visual inspection.
box('REMOVABLE LID - exploded display',(-.23,-.068,.078),(.154,.159,.004),lidmat,.002)
for x in (-.298,-.162):
 for y in (cy-.068,cy+.068): cyl('Lid fastener indication',(x,y,.081),.0025,.002,copper)
# Cable-gland placeholders: geometry is visual only, no wall bore is asserted.
for x in (-.038,0,.038):
 cyl('Cable gland placeholder',(x,cy-.079,.066),.006,.006,gasket,(math.pi/2,0,0))
 cyl('Cable gland nut',(x,cy-.083,.066),.004,.004,copper,(math.pi/2,0,0))
# K230 in its own proposed raised housing; orange solid is 74 x 19 x 49 mm (X,Y,Z).
box('Vision pod support',(0,.038,.050),(.085,.037,.025),white,.002)
box('K230 pod rear wall',(0,.028,.080),(.086,.003,.061),white,.001)
for x in (-.0415,.0415): box('K230 pod side wall',(x,.041,.080),(.003,.026,.061),white,.0005)
for z in (.0505,.1095): box('K230 pod top and bottom',(0,.041,z),(.080,.026,.003),white,.0005)
box('K230 envelope 74 x 19 x 49 mm',(0,.040,.080),(.074,.019,.049),orange,.001)
# Lens on forward face, centered horizontally and high as in reference.
cyl('K230 lens simplified',(0,.051,.092),.0045,.004,black,(math.pi/2,0,0))
cyl('K230 lens glass',(0,.054,.092),.0025,.001,glass,(math.pi/2,0,0))
# Exploded cover shown off to starboard for visibility; sealed glazing and perimeter conceptual.
box('Vision pod front cover - exploded',(.135,.044,.080),(.086,.003,.061),lidmat,.001)
box('Vision window placeholder - exploded',(.135,.046,.092),(.017,.001,.017),glass,.001)
# Subtle textual labels on deck plane.
def label(body, loc, size, mat):
    cu=bpy.data.curves.new(body,'FONT'); cu.body=body; cu.size=size; cu.extrude=.00005; ob=bpy.data.objects.new(body,cu); bpy.context.collection.objects.link(ob); ob.location=loc; ob.data.materials.append(mat)
label('MAINBOARD 100 x 100',(-.057,cy-.036,.053),.006,white)
label('ESP32',(.045,cy-.017,.059),.005,white)
label('BOW  /  +Y',(-.036,.144,.038),.007,white)
label('LID - EXPLODED',(-.275,-.075,.081),.009,black)
# ground
box('Studio background',(0,0,-.009),(2,2,.01),floor,0)
world=scene.world; world.color=(.8,.8,.8)
world.use_nodes=True; world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.76,.74,1); world.node_tree.nodes['Background'].inputs[1].default_value=.7

def area(loc,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=power; o.data.shape='DISK'; o.data.size=size; o.rotation_euler=(Vector((0,-.02,.03))-o.location).to_track_quat('-Z','Y').to_euler()
area((-.3,.2,.65),8,.55); area((.45,-.25,.5),5,.45)
bpy.ops.object.camera_add(location=(.48,.62,.62)); cam=bpy.context.object; cam.rotation_euler=(Vector((-.045,-.015,.035))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=.62; scene.camera=cam
scene.render.engine='CYCLES'; scene.cycles.samples=48
scene.render.resolution_x=1600; scene.render.resolution_y=1200; scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='PNG'; scene.render.filepath=str(P/'core_preview.png')
# Save camera-facing viewport, with a useful selected object.
bpy.ops.object.select_all(action='DESELECT'); main=bpy.data.objects['Mainboard 100 x 100 mm']; main.select_set(True); bpy.context.view_layer.objects.active=main
for a in bpy.data.screens:
 for ar in a.areas:
  if ar.type=='VIEW_3D':
   ar.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'rubbish_ship_core.blend'))
bpy.ops.render.render(write_still=True)
