import bpy
from pathlib import Path
P=Path(__file__).resolve().parent
for name in ('船体核心舱_抽拉盖_超声波_合盖.blend','船体核心舱_抽拉盖_超声波_开盖.blend'):
 bpy.ops.wm.open_mainfile(filepath=str(P/name),load_ui=True)
 group=bpy.data.collections.new('20 CORE ASSEMBLY ROOT'); bpy.context.scene.collection.children.link(group)
 root=bpy.data.objects.new('CORE ASSEMBLY - select to move core',None); group.objects.link(root); root.empty_display_type='PLAIN_AXES'; root.empty_display_size=.03
 for cname in ('03 CORE enclosure open','04 Electronics and internal route','05 External entry reserved','06 Lid exploded','07 Optical window exploded','12 K230 screw mount - 65 x 41 mm','14 MAINBOARD 40 mm posts','16 CASE WINGS and net anchors','17 LID SLIDE guides and seals','18 ULTRASONIC holders and 3 wire routes','19 ULTRASONIC driver board envelopes'):
  for ob in bpy.data.collections[cname].objects:
   world=ob.matrix_world.copy(); ob.parent=root; ob.matrix_world=world
 bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=None
 bpy.ops.wm.save_as_mainfile(filepath=str(P/name))
 print('GROUPED',name,'objects',len(root.children))
