"""Update the previous assembly from the user's 21.6-second video.
All new helper dimensions are millimetres; native scene coordinates are metres.
"""
from pathlib import Path
import bpy, bmesh, math, json, struct
from mathutils import Vector, Matrix

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
SOURCE=ROOT/'photo_boat_layout/蓝色双浮体船_透明盒外置K230_整体装配.blend'
BLEND=OUT/'视频实物版_盒盖K230_双动力清洁船.blend'
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
scene=bpy.data.scenes['整船 · 装配盖合']
bpy.context.window.scene=scene
scene.name='视频实物版 · 完整装配'
for other in list(bpy.data.scenes):
    if other!=scene:bpy.data.scenes.remove(other)
for col in list(bpy.data.collections):
    if col.name=='透明盒 · 开盖查看':bpy.data.collections.remove(col)

def group(name):
    col=bpy.data.collections.new(name);scene.collection.children.link(col);return col
def material(name,rgb,rough=.45,metal=0,alpha=1):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,alpha);m.use_nodes=True
    m.node_tree.nodes.clear()
    bs=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    output=m.node_tree.nodes.new('ShaderNodeOutputMaterial')
    m.node_tree.links.new(bs.outputs['BSDF'],output.inputs['Surface'])
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Alpha'].default_value=alpha
    return m
def move_to(obj,col):
    for c in list(obj.users_collection):c.objects.unlink(obj)
    col.objects.link(obj);return obj
def box(name,xyz,dims,col,mat,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(xyz)*.001)
    o=move_to(bpy.context.object,col);o.name=name;o.dimensions=Vector(dims)*.001
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        m=o.modifiers.new('圆角','BEVEL');m.width=bevel*.001;m.segments=3
        m=o.modifiers.new('加权法线','WEIGHTED_NORMAL')
    return o
def path(name,coords,radius,col,mat,cyclic=False):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=12
    data.bevel_depth=radius*.001;data.bevel_resolution=3
    s=data.splines.new('POLY');s.points.add(len(coords)-1)
    for p,c in zip(s.points,coords):p.co=(*(Vector(c)*.001),1)
    s.use_cyclic_u=cyclic
    o=bpy.data.objects.new(name,data);col.objects.link(o);data.materials.append(mat);return o
def cylinder(name,xyz,radius,length,col,mat,axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=radius*.001,depth=length*.001,location=Vector(xyz)*.001)
    o=move_to(bpy.context.object,col);o.name=name
    if axis=='Y':o.rotation_euler.x=math.pi/2
    if axis=='X':o.rotation_euler.y=math.pi/2
    o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o
def recolor(obj,mat):
    obj.data.materials.clear();obj.data.materials.append(mat)
    if obj.type=='MESH':
        for p in obj.data.polygons:p.material_index=0
def delete_contents(col):
    for o in list(col.objects):bpy.data.objects.remove(o,do_unlink=True)

blue=material('视频 · 饱和蓝色胶带',(.016,.18,.56),.31)
blue_print=material('视频 · 蓝色PETG打印件',(.018,.07,.36),.46)
yellow=material('视频 · 黄色PETG打印件',(.95,.70,.022),.44)
black=material('视频 · 黑色线缆和桨叶',(.009,.014,.019),.36)
white=material('视频 · 白色固定胶带',(.88,.89,.85),.7)
red=material('视频 · 红色电源线',(.62,.035,.025),.44)
green=material('视频 · 绿色尼龙网',(.008,.25,.16),.42)
pink=material('视频 · 粉色网沿软管',(.76,.12,.26),.38)
steel=material('视频 · 安装螺丝金属',(.39,.44,.48),.28,.65)
glass=material('视频 · 透明盒体',(.69,.81,.86),.21,0,.23)
covermat=material('视频 · 透明盒盖',(.77,.88,.91),.2,0,.13)

hull=bpy.data.collections['01 蓝色双浮体和原木架']
case=bpy.data.collections['02 透明盒 · 260×200×50']
inside=bpy.data.collections['03 盒内面包板驱动板和电池']
vision=bpy.data.collections['04 K230 · 盒外镜头朝船头']
vision.name='04 K230 · 盒盖黄蓝双支架'
sonar=bpy.data.collections['05 两只前部超声波 · 黄蓝壳']
net=bpy.data.collections['06 实物尼龙网和管状网口']
thrusters=bpy.data.collections['07 船尾水下双推进器']
wiring=bpy.data.collections['08 外部接线 · 路径示意']
studio=bpy.data.collections['09 灯光和多视图相机']
wind=bpy.data.collections['10 船尾双风力驱动 · 空气桨']
lid_items=group('11 盒盖盘线与白色胶带 · 视频可见')
hooks=group('12 盒底回折挂钩 · 使用既有最终STL')

