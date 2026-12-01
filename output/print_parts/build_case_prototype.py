import bpy,bmesh,json,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent; out=P/'试制STL'
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'core_v4'/'船体核心舱_抽拉盖_超声波_合盖.blend'),load_ui=True)
s=bpy.context.scene; work=bpy.data.collections.new('PRINT PROTOTYPE BUILD'); s.collection.children.link(work)
material=bpy.data.materials['Core enclosure']
def link(o):
 for c in list(o.users_collection): c.objects.unlink(o)
 work.objects.link(o); return o

def box(n,p,d):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=link(bpy.context.object); o.name=n; o.dimensions=d; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material); return o

def cyl(n,p,r,h,axis='Z',verts=48):
 rot=(math.pi/2,0,0) if axis=='Y' else (0,0,0)
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=p,rotation=rot); return link(bpy.context.object)

def boolean(target,other,op):
 bpy.context.view_layer.objects.active=target; m=target.modifiers.new('Prototype '+op,'BOOLEAN'); m.operation=op; m.solver='EXACT'; m.object=other
 bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(other,do_unlink=True)

def union(o): boolean(body,o,'UNION')
def cut(o): boolean(body,o,'DIFFERENCE')
def src_copy(n):
 orig=bpy.data.objects[n]; ev=orig.evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh=bpy.data.meshes.new_from_object(ev)
 obj=bpy.data.objects.new('PROTOTYPE '+n,mesh); work.objects.link(obj); obj.matrix_world=orig.matrix_world.copy(); return obj
# Monolithic shell: 1.5 mm wall and floor, openings reproduced from assembly.
body=box('一体式核心舱_试制',(0,.015,.096),(.170,.170,.082))
cut(box('interior',(0,.015,.1015),(.167,.167,.090)))
cut(box('optical aperture',(0,.09925,.108),(.048,.010,.038)))
for x in (-.047,-.018,.018,.047): cut(cyl('rear entry',(x,-.06925,.091),.004,.012,'Y'))
for x in (-.065,0,.065): cut(cyl('sensor wire entry',(x,.09925,.070),.004,.012,'Y'))
# Four tall PCB standoffs and bracing: deliberately overlap floor/posts slightly.
for x in (-.0585,.0345):
 for y in (-.0515,.0415): union(cyl('PCB standoff',(x,y,.0763),.004,.0406))
for x in (-.0585,.0345): union(box('brace long',(x,-.005,.059),(.006,.093,.003)))
for y in (-.0515,.0415): union(box('brace cross',(-.012,y,.059),(.093,.006,.003)))
for x in (-.0585,.0345):
 for y in (-.0515,.0415): cut(cyl('PCB insert trial pocket',(x,y,.0945),.0019,.006))
# K230 bracket footing bosses; 3.8 mm trial blind pocket, no through-floor holes.
for x in (-.0325,.0325):
 union(cyl('K230 boss',(x,.0535,.0585),.004,.0045)); cut(cyl('K230 insert trial pocket',(x,.0535,.0598),.0019,.0039))
# Wings and web overlap with case and forward arm to ensure one material body.
for sign in (-1,1):
 x=.096*sign
 union(box('wing support web',(.084*sign,.010,.0455),(.004,.100,.021)))
 union(box('foam wing',(x,.010,.0365),(.028,.100,.003)))
 union(box('front extension',(x,.0975,.0365),(.028,.085,.003)))
# Side posts + probe plate; preserve their 20 degree aiming and 19 mm openings.
for postname,platename in [('Side sensor post','ULTRASONIC 1 holder with 19mm opening'),('Side sensor post.001','ULTRASONIC 3 holder with 19mm opening')]:
 ob=src_copy(postname); ob.location.z+=.0004; ob.dimensions.z+=.0008; bpy.context.view_layer.update(); union(ob)
 union(src_copy(platename))
# Centre probe bracket meets the outer wall and holder.
union(box('center wall connector',(0,.1025,.0465),(.020,.007,.019)))
union(src_copy('Center sensor support under body'))
union(src_copy('ULTRASONIC 2 holder with 19mm opening'))
# Net rail fixed anchors; cylindrical ends are solid and integrated into the floor.
for x in (-.069,.069):
 for y in (-.045,.085): union(cyl('net support pin',(x,y,.0435),.0016,.026))
# Captive sliding guides: slight rear extension to support the travel stop.
for sign in (-1,1):
 union(box('guide bottom',(sign*.089,.013,.1373),(.010,.174,.001)))
 union(box('guide outer',(sign*.0915,.013,.139),(.003,.174,.004)))
 union(box('guide top',(sign*.089,.013,.1407),(.010,.174,.001)))
union(box('rear stop',(0,-.073,.139),(.174,.002,.005)))
# Validate manifold and number of connected components before exporting.
bm=bmesh.new(); bm.from_mesh(body.data); nonman=sum(not e.is_manifold for e in bm.edges); unseen=set(bm.verts); islands=0
while unseen:
 islands+=1; todo=[unseen.pop()]
 while todo:
  v=todo.pop()
  for e in v.link_edges:
   u=e.other_vert(v)
   if u in unseen: unseen.remove(u); todo.append(u)
info={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':nonman,'connected_shells':islands,'dimensions_mm':[round(v*1000,2) for v in body.dimensions]}; bm.free()
print('CASE VALIDATION',info)
if nonman==0 and islands==1:
 bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active=body
 # Temporarily move minimum bounds to the origin for reliable slicer import.
 pts=[body.matrix_world@Vector(c) for c in body.bound_box]; off=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); body.location-=off
 bpy.ops.wm.stl_export(filepath=str(out/'00_核心舱一体试制件_1件.stl'),export_selected_objects=True,global_scale=1000.0,apply_modifiers=True); body.location+=off; info['exported']=True
 # Dedicated Blender file holding just this exact solid.
 for ob in list(s.objects):
  if ob != body: bpy.data.objects.remove(ob,do_unlink=True)
 bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active=body
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'; v.overlay.show_extras=False
    target=Vector((0,.02,.08)); v.region_3d.view_location=target; v.region_3d.view_rotation=(Vector((.5,.65,.58))-target).to_track_quat('Z','Y'); v.region_3d.view_distance=.42; v.region_3d.view_perspective='PERSP'
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'核心舱一体试制件_可编辑.blend'))
else: info['exported']=False
(P/'case_check.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
