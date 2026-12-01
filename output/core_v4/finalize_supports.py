import bpy
from pathlib import Path
P=Path(__file__).resolve().parent
for filename in ('船体核心舱_抽拉盖_超声波_合盖.blend','船体核心舱_抽拉盖_超声波_开盖.blend'):
 bpy.ops.wm.open_mainfile(filepath=str(P/filename),load_ui=True)
 for o in bpy.data.objects:
  if o.name.startswith('External strap to motor ring connection'):
   o.location.z=.0085; o.dimensions.z=.023
  if o.name.startswith('Forward sensor arm'):
   o.location.y=.100; o.dimensions.y=.080
 bpy.ops.wm.save_as_mainfile(filepath=str(P/filename))
 print('FINISHED',filename)
