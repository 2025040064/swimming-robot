import bpy
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent

def run(file,name,loc,target,scale,hide_lid=False,hide_board=False):
 bpy.ops.wm.open_mainfile(filepath=str(P/file),load_ui=True); s=bpy.context.scene
 if hide_lid: bpy.data.objects['SLIDING LID - opens toward bow +Y'].hide_render=True
 if hide_board:
  for ob in bpy.data.collections['04 Electronics and internal route'].objects:
   if ob.name.startswith(('Main PCB','MCU board','OLED','Power module','MAIN 100','Mainboard cable plug')): ob.hide_render=True
 s.render.engine='CYCLES'; s.cycles.samples=28; s.render.resolution_x=1500; s.render.resolution_y=1125; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'
 bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=scale; s.camera=cam; s.render.filepath=str(P/name); bpy.ops.render.render(write_still=True)
opened='船体核心舱_抽拉盖_超声波_开盖.blend'; closed='船体核心舱_抽拉盖_超声波_合盖.blend'
run(opened,'02_抽拉开盖与三探头.png',(.50,.65,.65),(0,.015,.072),.51)
run(opened,'03_舱内主板螺柱.png',(-.32,.38,.74),(0,.005,.082),.37,True)
run(closed,'01_整体合盖效果.png',(.50,.65,.54),(0,0,.055),.55)
run(opened,'04_主板下方超声波控制板预留.png',(-.25,.30,.72),(0,-.005,.065),.32,True,True)
