import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
def box(n,loc,dim):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return o

def cut(a,b):
 bpy.context.view_layer.objects.active=a; m=a.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.solver='EXACT'; m.object=b; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(b,do_unlink=True)
frame=box('PCB mounting test template',(0,0,.001),(.100,.100,.002))
cut(frame,box('inside',(0,0,.001),(.084,.084,.006)))
for x in (-.0465,.0465):
 for y in (-.0465,.0465):
  bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.00165,depth=.006,location=(x,y,.001)); cut(frame,bpy.context.object)
bm=bmesh.new(); bm.from_mesh(frame.data); bad=sum(not e.is_manifold for e in bm.edges); faces=len(bm.faces); bm.free()
print('TEST TEMPLATE',bad,faces)
if bad==0 and faces:
 frame.location.x+=.05; frame.location.y+=.05
 bpy.ops.object.select_all(action='DESELECT'); frame.select_set(True); bpy.context.view_layer.objects.active=frame
 bpy.ops.wm.stl_export(filepath=str(P/'试制STL'/'可选单独试配'/'00_主板93mm孔距核对框_先试配.stl'),export_selected_objects=True,global_scale=1000,apply_modifiers=True)
