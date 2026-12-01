from pathlib import Path
import json,bpy
from mathutils import Vector
out=Path(__file__).resolve().parent
blend=out/'视频实物版_盒盖K230_双动力清洁船.blend'
bpy.ops.wm.open_mainfile(filepath=str(blend))
scene=bpy.context.scene
bpy.context.view_layer.update()
def bounds(o):
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    return (Vector([min(v[i] for v in pts) for i in range(3)]),Vector([max(v[i] for v in pts) for i in range(3)]))
body=bpy.data.objects['K230 · 74×19×49 · 盒盖上方']
lo,hi=bounds(body);center=(lo+hi)/2
assert (center-Vector((0,.095,.1305))).length<1e-6,list(center)
assert all(abs((hi-lo)[i]-want)<1e-6 for i,want in enumerate((.074,.019,.049)))
cover=next(o for o in scene.objects if o.name.startswith('盒盖 ·'))
_,lid_max=bounds(cover)
feet=[o for o in scene.objects if o.name.startswith('盒盖支架平脚')]
assert len(feet)==2
for o in feet:
    foot_min,_=bounds(o);assert abs(foot_min.z-lid_max.z)<1e-6,(foot_min.z,lid_max.z)
hooks=list(next(c for c in scene.collection.children if c.name.startswith('12 盒底回折')).objects)
assert len(hooks)==2
coils=[o for o in scene.objects if o.name.startswith('盒盖黑色盘线')]
assert len(coils)==14
assert len([o for o in scene.objects if o.name.startswith('白色胶带 · 压紧盘线')])==2
assert len([o for o in scene.objects if o.name.startswith('木架上的原小电机')])==2
assert len([o for o in scene.objects if '实测 Ø30' in o.name])==2
assert len([o for o in scene.objects if o.name.startswith('完整上层木横板')])==1
assert len(bpy.data.scenes)==1
scene.render.filepath=str(out/'01_视频版整船_船头透视.png')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
report={'assembly_scenes':len(bpy.data.scenes),'objects':len(scene.objects),'K230_dimensions_mm':[round(x*1000,2) for x in hi-lo],
        'K230_center_mm':[round(x*1000,2) for x in center],'lid_top_and_feet_bottom_mm':round(lid_max.z*1000,2),
        'six_hook_rails':len(hooks),'cable_loops':len(coils),'tape_straps':2,'wind_motors':2,'submerged_motors':2,
        'source':'previous assembly plus user video and final six-hook STL','geometry_verified':True}
(out/'装配检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False),flush=True)
