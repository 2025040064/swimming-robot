import bpy
import bmesh
import math
from pathlib import Path
from mathutils import Vector

output = Path(__file__).resolve().parent
source = output.parent / 'core_six_hooks_20mm' / '核心舱_20mm螺柱_六个上仰挂钩.blend'
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=True)
scene = bpy.context.scene
body = scene.objects[0]
body.name = 'Core body - splash guards and gland seats'
shell_material = bpy.data.materials['Core enclosure']


def color_material(name, rgb):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Roughness'].default_value = .48
    return material


guard_material = color_material('Splash hood - colored for inspection', (.26, .49, .54))


def cylinder(name, position, radius, depth, material=None, vertices=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                       location=position, rotation=(math.pi / 2, 0, 0))
    obj = bpy.context.object
    obj.name = name
    if material:
        obj.data.materials.append(material)
    return obj


def prism(name, center_x, width, face_y, face_z, direction, section):
    vertices = [(x, face_y + direction * out, face_z + z)
                for x in (center_x - width / 2, center_x + width / 2)
                for out, z in section]
    count = len(section)
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, j, j + count, i + count))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.materials.append(guard_material)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    return obj


def combine(operand, operation='UNION'):
    bpy.context.view_layer.objects.active = body
    modifier = body.modifiers.new(operation, 'BOOLEAN')
    modifier.operation = operation
    modifier.solver = 'MANIFOLD'
    modifier.object = operand
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(operand, do_unlink=True)


ports = [(x, .100, .070, 1) for x in (-.065, 0, .065)]
ports += [(x, -.070, .091, -1) for x in (-.047, -.018, .018, .047)]
# The hood covers the upper and side approaches. The open lower and front
# approaches allow drainage, gland installation, and routing a rounded loop.
roof_section = [(-.001, .013), (.020, .009), (.022, .0086), (.0236, .0076),
                (.0236, .0108), (-.001, .0154)]
cheek_section = [(-.001, -.0085), (.0215, -.0085), (.0232, -.0065),
                 (.0232, .0098), (-.001, .0148)]
for x, y, z, direction in ports:
    # The 16 mm gasket seat is flat. Original 1.5 mm wall plus 2.5 mm boss
    # provides a nominal 4 mm panel thickness for a separate locknut.
    combine(cylinder('Flat sealing seat', (x, y + direction * .00075, z),
                     .008, .0035, shell_material))
    combine(prism('Sloped splash roof', x, .0265, y, z, direction, roof_section))
    for sign in (-1, 1):
        combine(prism('Splash roof side cheek', x + sign * .0118, .0025,
                      y, z, direction, cheek_section))
    combine(cylinder('Nominal 8.3 mm gland hole', (x, y, z), .00415, .016), 'DIFFERENCE')

bpy.context.view_layer.update()
mesh = bmesh.new()
mesh.from_mesh(body.data)
assert all(edge.is_manifold for edge in mesh.edges)
remaining = set(mesh.verts)
components = 0
while remaining:
    components += 1
    frontier = [remaining.pop()]
    while frontier:
        vertex = frontier.pop()
        for edge in vertex.link_edges:
            neighbor = edge.other_vert(vertex)
            if neighbor in remaining:
                remaining.remove(neighbor)
                frontier.append(neighbor)
assert components == 1
print('MESH', len(mesh.verts), 'vertices, one closed component', flush=True)
mesh.free()


def cast(point, direction, distance):
    return body.ray_cast(body.matrix_world.inverted() @ Vector(point), Vector(direction), distance=distance)


for x, y, z, direction in ports:
    for dx in (-.004, 0, .004):
        assert not cast((x + dx, y + direction * .026, z), (0, -direction, 0), .034)[0]
    hit, point, _, _ = cast((x + .0074, y + direction * .026, z), (0, -direction, 0), .032)
    assert hit and abs((body.matrix_world @ point).y - (y + direction * .0025)) < .00003
    # The bottom approach remains open in front of the sealing seat.
    assert not cast((x, y + direction * .016, z - .027), (0, 0, 1), .030)[0]
for sign in (-1, 1):
    for y in (-.035, .020, .085):
        a = math.radians(20)
        assert not cast((sign * .0785, y, .0305), (sign * math.cos(a), 0, math.sin(a)), .007)[0]
for x in (-.0585, .0345):
    for y in (-.0515, .0415):
        hit, point, _, _ = cast((x + .003, y, .087), (0, 0, -1), .015)
        assert hit and abs((body.matrix_world @ point).z - .0765) < .00002
assert not cast((0, .130, .108), (0, -1, 0), .034)[0]
print('PORT_CHECK seven open bores, flat seats, open underside, clear optical window', flush=True)

bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.context.view_layer.objects.active = body
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.shading.type = 'SOLID'
            view.shading.color_type = 'MATERIAL'
            view.overlay.show_extras = False
            view.region_3d.view_location = Vector((0, .015, .077))
            view.region_3d.view_rotation = Vector((.35, -.68, .25)).to_track_quat('Z', 'Y')
            view.region_3d.view_distance = .43
            view.region_3d.view_perspective = 'ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(output / '核心舱_挡水罩与滴水弯.blend'))

# Illustrative gland and wire only for the PNG. They are not saved in the body file.
gland = color_material('Gland illustration', (.028, .036, .044))
cable = color_material('Cable route illustration', (.86, .25, .042))
for x, side in ((-.047, -1), (.047, 1)):
    cylinder('Gland hex illustration', (x, -.0752, .091), .007, .0054, gland, 6)
    cylinder('Cable gland nose illustration', (x, -.0825, .091), .0048, .010, gland)
    curve = bpy.data.curves.new('Rounded drip loop', 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = .0016
    curve.bevel_resolution = 4
    curve.resolution_u = 24
    spline = curve.splines.new('BEZIER')
    points = [(x, -.086, .091), (x, -.096, .089), (x + side * .006, -.103, .078),
              (x + side * .015, -.111, .063), (x + side * .024, -.123, .073),
              (x + side * .029, -.137, .087)]
    spline.bezier_points.add(len(points) - 1)
    for point, coord in zip(spline.bezier_points, points):
        point.co = coord
        point.handle_left_type = 'AUTO'
        point.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new('External drip loop illustration', curve)
    scene.collection.objects.link(obj)
    curve.materials.append(cable)
for x in (-.018, .018):
    cylinder('Sealing plug illustration', (x, -.074, .091), .006, .003, gland, 6)

scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get('Background')
background.inputs[0].default_value = (.57, .62, .66, 1)
background.inputs[1].default_value = .58
for position, power, size in [((-.24, -.36, .36), 9, .32), ((.28, -.29, .20), 6, .27),
                              ((.06, .23, .31), 5, .24)]:
    bpy.ops.object.light_add(type='AREA', location=position)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = 'DISK'
    light.data.size = size
    light.rotation_euler = (Vector((0, -.075, .09)) - light.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(location=(.145, -.57, .236))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, -.074, .093)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = .228
scene.camera = camera
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1500
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(output / '进线口_挡水罩与滴水弯示意.png')
bpy.ops.render.render(write_still=True)
