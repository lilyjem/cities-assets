"""在 Blender 后台构建可编辑场景与游戏网格。米制，临街面朝 -Y。"""
import math
import struct
from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 5
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.color_mode = 'RGB'
scene.render.use_persistent_data = True
scene.world = bpy.data.worlds.new('天空')
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get('Background')
material = bpy.data.materials.new('蓝灰幕墙与金属构件')
material.use_nodes = True
tree = material.node_tree
shader = tree.nodes.get('Principled BSDF')

def texture(key, y):
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.location = (-950, y)
    tex.image = bpy.data.images.load(str(root / f'LJ1600_{key}.png'))
    if key != 'd':
        tex.image.colorspace_settings.name = 'Non-Color'
    tex.image.pack()
    return tex.outputs[0]

def math_node(op, source, factor, x):
    node = tree.nodes.new('ShaderNodeMath')
    node.operation = op
    node.location = (x, -400)
    tree.links.new(source, node.inputs[0])
    node.inputs[1].default_value = factor
    return node.outputs[0]

tree.links.new(texture('d', 450), shader.inputs['Base Color'])
tree.links.new(texture('s', 100), shader.inputs['Metallic'])
shader.inputs['Roughness'].default_value = .32
shader.inputs['Emission Color'].default_value = (1, .57, .23, 1)
delta = math_node('SUBTRACT', texture('i', -400), 192/255, -650)
light = math_node('GREATER_THAN', math_node('ABSOLUTE', delta, 0, -450), .108, -250)
strength = math_node('MULTIPLY', light, 0, -50)
tree.links.new(strength, shader.inputs['Emission Strength'])