# Preserve the known box dimensions; move it slightly towards the actual bow layout.
for col in (case,inside):
    for obj in col.objects:obj.location.y+=.010
for obj in case.objects:
    if obj.name.startswith('透明盒体'):recolor(obj,glass)
    elif obj.name.startswith('盒盖'):recolor(obj,covermat)
for obj in hull.objects:
    if '泡沫浮体' in obj.name:recolor(obj,blue)
for obj in thrusters.objects:
    if '推进器座' in obj.name:recolor(obj,blue_print)
    elif '桨叶' in obj.name or '蓝色推进器' in obj.name:recolor(obj,black)
for obj in wind.objects:
    if '空气桨叶' in obj.name:recolor(obj,black)

# K230 is on top of the lid, not in the old front-overhang position.
body=bpy.data.objects['K230 · 74×19×49 · 外置']
bpy.context.view_layer.update()
vv=[body.matrix_world@v.co for v in body.data.vertices]
body_center=(Vector([min(v[i] for v in vv) for i in range(3)])+Vector([max(v[i] for v in vv) for i in range(3)]))/2
delta=Vector((0,.095,.1305))-body_center
for obj in list(vision.objects):
    if obj.name.startswith(('K230 外置支架','K230 连接插头')):
        bpy.data.objects.remove(obj,do_unlink=True)
    else:obj.location+=delta
body.name='K230 · 74×19×49 · 盒盖上方'
# LCD on the opposite face, using the existing dimension drawing.
box('K230 背面LCD · 50×37', (0,84.9,130.5),(50,.7,37),vision,black,1)

for sign,mat in ((-1,blue_print),(1,yellow)):
    x=sign*32.5
    rail=box('盒盖K230黄蓝支架 · 带M3孔',(x,106.5,124),(6,3.8,62),vision,mat,.65)
    for z in (110,151):
        cutter=cylinder('M3孔切削',(x,106.5,z),1.65,8,vision,steel,'Y')
        bpy.context.view_layer.objects.active=rail
        m=rail.modifiers.new('M3通孔','BOOLEAN');m.object=cutter;m.operation='DIFFERENCE';m.solver='EXACT'
        bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(cutter,do_unlink=True)
    box('盒盖支架平脚',(x,99,94.7),(12,21,3.4),vision,mat,.7)

# Video shows the blue shell on the port float and yellow on starboard.
for obj in sonar.objects:
    if obj.name.startswith('左前_超声波'):recolor(obj,yellow)
    elif obj.name.startswith('右前_超声波'):recolor(obj,blue_print)
    elif '探头' in obj.name or '前端凸盘' in obj.name:recolor(obj,black)

delete_contents(wiring)
for side in (-1,1):
    x=side*130
    path('探头线 · 经过盒盖线圈',[(x,175,72),(x-8*side,149,82),(x-19*side,129,95),
         (side*86,86,103),(side*67,33,105)],1.05,wiring,black)
    for j,mat in enumerate((red,black)):
        path('水下推进器电源线 · 浮体外侧固定',[(x+j*2,-119,-20),(side*151,-101,3),
             (side*151,-67,33),(side*142,-37,47),(side*129,10,58),(side*127,39,87)],.65,wiring,mat)
path('K230盒盖连接线',[(41,95,127),(47,96,121),(47,89,108),(56,75,104),(66,40,104)],1.0,wiring,black)
for side in (-1,1):
    for j,mat in enumerate((yellow,green)):
        path('风力电机引线',[(side*105,-115,111),(side*94,-98,107),
             (side*70,-81,108),(side*50,-86,113),(side*27,-112+j*4,111)],.53,wiring,mat)
    path('风力控制板供电线',[(side*18,-123,110),(side*43,-102,88),(side*71,-81,64),(side*87,-66,57)],.6,wiring,red if side==1 else black)

# Two physical bundles, secured to the lid with broad white tape as seen in the video.
for sign in (-1,1):
    cx=sign*65
    for turn in range(7):
        coords=[]
        for k in range(129):
            a=2*math.pi*k/128
            coords.append((cx+(30+turn*.65)*math.cos(a),22+(38+turn*.7)*math.sin(a),97+turn*1.25+1.4*math.sin(2*a)))
        path('盒盖黑色盘线',coords,.9,lid_items,black)
    # Cross-section of tape over the bundle; the ends contact the original lid.
    section=[(cx-43,93.6),(cx-41,94),(cx-37,106),(cx-31,109),
             (cx+31,109),(cx+37,106),(cx+41,94),(cx+43,93.6)]
    verts=[(x*.001,y*.001,z*.001) for y in (16,28) for x,z in section]
    faces=[(i,i+1,i+1+len(section),i+len(section)) for i in range(len(section)-1)]
    mesh=bpy.data.meshes.new('白胶带片');mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new('白色胶带 · 压紧盘线',mesh);lid_items.objects.link(obj);mesh.materials.append(white)
    m=obj.modifiers.new('胶带厚度','SOLIDIFY');m.thickness=.00035

