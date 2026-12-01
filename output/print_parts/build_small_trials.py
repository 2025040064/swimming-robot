import bpy, bmesh, json, math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent; out=P/'试制STL'
bpy.ops.wm.read_factory_settings(use_empty=True)
def box(n,p,d):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=bpy.context.object; o.name=n; o.dimensions=d; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return o

def cyl(n,p,r,h,axis='Z'):
 rot=(math.pi/2,0,0) if axis=='Y' else (0,0,0)
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=p,rotation=rot); o=bpy.context.object; o.name=n; return o

def boolean(a,b,op):
 bpy.context.view_layer.objects.active=a; m=a.modifiers.new(op,'BOOLEAN'); m.operation=op; m.solver='EXACT'; m.object=b
 bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(b,do_unlink=True)

def check(o):
 bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(o.data)
 bad=sum(not e.is_manifold for e in bm.edges); todo=set(bm.verts); cc=0
 while todo:
  cc+=1; q=[todo.pop()]
  while q:
   v=q.pop()
   for e in v.link_edges:
    t=e.other_vert(v)
    if t in todo: todo.remove(t); q.append(t)
 faces=len(bm.faces); bm.free(); return bad,cc,faces

def export(o,n):
 bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
 bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
 bpy.context.view_layer.update(); pts=[o.matrix_world@Vector(p) for p in o.bound_box]; o.location-=Vector((min(q.x for q in pts),min(q.y for q in pts),min(q.z for q in pts)))
 bpy.context.view_layer.update(); bad,cc,faces=check(o); r={'dimensions_mm':[round(v*1000,2) for v in o.dimensions],'nonmanifold_edges':bad,'connected_shells':cc,'faces':faces,'exported':False}
 if bad==0 and cc==1 and faces: bpy.ops.wm.stl_export(filepath=str(out/n),export_selected_objects=True,global_scale=1000,apply_modifiers=True); r['exported']=True
 print('PRINT_PART',n,r); bpy.data.objects.remove(o,do_unlink=True); return r
report={}
# C hook, flat 2 mm thick with a 7 mm inner diameter and ~4.5mm gap.
n=64; ri=.0035; ro=.0055; h=.002; a0=math.radians(40); a1=math.radians(320); ang=[a0+(a1-a0)*i/n for i in range(n+1)]; verts=[]
for z in (0,h):
 for r in (ri,ro):
  verts.extend([(r*math.cos(a),r*math.sin(a),z) for a in ang])
m=n+1; faces=[]
for i in range(n):
 faces.extend([(i,i+1,m+i+1,m+i),(2*m+i,3*m+i,3*m+i+1,2*m+i+1),(i,2*m+i,2*m+i+1,i+1),(m+i,m+i+1,3*m+i+1,3*m+i)])
faces.extend([(0,m,3*m,2*m),(n,2*m+n,3*m+n,m+n)])
me=bpy.data.meshes.new('Net hook C mesh'); me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new('Net hook C trial',me); bpy.context.scene.collection.objects.link(o)
report['hook']=export(o,'03_网钩_需要8件_试制.stl')
# Independent 40mm post sample. The integrated case already has the four posts.
p=cyl('Post 40mm',(0,0,.020),.004,.040); boolean(p,cyl('Insert sample cut',(0,0,.0375),.0019,.007),'DIFFERENCE')
report['post']=export(p,'06_螺柱热熔孔试件_1件.stl')
# Improved split motor clamp half with real 2.2mm clearance bores, for an assumed 30mm housing.
r=cyl('Clamp upper',(0,0,0),.01825,.010,'Y'); boolean(r,cyl('inner',(0,0,0),.01575,.014,'Y'),'DIFFERENCE'); boolean(r,box('lower cutoff',(0,0,-.013),(.060,.020,.026)),'DIFFERENCE')
for x in (-.0202,.0202): boolean(r,box('screw ear',(x,0,.0015),(.0045,.010,.003)),'UNION')
for x in (-.0202,.0202): boolean(r,cyl('M2 clearance',(x,0,.0015),.0011,.010),'DIFFERENCE')
report['prop_clamp']=export(r,'07_电机夹环半片_需要4件_试制.stl')
(P/'additional_parts_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
