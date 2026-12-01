import bpy
import bmesh
import json
import math
from mathutils import Vector
from pathlib import Path

output = Path(__file__).resolve().parent
source = output.parent / 'core_v4' / '船体核心舱_抽拉盖_超声波_合盖.blend'
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=True)
scene = bpy.context.scene
work = bpy.data.collections.new('Core fabrication geometry')
scene.collection.children.link(work)
shell_material = bpy.data.materials['Core enclosure']
hook_material = bpy.data.materials.new('Net hooks - teal')
hook_material.diffuse_color = (0.035, 0.35, 0.30, 1)
hook_material.use_nodes = True
hook_material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = hook_material.diffuse_color


def color_material(name, rgb):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Roughness'].default_value = .48
    return material


guard_material = color_material('V sleeves - colored for inspection', (.26, .49, .54))


def link(obj):
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    work.objects.link(obj)
    return obj


def box(name, position, dimensions):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = link(bpy.context.object)
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(shell_material)
    return obj


def cylinder(position, radius, depth, axis='Z', verts=48, material=None, name=None):
    rotation = (math.pi / 2, 0, 0) if axis == 'Y' else (0, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                       location=position, rotation=rotation)
    obj = link(bpy.context.object)
    if name:
        obj.name = name
    if material:
        obj.data.materials.append(material)
    return obj


def mesh_object(name, vertices, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    work.objects.link(obj)
    mesh.materials.append(material)
    return obj


def prism(name, section, limits, axis):
    # Extrude a closed section in XZ (along Y) or YZ (along X).
    if axis == 'Y':
        vertices = [(u, t, z) for t in limits for u, z in section]
    else:
        vertices = [(t, u, z) for t in limits for u, z in section]
    count = len(section)
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    for index in range(count):
        nxt = (index + 1) % count
        faces.append((index, nxt, nxt + count, index + count))
    return mesh_object(name, vertices, faces, shell_material)


def apply_boolean(target, operand, operation):
    bpy.context.view_layer.objects.active = target
    modifier = target.modifiers.new(operation, 'BOOLEAN')
    modifier.operation = operation
    modifier.solver = 'MANIFOLD'
    modifier.object = operand
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(operand, do_unlink=True)


def join(operand):
    apply_boolean(body, operand, 'UNION')


def cut(operand):
    apply_boolean(body, operand, 'DIFFERENCE')


def copy_mesh(name):
    original = bpy.data.objects[name]
    evaluated = original.evaluated_get(bpy.context.evaluated_depsgraph_get())
    obj = bpy.data.objects.new(name, bpy.data.meshes.new_from_object(evaluated))
    work.objects.link(obj)
    obj.matrix_world = original.matrix_world.copy()
    return obj


body = box('Core body - V sleeves and gusset-centered hooks', (0, .015, .096), (.170, .170, .082))
cut(box('Interior', (0, .015, .1015), (.167, .167, .090)))
cut(box('Optical window', (0, .09925, .108), (.048, .010, .038)))
ports = [(x, .100, .074, 1) for x in (-.065, 0, .065)]
ports += [(x, -.070, .091, -1) for x in (-.047, -.018, .018, .047)]

floor_top = .0565
post_height = .020
post_top = floor_top + post_height
post_base = .056  # Half a millimeter of overlap with the floor for the union.
for x in (-.0585, .0345):
    for y in (-.0515, .0415):
        join(cylinder((x, y, (post_base + post_top) / 2), .004, post_top - post_base))
    join(box('Long PCB brace', (x, -.005, .059), (.006, .093, .003)))
for y in (-.0515, .0415):
    join(box('Cross PCB brace', (-.012, y, .059), (.093, .006, .003)))
for x in (-.0585, .0345):
    for y in (-.0515, .0415):
        cut(cylinder((x, y, post_top - .002), .0019, .006))
for x in (-.0325, .0325):
    join(cylinder((x, .0535, .0585), .004, .0045))
    cut(cylinder((x, .0535, .0598), .0019, .0039))

# Two flat 40 mm pads, with 220 mm between the inside edges. The gussets meet
# the pads along their tops and overlap the case wall without entering its cavity.
gusset_rows = (-.025, .0325, .086)
for sign, probe in ((-1, 1), (1, 3)):
    for y in gusset_rows:
        section = [(sign * x, z) for x, z in ((.084, .054), (.084, .072),
                   (.091, .072), (.129, .037), (.115, .037))]
        join(prism('Side load gusset', section, (y - .006, y + .006), 'Y'))
    join(box('Flat foam contact pad', (sign * .130, .0555, .0365), (.040, .191, .003)))
    plate = copy_mesh(f'ULTRASONIC {probe} holder with 19mm opening')
    plate.location.x += sign * .034
    # Full 28 x 3 mm bearing under the probe plate, clear of the 19 mm bore.
    foot = box('Full-width side probe foot', (sign * .130, .139, .0465), (.028, .008, .019))
    foot.rotation_euler.z = plate.rotation_euler.z
    bpy.context.view_layer.update()
    join(foot)
    join(plate)

# Wide tapered root overlaps 28 x 9 mm of the lower front wall, just under
# the cable port. It meets the original probe arm over a broad area.
join(prism('Full-width front bracket root', [(.0988, .037), (.121, .037), (.121, .040),
           (.114, .040), (.101, .064), (.0988, .064)], (-.014, .014), 'X'))
join(copy_mesh('Center sensor support under body'))
join(copy_mesh('ULTRASONIC 2 holder with 19mm opening'))

for sign in (-1, 1):
    join(box('Lower lid guide', (sign * .089, .013, .1373), (.010, .174, .001)))
    join(box('Outer lid guide', (sign * .0915, .013, .139), (.003, .174, .004)))
    join(box('Upper lid guide', (sign * .089, .013, .1407), (.010, .174, .001)))
join(box('Lid travel stop', (0, -.0733, .139), (.174, .002, .005)))


hook_tilt = math.radians(20)
hook_x = (.085 + .110) / 2  # Midpoint of the exposed gusset span.


def make_hook(x, y, sign):
    steps = 64
    stride = steps + 1
    angles = [hook_tilt + math.radians(40 + 280 * i / steps) for i in range(stride)]
    vertices = [(x + sign * radius * math.cos(angle), side, .0305 + radius * math.sin(angle))
                for side in (y - .0017, y + .0017) for radius in (.00325, .0055) for angle in angles]
    faces = []
    for i in range(steps):
        j = i + 1
        faces.extend([(i, j, stride + j, stride + i), (2 * stride + i, 3 * stride + i, 3 * stride + j, 2 * stride + j),
                      (i, 2 * stride + i, 2 * stride + j, j), (stride + i, stride + j, 3 * stride + j, 3 * stride + i)])
    faces.extend([(0, stride, 3 * stride, 2 * stride),
                  (steps, 2 * stride + steps, 3 * stride + steps, stride + steps)])
    return mesh_object('Outboard-opening C hook', vertices, faces, hook_material)


hook_rows = gusset_rows
for sign in (-1, 1):
    x = sign * hook_x
    for y in hook_rows:
        stem = cylinder((x, y, .040), .0022, .012)
        stem.data.materials.append(hook_material)
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.0021, radius2=.0044,
                                        depth=.0055, location=(x, y, .04775))
        root = link(bpy.context.object)
        root.data.materials.append(hook_material)
        join(root)
        join(stem)
        join(make_hook(x, y, sign))

