import bpy, bmesh, json, math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent; out=P/'试制STL'
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'core_v4'/'船体核心舱_抽拉盖_超声波_合盖.blend'),load_ui=True)
s=bpy.context.scene; main=[]
# Keep only the construction parts, excluding bought hardware, sealing strips,
# visualized electronics, sensors, cable, soft net and boat itself.
selections={
 '03 CORE enclosure open':('Lightweight enclosure floor','Enclosure side wall','Enclosure rear wall','Front wall'),
 '06 Lid exploded':('SLIDING LID',),
 '12 K230 screw mount - 65 x 41 mm':('K230 bracket','Internal boss - blind'),
 '14 MAINBOARD 40 mm posts':('40mm PCB post','Post brace'),
 '15 MOTOR external strap concept':('External strap to motor ring connection',),
 '16 CASE WINGS and net anchors':('Float top adhesive wing','Side wall to foam wing web','Forward sensor arm','Net rail to fixed case anchor'),
 '17 LID SLIDE guides and seals':('Lid guide outer wall','Lid guide lower lip','Lid guide upper lip','Lid rear travel stop'),
 '18 ULTRASONIC holders and 3 wire routes':('ULTRASONIC 1 holder','ULTRASONIC 2 holder','ULTRASONIC 3 holder','Side sensor post','Center sensor support'),
 '09 NET - removable mesh and clips':('Open removable net hook',),
 '11 PROPULSOR - 31.5 mm split clamps':('Clamp half ID','Clamp fastening ear','Clamp mount bridge'),
 '02 CORE mounting - proposed':('Enclosure mounting foot','5 mm core lift spacer','Light cross beam','Light longitudinal rail'),
}
keep=set()
for n,pre in selections.items():
 for ob in bpy.data.collections[n].objects:
  if ob.name.startswith(pre): keep.add(ob)
# Keep studio only hidden in the viewport to avoid visible cameras, lights and floor.
for ob in bpy.data.collections['08 Studio'].objects: keep.add(ob); ob.hide_set(True)
for ob in list(s.objects):
 if ob not in keep:
  # Children are detached first below, preserving assembly coordinates.
  pass
for ob in list(keep):
 if ob.parent:
  m=ob.matrix_world.copy(); ob.parent=None; ob.matrix_world=m
for ob in list(s.objects):
 if ob not in keep: bpy.data.objects.remove(ob,do_unlink=True)
# Model objects must be visible even if inherited hidden flags.
for ob in keep:
 if ob.name not in bpy.data.collections['08 Studio'].objects: ob.hide_set(False)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
focus=Vector((0,.01,.07))
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'; v.overlay.show_extras=False
   v.region_3d.view_location=focus; v.region_3d.view_rotation=(Vector((.5,.65,.58))-focus).to_track_quat('Z','Y'); v.region_3d.view_distance=.52; v.region_3d.view_perspective='PERSP'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'打印结构_单独查看_可编辑.blend'))
# Prototype pieces are copied and exported separately; input remains untouched.
def duplicate(obj,name):
 dg=bpy.context.evaluated_depsgraph_get(); evaluated=obj.evaluated_get(dg)
 if obj.type=='CURVE':
  # Evaluate a temporary copy with capped curve ends so it forms a closed printable solid.
  cp=obj.copy(); cp.data=obj.data.copy(); bpy.context.collection.objects.link(cp); cp.data.use_fill_caps=True; bpy.context.view_layer.update()
  ev=cp.evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh=bpy.data.meshes.new_from_object(ev); world=cp.matrix_world.copy(); bpy.data.objects.remove(cp,do_unlink=True)
 else: mesh=bpy.data.meshes.new_from_object(evaluated); world=obj.matrix_world.copy()
 o=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(o); o.matrix_world=world; return o