# Reuse the exact final six-hook STL. This area is obscured in the video.
stl=ROOT/'comb_net_return_hook/回折挂网条_无斜撑_首尾六钩_打印2条.stl'
raw=stl.read_bytes();count=struct.unpack_from('<I',raw,80)[0]
for side in (-1,1):
    verts=[];faces=[]
    for i in range(count):
        a=struct.unpack_from('<12fH',raw,84+50*i)
        for off in (3,6,9):
            x,y,z=a[off:off+3]
            verts.append(((side*90+side*(12-x))*.001,(28+y-65)*.001,(43-z)*.001))
        faces.append((3*i,3*i+1,3*i+2))
    mesh=bpy.data.meshes.new('最终回折六钩原STL');mesh.from_pydata(verts,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
    o=bpy.data.objects.new('左盒底六钩 · 最终STL' if side<0 else '右盒底六钩 · 最终STL',mesh)
    hooks.objects.link(o);mesh.materials.append(blue_print)

# Diamond nylon mesh, hanging between the floats with visible loose edges at stern.
delete_contents(net)
def netpoint(i,j):
    u=(i-6+(j%2)*.5)/6
    v=j/22
    blend=min(1,v*8)
    edge=min(abs(u),1)**1.7
    z=(-13+5*edge)*(1-blend)+(-18+43*edge+4*math.sin(math.pi*v))*blend
    return (u*(96+3*blend),177-353*v,z)
for j in range(22):
    for i in range(13):
        a=netpoint(i,j)
        for di in ((0,1) if j%2 else (0,-1)):
            k=i+di
            if 0<=k<13:path('尼龙网 · 菱形网目',[a,netpoint(k,j+1)],.55,net,green)
for side in (-1,1):
    for yc in (-32.5,-8.3,15.9,40.1,64.3,88.5):
        coords=[(side*100,yc+2*math.sin(t*2*math.pi/24),32.8+4*math.cos(t*2*math.pi/24)) for t in range(25)]
        path('挂钩上的尼龙绑圈',coords,.55,net,green)
    path('网袋边绳',[(side*99,174,-6),(side*101,123,26),(side*100,60,27),
         (side*99,-34,27),(side*90,-88,45),(side*88,-142,54),(side*86,-177,-4)],.9,net,green)
    for k in range(4):
        coords=[(side*(75+6*k+3*math.sin(t*.65)), -74-t*5.5, 48+19*math.sin(t*.23)-t*.5) for t in range(23)]
        path('木架旁松弛余网',coords,.65,net,green)
    for j in range(6):
        path('余网横向连接',[(side*(75+6*k),-80-j*17,49+13*math.sin(j*.7)) for k in range(4)],.5,net,green)
    # Loose rear tail away from each propeller swept volume.
    for k in range(4):
        path('船尾下垂余网',[(side*(12+k*12),-160,8),(side*(20+k*13),-188,-8),
             (side*(24+k*11),-208,-19),(side*(28+k*10),-221,-12)],.6,net,green)
mouth=[(-96+192*k/40,177+2*math.sin(k*math.pi/40),-8-5*math.sin(k*math.pi/40)) for k in range(41)]
path('船头粉色软管 · 网口',mouth,1.9,net,pink)
rear_tube=[(-104+208*k/48,-149-5*math.sin(k*math.pi/48),91-13*math.sin(k*math.pi/48)) for k in range(49)]
path('木架前粉色软管 · 视频可见',rear_tube,2.0,net,pink)

# An additional pair of visible white inline plugs on the outside, as in the video.
for side in (-1,1):
    box('浮体外侧白色接线插头',(side*154,45,12),(7,13,6),wiring,white,.7)

delete_contents(studio)
world=bpy.data.worlds.new('视频版 · 浅灰摄影背景');world.use_nodes=True
world.node_tree.nodes.clear();bg=world.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value=(.79,.84,.89,1);bg.inputs[1].default_value=.5
wo=world.node_tree.nodes.new('ShaderNodeOutputWorld');world.node_tree.links.new(bg.outputs[0],wo.inputs[0]);scene.world=world
focus=Vector((0,0,.065))
for offset,power,size in [((.32,.25,.52),6.8,.5),((-.38,.2,.26),4.5,.45),((0,-.36,.42),5.5,.45)]:
    data=bpy.data.lights.new('柔光','AREA');data.energy=power;data.shape='DISK';data.size=size
    o=bpy.data.objects.new('柔光',data);studio.objects.link(o);o.location=Vector(offset)
    o.rotation_euler=(focus-o.location).to_track_quat('-Z','Y').to_euler()
floor=box('展示接地面',(0,0,-69),(1700,1700,2),studio,material('展示灰底',(.68,.72,.76),.8))
floor.hide_set(True)

scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='MILLIMETERS'
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.cycles.transparent_max_bounces=24;scene.cycles.max_bounces=8
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
bpy.context.view_layer.update()
points=[]
for col in scene.collection.children:
    if col==studio:continue
    for o in col.all_objects:
        if o.type not in ('MESH','CURVE'):continue
        evaluated=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=evaluated.to_mesh()
        if mesh and mesh.vertices:
            pp=[evaluated.matrix_world@v.co for v in mesh.vertices]
            lo=[min(p[i] for p in pp) for i in range(3)];hi=[max(p[i] for p in pp) for i in range(3)]
            points.extend(Vector((x,y,z)) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2]))
        evaluated.to_mesh_clear()
