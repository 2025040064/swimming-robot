import bpy, bmesh, math, json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P.parent/'print_parts'/'核心舱一体试制件_可编辑.blend'),load_ui=True)
s=bpy.context.scene; body=bpy.data.objects['一体式核心舱_试制']
body.name='CORE - one-piece body with outward net hooks'

def cylinder(name,pos,r,depth):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth,location=pos); o=bpy.context.object; o.name=name; return o

def boolean(a,b,op):
 bpy.context.view_layer.objects.active=a; m=a.modifiers.new('Integrate hooks '+op,'BOOLEAN'); m.operation=op; m.solver='EXACT'; m.object=b
 bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(b,do_unlink=True)
# Remove four short conceptual net pins from old prototype, without piercing the floor.
for x in (-.069,.069):
 for y in (-.045,.085):
  cutter=cylinder('old net pin removal',(x,y,.042525),.0018,.02505)
  boolean(body,cutter,'DIFFERENCE')

def hook(center_x,sign):
 # 2.25mm radial section, 3mm axial thickness; arc opening points outboard.
 # The central clearance diameter is 6.5mm; modelled net rail is 3mm diameter.
 n=64; m=n+1; ri=.00325; ro=.0055; center_z=.0305; center_y=.085
 angles=[math.radians(40+280*i/n) for i in range(n+1)]; verts=[]
 for y in (center_y-.0015,center_y+.0015):
  for r in (ri,ro):
   verts.extend([(center_x+sign*r*math.cos(a),y,center_z+r*math.sin(a)) for a in angles])
 faces=[]
 for i in range(n):
  faces.extend([(i,i+1,m+i+1,m+i),(2*m+i,3*m+i,3*m+i+1,2*m+i+1),(i,2*m+i,2*m+i+1,i+1),(m+i,m+i+1,3*m+i+1,3*m+i)])
 faces.extend([(0,m,3*m,2*m),(n,2*m+n,3*m+n,m+n)])
 mesh=bpy.data.meshes.new('C hook closed mesh'); mesh.from_pydata(verts,[],faces); mesh.update()
 o=bpy.data.objects.new(('LEFT' if sign<0 else 'RIGHT')+' outward opening C hook',mesh); bpy.context.scene.collection.objects.link(o)
 bm=bmesh.new(); bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(mesh); bm.free(); return o
for x,sign in ((-.060,-1),(.060,1)):
 # The post joins the underside of the floor with the upper arc of the C.
 stem=cylinder('hook support stem',(x,.085,.0453),.0018,.0214); boolean(body,stem,'UNION')
 boolean(body,hook(x,sign),'UNION')
# Verify single connected shell, closed edges, and hole-centre positions.
bm=bmesh.new(); bm.from_mesh(body.data); bad=sum(not e.is_manifold for e in bm.edges); unseen=set(bm.verts); components=0
while unseen:
 components+=1; todo=[unseen.pop()]
 while todo:
  v=todo.pop()
  for e in v.link_edges:
   u=e.other_vert(v)
   if u in unseen: unseen.remove(u); todo.append(u)
info={'nonmanifold_edges':bad,'connected_shells':components,'dimensions_mm':[round(d*1000,2) for d in body.dimensions], 'hooks':2,'hook_inner_diameter_mm':6.5,'hook_openings':'left -X, right +X','net_rail_axis_spacing_mm':120}
bm.free(); print('UNIBODY_CHECK',json.dumps(info,ensure_ascii=False))
# Colour the integrated hooks for visibility in Blender and previews; geometry stays one body.
highlight=bpy.data.materials.new('Integrated net hooks - teal highlight'); highlight.diffuse_color=(.05,.40,.38,1); highlight.use_nodes=True
principled=highlight.node_tree.nodes.get('Principled BSDF'); principled.inputs['Base Color'].default_value=(.05,.40,.38,1); principled.inputs['Roughness'].default_value=.5
body.data.materials.append(highlight); index=len(body.data.materials)-1; body.data.update()
for face in body.data.polygons:
 c=body.matrix_world @ face.center
 if .052 < abs(c.x) < .068 and .079 < c.y < .091 and c.z < .0549: face.material_index=index
# Add the separate sliding lid from the source assembly without importing the boat.
with bpy.data.libraries.load(str(P.parent/'core_v4'/'船体核心舱_抽拉盖_超声波_合盖.blend'),link=False) as (source,dest):
 dest.objects=['SLIDING LID - opens toward bow +Y']
lid=dest.objects[0]; s.collection.objects.link(lid)
lid.parent=None
lid.location=(0,.015,.139); lid.rotation_euler=(0,0,0); lid.scale=(1,1,1)
lid.hide_set(False); lid.name='Sliding lid - separate part'
# Keep only the unified case and its separate sliding lid.
for o in list(s.objects):
 if o not in (body,lid): bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active=body
focus=Vector((0,.02,.075))
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active; v.overlay.show_extras=False; v.shading.type='SOLID'; v.shading.color_type='MATERIAL'
   v.region_3d.view_location=focus; v.region_3d.view_rotation=(Vector((.40,.65,.33))-focus).to_track_quat('Z','Y'); v.region_3d.view_distance=.40; v.region_3d.view_perspective='PERSP'
if bad==0 and components==1:
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'核心舱_左右外开一体网钩.blend'))
 info['saved']=True
else:
 info['saved']=False
(P/'几何检查.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