def stats(obj):
 bm=bmesh.new(); bm.from_mesh(obj.data)
 nonman=sum(not e.is_manifold for e in bm.edges); verts=len(bm.verts); faces=len(bm.faces)
 # Connected shells are reported independently from watertightness.
 unseen=set(bm.verts); islands=0
 while unseen:
  islands+=1; stack=[unseen.pop()]
  while stack:
   v=stack.pop()
   for edge in v.link_edges:
    n=edge.other_vert(v)
    if n in unseen: unseen.remove(n); stack.append(n)
 bm.free(); return {'vertices':verts,'faces':faces,'nonmanifold_edges':nonman,'connected_shells':islands}

def bool_union(base,other):
 bpy.context.view_layer.objects.active=base; a=base.modifiers.new('Union parts','BOOLEAN'); a.operation='UNION'; a.solver='EXACT'; a.object=other
 bpy.ops.object.modifier_apply(modifier=a.name); bpy.data.objects.remove(other,do_unlink=True)

def export(obj,filename):
 # Apply rotation/scale and move object bounds into positive millimetres.
 bpy.ops.object.select_all(action='DESELECT'); obj.hide_set(False); obj.select_set(True); bpy.context.view_layer.objects.active=obj
 bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
 bpy.context.view_layer.update(); pts=[obj.matrix_world @ Vector(c) for c in obj.bound_box]
 obj.location-=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); bpy.context.view_layer.update()
 info=stats(obj); info['dimensions_mm']=[round(v*1000,2) for v in obj.dimensions]
 if info['nonmanifold_edges']==0 and info['connected_shells']==1 and info['faces']:
  bpy.ops.wm.stl_export(filepath=str(out/filename),export_selected_objects=True,global_scale=1000.0,apply_modifiers=True); info['exported']=True
 else: info['exported']=False
 print('PART',filename,info); return info
report={}
lid=duplicate(bpy.data.objects['SLIDING LID - opens toward bow +Y'],'temp lid')
report['lid']=export(lid,'01_抽拉盖_1件_试制.stl'); bpy.data.objects.remove(lid,do_unlink=True)
k=duplicate(bpy.data.objects['K230 bracket LEFT'],'temp k230')
report['k230']=export(k,'02_K230支架_需要2件_试制.stl'); bpy.data.objects.remove(k,do_unlink=True)
h=duplicate(bpy.data.objects['Open removable net hook'],'temp hook')
report['net_hook']=export(h,'03_网钩_需要8件_试制.stl'); bpy.data.objects.remove(h,do_unlink=True)
# Side probe holder + vertical foot, united for a single printable prototype.
plate=duplicate(bpy.data.objects['ULTRASONIC 1 holder with 19mm opening'],'temp side holder')
post=duplicate(bpy.data.objects['Side sensor post'],'temp side foot')
post.location.z+=.0004; post.dimensions.z+=.0008; bpy.context.view_layer.update()
try:
 bool_union(plate,post); report['side_holder']=export(plate,'04_侧超声波支架_需要2件_试制.stl')
except Exception as e: report['side_holder']={'exported':False,'reason':str(e)}; print('SIDE_HOLDER_ERROR',str(e))
bpy.data.objects.remove(plate,do_unlink=True)
# Centre probe holder, underbody arm and attachment form a single part.
plate=duplicate(bpy.data.objects['ULTRASONIC 2 holder with 19mm opening'],'temp center holder')
try:
 for src in ('Center sensor support under body','Center sensor support vertical attachment'):
  part=duplicate(bpy.data.objects[src],'temp center union'); bool_union(plate,part)
 report['center_holder']=export(plate,'05_中间超声波支架_1件_试制.stl')
except Exception as e: report['center_holder']={'exported':False,'reason':str(e)}; print('CENTER_HOLDER_ERROR',str(e))
bpy.data.objects.remove(plate,do_unlink=True)
# Standoff is a test fit only; case integration is not supplied by this individual file.
p=duplicate(bpy.data.objects['40mm PCB post with provisional insert pocket'],'temp post')
report['post']=export(p,'06_主板40mm螺柱_需要4件_试制.stl'); bpy.data.objects.remove(p,do_unlink=True)
(P/'small_parts_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