assert len(points)>100
cameras={}
def camera(name,direction,w,h):
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.clip_start=.001;data.clip_end=10
    o=bpy.data.objects.new(name,data);studio.objects.link(o);o.location=focus+Vector(direction)
    o.rotation_euler=(focus-o.location).to_track_quat('-Z','Y').to_euler()
    q=o.rotation_euler.to_quaternion();pp=[q.inverted()@(p-o.location) for p in points]
    x0,x1=min(p.x for p in pp),max(p.x for p in pp);y0,y1=min(p.y for p in pp),max(p.y for p in pp)
    o.location+=q@Vector(((x0+x1)/2,(y0+y1)/2,0));data.ortho_scale=max((x1-x0)*1.14,(y1-y0)*w/h*1.14)
    cameras[name]=(o,w,h);return o
camera('01_视频版整船_船头透视',(.43,.60,.36),2400,1600)
camera('02_视频版整船_船尾透视',(-.43,-.59,.35),2400,1600)
camera('03_俯视_盒盖线圈与双动力',(0,0,.8),1800,1800)
camera('04_船头正视_黄蓝超声波与K230',(0,.8,0),2000,1400)
camera('05_侧视_设备高度分布',(.8,0,0),2200,1400)
camera('06_仰视_双推进器和盒底六钩',(.36,.50,-.42),2200,1500)
scene.camera=cameras['01_视频版整船_船头透视'][0]
scene.render.resolution_x=2400;scene.render.resolution_y=1600

notes='''视频实物版清洁船，2026-11-27。
来源：用户提供的21.6秒视频，以及此前的整船模型。
已按视频更新：K230置于盒盖上，左右黄蓝支架；盒盖双线圈及白色胶带；前方黄蓝超声波；木平台双空气桨；蓝色打印推进器座；下挂菱形尼龙网、船尾松弛余网、粉色软管及外部接线。
盒底挂钩沿用最后一份无斜撑、首尾六钩的STL。视频中该处被遮挡，作为已知设计补全。
保留已知尺寸：盒子260×200×50 mm，K230为74×19×49 mm，水下电机外径30 mm。
浮体360×40×35 mm及220 mm净距沿用旧模型。浮体和木架尚无实测，不能由单段视频取得精确尺寸。线圈、胶带、网袋下垂和设备相对位置按画面近似。
本文件是整船装配展示模型，线缆只是外观路径，不能用作电气接线图。不是新零件的打印定稿。
船头为+Y，船尾为-Y，Z向上。展示相机已命名，可在Scene属性中切换。
'''
for t in list(bpy.data.texts):bpy.data.texts.remove(t)
bpy.data.texts.new('视频建模说明.txt').write(notes)
(OUT/'视频建模说明.txt').write_text(notes)
scene['版本']='2026-11-27 视频实物布局'
scene['盒子尺寸_mm']='260 × 200 × 50'
scene['依据']='视频可见布局 + 已确认尺寸 + 旧版整船模型'
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.overlay.show_extras=False
            space.shading.type='SOLID';space.shading.color_type='MATERIAL'
            space.region_3d.view_location=focus
            space.region_3d.view_rotation=Vector((.43,.60,.36)).to_track_quat('Z','Y')
            space.region_3d.view_distance=.73;space.region_3d.view_perspective='ORTHO'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
print('VIDEO MODEL SAVED',BLEND,flush=True)
for name,(cam,w,h) in cameras.items():
    scene.camera=cam;scene.render.resolution_x=w;scene.render.resolution_y=h
    floor.hide_render=name not in ('01_视频版整船_船头透视','02_视频版整船_船尾透视')
    scene.render.filepath=str(OUT/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('VIDEO VIEW READY',name,flush=True)
print('VIDEO ASSEMBLY COMPLETE',flush=True)