# Both ends rise at 45 degrees, with a radiused elbow through the wall.
bend_radius = .0085
arm_angle = math.radians(45)
inner_arm = .0096
outer_arm = .0135
bore_radius = .00415
pipe_radius = .00575


def pipe_frames(x, y, z, direction, extension=0):
    arc_end = bend_radius * math.sin(arm_angle)
    arc_rise = bend_radius * (1 - math.cos(arm_angle))
    end_shift = extension * math.cos(arm_angle)
    ends = []
    for side, reach in ((-1, inner_arm + end_shift), (1, outer_arm + end_shift)):
        rise = arc_rise + (reach - arc_end) * math.tan(arm_angle)
        ends.append((Vector((x, y + direction * side * reach, z + rise)), side * arm_angle))
    arc = []
    for i in range(33):
        angle = arm_angle * (i / 16 - 1)
        s = bend_radius * math.sin(angle)
        rise = bend_radius * (1 - math.cos(angle))
        arc.append((Vector((x, y + direction * s, z + rise)), angle))
    return [ends[0], *arc, ends[1]]


def swept_pipe(name, frames, direction, radius, material):
    sides = 64
    vertices = []
    for center, angle in frames:
        normal = Vector((0, -direction * math.sin(angle), math.cos(angle)))
        for i in range(sides):
            phi = 2 * math.pi * i / sides
            point = center + Vector((radius * math.cos(phi), 0, 0)) + normal * (radius * math.sin(phi))
            vertices.append(tuple(point))
    faces = [tuple(reversed(range(sides)))]
    for ring in range(len(frames) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((ring * sides + i, ring * sides + j,
                          (ring + 1) * sides + j, (ring + 1) * sides + i))
    faces.append(tuple(range((len(frames) - 1) * sides, len(frames) * sides)))
    return mesh_object(name, vertices, faces, material)


for x, y, z, direction in ports:
    join(swept_pipe('V-shaped cable sleeve', pipe_frames(x, y, z, direction),
                    direction, pipe_radius, guard_material))
    cut(swept_pipe('Continuous 8.3 mm bore', pipe_frames(x, y, z, direction, .003),
                   direction, bore_radius, shell_material))

bpy.context.view_layer.update()
bm = bmesh.new()
bm.from_mesh(body.data)
nonmanifold = sum(not edge.is_manifold for edge in bm.edges)
unseen = set(bm.verts)
components = 0
while unseen:
    components += 1
    queue = [unseen.pop()]
    while queue:
        vertex = queue.pop()
        for edge in vertex.link_edges:
            neighbor = edge.other_vert(vertex)
            if neighbor in unseen:
                unseen.remove(neighbor)
                queue.append(neighbor)
volume = bm.calc_volume(signed=True) * 1e6
bm.free()
assert nonmanifold == 0 and components == 1, (nonmanifold, components)


def ray(origin, direction, distance):
    return body.ray_cast(body.matrix_world.inverted() @ Vector(origin), Vector(direction), distance=distance)[0]


for sign in (-1, 1):
    for y in hook_rows:
        center = (sign * hook_x, y, .0305)
        # Check the rising opening and solid arc on the opposite side.
        for angle in (hook_tilt - .35, hook_tilt, hook_tilt + .35):
            direction = (sign * math.cos(angle), 0, math.sin(angle))
            assert not ray(center, direction, .007), (sign, y, angle)
        assert ray(center, (-sign, 0, 0), .007), (sign, y)
    # Sample across the flat lower pad at three longitudinal stations.
    for x in (.1105, .130, .1495):
        for y in (-.030, .050, .145):
            assert ray((sign * x, y, .034), (0, 0, 1), .004)
for x, y, z, direction in ports:
    frames = pipe_frames(x, y, z, direction)
    inv = body.matrix_world.inverted()
    for center, _ in frames[1:-1:4]:
        for sign in (-1, 1):
            hit, point, _, _ = body.ray_cast(inv @ center, Vector((sign, 0, 0)), distance=.007)
            assert hit and abs(((body.matrix_world @ point) - center).length - bore_radius) < .00006
    for sign, (mouth, angle) in ((-1, frames[0]), (1, frames[-1])):
        exit_direction = Vector((0, sign * direction * math.cos(angle), sign * math.sin(angle)))
        assert not ray(mouth - exit_direction * .002, exit_direction, .0035)
print('V_PORT_CHECK: seven 8.3 mm bores, open at both ends')
assert not ray((0, .125, .0891), (0, -1, 0), .030)
for x, z, angle in ((-.130, .069, 20), (0, .050, 0), (.130, .069, -20)):
    a = math.radians(angle)
    normal = Vector((-math.sin(a), math.cos(a), 0))
    pivot = Vector((x, .139, z))
    assert not ray(pivot + normal * .005, -normal, .010)
# Confirm there is solid root material immediately below the front wall throughout the contact width.
for x in (-.0135, 0, .0135):
    assert ray((x, .110, .061), (0, -1, 0), .012)

body_inverse = body.matrix_world.inverted()
for x in (-.0585, .0345):
    for y in (-.0515, .0415):
        for dx, expected_z in ((0, post_top - .005), (.003, post_top)):
            hit, point, _, _ = body.ray_cast(body_inverse @ Vector((x + dx, y, .087)),
                                             Vector((0, 0, -1)), distance=.020)
            assert hit and abs((body.matrix_world @ point).z - expected_z) < .00002
assert abs(body.dimensions.x - .300) < .00002
print('CORE_CHECK', json.dumps({'mm': [round(d * 1000, 2) for d in body.dimensions],
      'volume_cm3': round(volume, 2), 'closed_components': components, 'hooks': 6}))

for obj in list(scene.objects):
    if obj != body:
        bpy.data.objects.remove(obj, do_unlink=True)


def frame(obj, focus, direction, distance):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                viewport = area.spaces.active
                viewport.shading.type = 'SOLID'
                viewport.shading.color_type = 'MATERIAL'
                viewport.overlay.show_extras = False
                viewport.region_3d.view_location = Vector(focus)
                viewport.region_3d.view_rotation = Vector(direction).to_track_quat('Z', 'Y')
                viewport.region_3d.view_distance = distance
                viewport.region_3d.view_perspective = 'ORTHO'


scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'
frame(body, (0, .03, .077), (.16, -.72, -.47), .45)
assert len(scene.objects) == 1
bpy.ops.wm.save_as_mainfile(filepath=str(output / '核心舱_V形穿线管_支撑脚居中挂钩.blend'))

# Section one rear port only in the temporary render scene.
apply_boolean(body, box('Preview clipping region', (.010, -.072, .091), (.016, .063, .060)), 'INTERSECT')
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get('Background')
background.inputs[0].default_value = (.47, .54, .58, 1)
background.inputs[1].default_value = .64
for position, power, size in [((.18, -.23, .28), 2.5, .17), ((.17, .13, .09), 2, .19)]:
    bpy.ops.object.light_add(type='AREA', location=position)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = 'DISK'
    light.data.size = size
    light.rotation_euler = (Vector((.010, -.072, .091)) - light.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(location=(.33, -.086, .105))
camera = bpy.context.object
camera.rotation_euler = (Vector((.013, -.071, .091)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = .081
scene.camera = camera
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1300
scene.render.resolution_y = 1020
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(output / 'V形穿线管_纵剖图.png')
bpy.ops.render.render(write_still=True)
