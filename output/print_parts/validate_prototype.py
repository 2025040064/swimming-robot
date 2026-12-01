import bpy, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'核心舱一体试制件_可编辑.blend'),load_ui=True)
body=bpy.data.objects['一体式核心舱_试制']; inv=body.matrix_world.inverted()
def ray(origin,direction,distance):
 d=(inv.to_3x3()@Vector(direction)).normalized(); return body.ray_cast(inv@Vector(origin),d,distance=distance)[0]
checks={}
checks['rear_ports_open']=[not ray((x,-.080,.091),(0,1,0),.014) for x in (-.047,-.018,.018,.047)]
checks['front_ports_open']=[not ray((x,.108,.070),(0,-1,0),.014) for x in (-.065,0,.065)]
checks['optical_window_open']=not ray((0,.108,.108),(0,-1,0),.014)
checks['sensor_holes_open']=[]
for x,z,deg in ((-.096,.069,20),(0,.050,0),(.096,.069,-20)):
 a=math.radians(deg); n=Vector((-math.sin(a),math.cos(a),0)); pivot=Vector((x,.139,z)); start=pivot+n*.006
 checks['sensor_holes_open'].append(not ray(start,-n,.012))
# The STL lid is 174x174x1.5 mm; evaluate a same-size cube against the unified case
# as it slides along +Y. False means no intersection of their surfaces.
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.015,.139)); lid=bpy.context.object; lid.dimensions=(.174,.174,.0015); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
def bvh(obj):
 verts=[obj.matrix_world@v.co for v in obj.data.vertices]; faces=[tuple(p.vertices) for p in obj.data.polygons]; return BVHTree.FromPolygons(verts,faces,epsilon=1e-7)
body_tree=bvh(body); checks['lid_surface_intersections']=[]
for dy in (0,.020,.050,.085):
 lid.location.y=.015+dy; bpy.context.view_layer.update(); checks['lid_surface_intersections'].append({'slide_mm':round(dy*1000),'count':len(body_tree.overlap(bvh(lid)))})
print('FUNCTIONAL GEOMETRY CHECKS',json.dumps(checks,ensure_ascii=False))
(P/'functional_check.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