def group(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection

def quad(points, paint):
    if isinstance(paint, int):
        # 色块内部保留有效 UV 便于导出切线；6/7 采样上半区，8/9 采样第 6/7 列下半区。
        col = paint if paint < 8 else paint - 2
        u = (col + .5)/8
        v0, v1 = (.955, .980) if paint in (6, 7) else (.880, .905) if paint >= 8 else (.91, .95)
        paint = [(u-.02, v0), (u+.02, v0), (u+.02, v1), (u-.02, v1)]
    faces.append((points, paint))

def finish(name, collection):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([v for points, _ in faces for v in points], [],
                     [tuple(range(j, j+4)) for j in range(0, len(faces)*4, 4)])
    uv = mesh.uv_layers.new()
    for loop, coord in zip(uv.data, (p for _, coords in faces for p in coords)):
        loop.uv = coord
    mesh.materials.append(material)
    collection.objects.link(bpy.data.objects.new(name, mesh))
    mesh.calc_tangents()
    for tri in mesh.loop_triangles:
        # Blender Z 向上转 Unity Y 向上，翻转绕序，并绕竖轴转半圈使入口朝游戏 +Z。
        indices.extend(len(vertices)+j for j in reversed(tri.loops[:]))
    for loop in mesh.loops:
        def unity(v):
            return -v.x, v.z, -v.y
        vertices.append((*unity(mesh.vertices[loop.vertex_index].co), *unity(loop.normal),
                         *unity(loop.tangent), -loop.bitangent_sign, *uv.data[loop.index].uv))
    faces.clear()

def wall(a, b, low, high, paint):
    quad([(*a, low), (*b, low), (*b, high), (*a, high)], paint)

def box(x, y, z, width, depth, height, paint, roof=None):
    corners = [(x+i*width/2, y+j*depth/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for a,b in zip(corners, corners[1:]+corners[:1]):
        wall(a, b, z, z+height, paint)
    quad([(*p, z+height) for p in corners], paint if roof is None else roof)
    quad([(*p, z) for p in reversed(corners)], paint)

def planter(x, y, z, width, depth, flower):
    """阶梯石材花池 + 金色压顶 + 绿篱与低矮花带。"""
    box(x, y, z, width, depth, .48, 0, 8)
    box(x, y, z+.44, width+.24, depth+.24, .12, 2, 8)
    box(x, y, z+.56, width-.8, depth-.8, .24, 6)
    box(x, y, z+.80, width-2.4, max(1.4, depth-2.2), .16, flower)

def sky_garden(x, y, z, width, depth, flower):
    """裙房屋面空中花园：石材围边 + 大面积绿地 + 居中细长花带。"""
    box(x, y, z, width, depth, .42, 0, 6)
    box(x, y, z+.38, width+.24, depth+.24, .10, 2, 6)
    box(x, y, z+.48, width-1.2, depth-1.2, .14, 6)
    box(x, y, z+.62, width*.48, 3.2, .22, flower)

def window(start, end):
    u, v = (32+10*start)/1024, (32+10*end)/1024
    return [(u, 0), (v, 0), (v, 864/1024), (u, 864/1024)]

def podium_glass(flip=False, lobby=False):
    u0, u1 = (546/1024, 606/1024) if lobby else (516/1024, 636/1024)
    if flip:
        u0, u1 = u1, u0
    v0, v1 = (1-140/1024, 1-96/1024) if lobby else (1-140/1024, 1-8/1024)
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

def podium_body(width, depth, z0, height, detailed):
    hx, hy = width/2, depth/2
    corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    if detailed:
        # 前后分三段、左右分两段映射三层裙房窗格，避免整面单一重复。
        for segs, axis, fixed, rev in ((3, 'x', -hy, False), (2, 'y', hx, False),
                                       (3, 'x', hy, True), (2, 'y', -hx, True)):
            span = width if axis == 'x' else depth
            lo = -span/2
            for j in range(segs):
                p0, p1 = lo + span*j/segs, lo + span*(j+1)/segs
                if rev:
                    p0, p1 = -p0, -p1
                a = (p0, fixed) if axis == 'x' else (fixed, p0)
                b = (p1, fixed) if axis == 'x' else (fixed, p1)
                wall(a, b, z0, z0+height, podium_glass(flip=(j % 2 == 1)))
    else:
        for a, b in zip(corners, corners[1:]+corners[:1]):
            wall(a, b, z0, z0+height, podium_glass())
    quad([(*p, z0+height) for p in corners], 3)
    quad([(*p, z0) for p in reversed(corners)], 3)

for lod in (False, True):
    faces, vertices, indices = [], [], []
    base = group('90 远景' if lod else '01 裙房与入口')
    base.hide_render = base.hide_viewport = lod
    tower = base if lod else group('02 连体塔楼')
    trim = base if lod else group('03 楼冠与立面')
    box(0, 0, 0, 127, 127, .18, 5)
    podium_body(122, 108, .18, 14.82 if lod else 14.5, not lod)
    if not lod:
        for z in (4.8, 9.8, 14.4):
            box(0, 0, z, 123, 109, .6, 0, 3)
        for sign in (-1, 1):
            for x in range(-60, 61, 4):
                box(x, sign*54.2, .18, .42, .5, 14.4, 2)
            for y in range(-52, 53, 4):
                box(sign*61.2, y, .18, .5, .42, 14.4, 2)
            # 临街前广场对称三段阶梯花坛与入口花钵基座。
            for x, w, d, flower in ((22.5, 15, 4.6, 7), (40.5, 14, 4.4, 9), (56.2, 11.4, 4.4, 7)):
                planter(sign*x, -58.9, .18, w, d, flower)
            box(sign*13.2, -60.5, .18, 1.8, 1.8, .48, 0, 8)
            box(sign*13.2, -60.5, .62, 2.0, 2.0, .12, 2, 8)
            # 背街后广场两侧与裙房屋面双空中花园。
            planter(sign*41, 58.9, .18, 26, 4.6, 9)
            sky_garden(sign*34, sign*36, 14.68, 26, 16, 7 if sign > 0 else 9)
        planter(0, 58.9, .18, 28, 4.6, 7)
        box(0, -54.4, .18, 20, .8, 5, 1)
        wall((-9.2, -54.82), (9.2, -54.82), .45, 4.65, podium_glass(lobby=True))
        box(0, -58, 5, 24, 9, .6, 2)
        for x in (-10, -5, 5, 10):
            box(x, -61, .18, .6, .6, 4.82, 0)
    else:
        for sign in (-1, 1):
            box(sign*34, sign*36, 15, 26, 16, .5, 6)
    finish('基座', base)

    count = 12 if lod else 48
    path = [(-60+120*j/count, 26*math.sin(2*math.pi*j/count)) for j in range(count+1)]
    for j, ((x,y),(xx,yy)) in enumerate(zip(path, path[1:])):
        a,b,c,d = (x,y-26),(xx,yy-26),(xx,yy+26),(x,y+26)
        step = 48/count
        wall(a,b,15,204,window(j*step,(j+1)*step))
        wall(c,d,15,204,window(96-(j+1)*step,96-j*step))
        quad([(*p,204) for p in (a,b,c,d)], 3)
        if j == 0:
            wall(d,a,15,204,window(16,32))
        if j == count-1:
            wall(b,c,15,204,window(64,80))
    finish('双翼幕墙', tower)
    for sign in (-1,1):
        box(sign*30, -sign*24, 204, 28, 24, 5, 1, 3)
        if not lod:
            for j in range(5):
                box(sign*30, -sign*24+4*j-8, 207, 28.4, 1.6, 2, 0)
    if not lod:
        for j, (x,y) in enumerate(path):
            for sign in (-1,1):
                if j % 3 == 0:
                    box(x,y+sign*26,15,.65,.86,190,0)
        for (x,y),(xx,yy) in zip(path,path[1:]):
            for sign in (-1,1):
                offset = sign*26.55
                a,b = (x,y+offset),(xx,yy+offset)
                if sign == 1:
                    a,b = b,a
                for h in (15,78,141,202):
                    wall(a,b,h,h+2,2 if h == 202 else 0)
    finish('双冠与分层线', trim)
    assert len(vertices) < 65536
    key = 'lod' if lod else 'main'
    with (root / (key+'.bin')).open('wb') as out:
        out.write(struct.pack('<ii', len(vertices), len(indices)))
        for v in vertices:
            out.write(struct.pack('<12f', *v))
        out.write(struct.pack(f'<{len(indices)}H', *indices))
    print(key, len(vertices), len(indices)//3)

studio = group('04 预览摄影棚')
camera = bpy.data.cameras.new('正交')
scene.camera = cam = bpy.data.objects.new('相机', camera)
studio.objects.link(cam)
camera.type = 'ORTHO'
camera.clip_end = 1500
sun = bpy.data.lights.new('阳光', 'SUN')
lamp = bpy.data.objects.new('日照', sun)
studio.objects.link(lamp)
lamp.rotation_euler = (.65, -.55, -.3)
sun.angle = .15

def view(key, position, scale, night=False):
    cam.location = position
    cam.rotation_euler = (Vector((0,0,102))-cam.location).to_track_quat('-Z','Y').to_euler()
    camera.ortho_scale = scale
    sun.energy = .25 if night else 3
    sky.inputs[0].default_value = (.012,.026,.057,1) if night else (.53,.69,.86,1)
    strength.node.inputs[1].default_value = 4 if night else 0
    scene.render.filepath = str(root / (key+'.png'))
    bpy.ops.render.render(write_still=True)

view('aerial', (-150,-220,640), 245)
view('night', (-185,-420,175), 282, True)
view('day', (240,-420,275), 302)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'LJ1600.blend'), compress=True)
