import bpy, math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'core_v3'/'v3_装配查看.blend'),load_ui=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'; s.unit_settings.length_unit='MILLIMETERS'
C=bpy.data.collections.new('12 K230 screw mount - 65 x 41 mm'); s.collection.children.link(C)
source=bpy.data.collections['04 Electronics and internal route']
for ob in list(source.objects):
 if ob.name.startswith('K230 mounting rail - provisional'): bpy.data.objects.remove(ob,do_unlink=True)
mat=bpy.data.materials.new('Mount - bright blue'); mat.diffuse_color=(.045,.34,.56,1); mat.use_nodes=True
p=mat.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(.045,.34,.56,1); p.inputs['Roughness'].default_value=.42
fast=bpy.data.materials['Fasteners']

def link(o):
 for c in list(o.users_collection): c.objects.unlink(o)
 C.objects.link(o); return o

def box(name,co,dims,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=co); o=link(bpy.context.object); o.name=name; o.dimensions=dims; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material); return o

def cyl(name,co,r,depth,material,rot=(0,0,0),vertices=48):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=co,rotation=rot); o=link(bpy.context.object); o.name=name; o.data.materials.append(material); return o

def boolean(target,tool,operation='DIFFERENCE'):
 bpy.context.view_layer.objects.active=target
 mod=target.modifiers.new('Machined feature','BOOLEAN'); mod.operation=operation; mod.solver='EXACT'; mod.object=tool
 bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(tool,do_unlink=True)

def slot_tool(co,r,depth,axis='Y'):
 return cyl('Temporary cutter',co,r,depth,mat,rot=(math.pi/2,0,0) if axis=='Y' else (0,0,0))

# Module is only an envelope; four 3.0 mm bores represent the image's hole pattern.
# Whether the actual device permits a through-bolt must be confirmed before assembly.
module=bpy.data.objects['K230 envelope 74 x 19 x 49']
for x in (-.0325,.0325):
 for z in (.0725,.1135): boolean(module,slot_tool((x,.076,z),.0015,.030))
# Each identical bracket forms a single rail-and-foot mesh with two horizontal 3 mm
# clearance holes (41 mm vertical spacing) and one vertical 3.3 mm base hole.
parts=[]
for index,x in enumerate((-.0325,.0325)):
 rail=box('K230 bracket LEFT' if index==0 else 'K230 bracket RIGHT',(x,.065,.0875),(.008,.003,.061),mat)
 foot=box('Temporary foot',(x,.057,.057),(.012,.019,.003),mat)
 boolean(rail,foot,'UNION')
 for z in (.0725,.1135): boolean(rail,slot_tool((x,.065,z),.0015,.010))
 boolean(rail,slot_tool((x,.0535,.057),.00165,.012,'Z'))
 # use rounded-edged display only; editable mesh carries the actual bores.
 b=rail.modifiers.new('Very small edge rounding','BEVEL'); b.width=.00025; b.segments=2
 rail.modifiers.new('Weighted normals','WEIGHTED_NORMAL'); parts.append(rail)
 # M3 enclosure mount screw: 3.3 mm base clearance; blind boss not through shell.
 boss=cyl('Internal boss - blind insert concept',(x,.0535,.0535),.004,.004,mat)
 screw=cyl('M3 base screw indicative',(x,.0535,.05525),.0015,.0065,fast)
 cyl('M3 base screw head',(x,.0535,.059),.0027,.001,fast)
 # M2.5 screws are indicative because the module hole is 3.0 mm, not confirmed threaded.
 for z in (.0725,.1135):
  cyl('M2.5 through screw illustrative',(x,.07325,z),.00125,.0245,fast,(math.pi/2,0,0))
  cyl('M2.5 front screw head illustrative',(x,.0865,z),.0025,.002,fast,(math.pi/2,0,0))
  cyl('M2.5 rear nut illustrative',(x,.06225,z),.0025,.0025,fast,(math.pi/2,0,0),vertices=6)
# Metadata useful when selecting the part.
for ob in parts:
 ob['K230 pattern mm']='65 horizontal x 41 vertical'; ob['K230 bracket clearance diameter mm']=3.0
 ob['base clearance diameter mm']=3.3; ob['note']='Through-holes and body geometry are assumptions to check on the actual K230.'
# Save an unambiguous in-boat open view, preserving the user's previous versions.
for ob in bpy.data.collections['06 Lid exploded'].objects: ob.hide_set(True)
for ob in bpy.data.collections['07 Optical window exploded'].objects: ob.hide_set(True)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'; v.overlay.show_extras=False
   v.region_3d.view_location=(0,.020,.070); v.region_3d.view_rotation=(Vector((.50,.66,.61))-Vector((0,.020,.070))).to_track_quat('Z','Y'); v.region_3d.view_distance=.54; v.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'K230支架_船体装配.blend'))
# Export one of two identical bracket parts in millimetres. Validate manifold first.
part=parts[0]; nonman=[]
import bmesh
bm=bmesh.new(); bm.from_mesh(part.data); nonman=[e for e in bm.edges if not e.is_manifold]; print('BRACKET_NONMANIFOLD_EDGES',len(nonman)); bm.free()
if not nonman:
 bpy.ops.object.select_all(action='DESELECT'); part.hide_set(False); part.select_set(True); bpy.context.view_layer.objects.active=part
 # Native STL standard carries coordinates without units. Scale meters to millimeters.
 try:
  bpy.ops.wm.stl_export(filepath=str(P/'K230支架_单件_毫米.stl'),export_selected_objects=True,global_scale=1000.0,apply_modifiers=True)
  print('STL_EXPORTED')
 except Exception as e: print('STL_EXPORT_ERROR',e)
else: print('STL_NOT_EXPORTED')
# Stand-alone viewport: hide boat and other accessories without changing render visibility.
keep={module.name,'K230 lens approximate','K230 lens glass'}|{o.name for o in C.objects}
for ob in s.objects:
 if ob.name not in keep: ob.hide_set(True)
 else: ob.hide_set(False)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
focus=Vector((0,.070,.086))
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active; v.region_3d.view_location=focus; v.region_3d.view_rotation=(Vector((.18,-.22,.19))-focus).to_track_quat('Z','Y'); v.region_3d.view_distance=.25; v.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'K230支架_单独查看.blend'))
# Render isolated unit from its back, showing bracket holes and fixing hardware.
# hide_set is viewport-only; explicitly control render visibility and restore before exit.
for o in s.objects:
 if o.type not in {'CAMERA','LIGHT'}: o.hide_render=(o.name not in keep and o.name!='Background')
# Render-only camera, placed without modifying either saved model.
bpy.ops.object.camera_add(location=(.20,-.23,.18)); camera=bpy.context.object
camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.type='ORTHO'; camera.data.ortho_scale=.15; s.camera=camera
s.render.engine='CYCLES'; s.cycles.samples=32; s.render.resolution_x=1400; s.render.resolution_y=1000; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.filepath=str(P/'K230支架_背面.png')
bpy.ops.render.render(write_still=True)
