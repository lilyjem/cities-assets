"""在 Blender 后台构建「钱塘 · 澄光智造厂」（QT1200）无污染透明工厂场景与游戏网格。米制，临街面朝 -Y。"""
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
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.color_mode = 'RGB'
scene.render.use_persistent_data = True
scene.world = bpy.data.worlds.new('天空')
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get('Background')

material = bpy.data.materials.new('珍珠白拉丝铝与透明玻璃工厂')
material.use_nodes = True
tree = material.node_tree
shader = tree.nodes.get('Principled BSDF')


def texture(key, y):
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.location = (-1050, y)
    tex.image = bpy.data.images.load(str(root / f'QT1200_{key}.png'))
    if key != 'd':
        tex.image.colorspace_settings.name = 'Non-Color'
    tex.image.pack()
    return tex.outputs[0]


def math_node(op, a, b, x, y=-400):
    node = tree.nodes.new('ShaderNodeMath')
    node.operation = op
    node.location = (x, y)
    if isinstance(a, (int, float)):
        node.inputs[0].default_value = a
    else:
        tree.links.new(a, node.inputs[0])
    if isinstance(b, (int, float)):
        node.inputs[1].default_value = b
    else:
        tree.links.new(b, node.inputs[1])
    return node.outputs[0]


tree.links.new(texture('d', 450), shader.inputs['Base Color'])
tree.links.new(texture('s', 100), shader.inputs['Metallic'])
shader.inputs['Roughness'].default_value = .28
shader.inputs['Emission Color'].default_value = (1.0, .86, .66, 1)
illum = texture('i', -400)
win_glow = math_node('GREATER_THAN', math_node('ABSOLUTE', math_node('SUBTRACT', illum, 192/255, -750), 0, -550), .108, -350)
strip_glow = math_node('LESS_THAN', illum, 122/255, -550, -600)
any_glow = math_node('MAXIMUM', win_glow, strip_glow, -200, -450)
strength = math_node('MULTIPLY', any_glow, 0, -40, -450)
tree.links.new(strength, shader.inputs['Emission Strength'])


def group(name):
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    return collection


SWATCH_UV = {
    0: (.04, .08, .91, .95),               # 珍珠白拉丝银铝
    1: (.165, .205, .91, .95),             # 深炭灰结构钢
    2: (.29, .33, .91, .95),               # 暖枫木内饰
    3: (.415, .455, .91, .95),             # 洁净银灰屋面
    4: (516/1024, 636/1024, 1-138/1024, 1-6/1024),  # 屋顶光伏阵列
    5: (.665, .705, .955, .980),           # 石材广场地砖
    6: (.79, .83, .955, .980),             # 绿篱与草坪
    7: (912/1024, 944/1024, .955, .980),   # 玫红花卉
    8: (.79, .83, .880, .905),             # 深色花坛土
    9: (912/1024, 944/1024, .880, .905),   # 金黄花卉
    10: (.665, .705, .880, .905),          # 常亮冷象牙白灯带
    11: (976/1024, 1008/1024, .900, .960), # 镜面水庭水池
}


def quad(points, paint):
    if isinstance(paint, int):
        u0, u1, v0, v1 = SWATCH_UV[paint]
        paint = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    faces.append((points, paint))


def wall(a, b, low, high, paint):
    quad([(*a, low), (*b, low), (*b, high), (*a, high)], paint)


def box(x, y, z, width, depth, height, paint, roof=None):
    corners = [(x+i*width/2, y+j*depth/2) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    for a, b in zip(corners, corners[1:]+corners[:1]):
        wall(a, b, z, z+height, paint)
    quad([(*p, z+height) for p in corners], paint if roof is None else roof)
    quad([(*p, z) for p in reversed(corners)], paint)


def cylinder(cx, cy, z0, height, radius, sides, wall_uv_fn, roof=0, bottom=0):
    """偶数边正棱柱（外向 CCW，顶底按双扇面组成无退化四边形）。"""
    assert sides % 2 == 0 and sides >= 6
    ring = [(cx + radius*math.cos(2*math.pi*k/sides), cy + radius*math.sin(2*math.pi*k/sides))
            for k in range(sides)]
    for k in range(sides):
        a, b = ring[k], ring[(k+1) % sides]
        wall(a, b, z0, z0+height, wall_uv_fn(k, sides))
    top_c = (cx, cy, z0+height)
    bot_c = (cx, cy, z0)
    for k in range(0, sides, 2):
        p0, p1, p2 = ring[k], ring[k+1], ring[(k+2) % sides]
        quad([top_c, (*p0, z0+height), (*p1, z0+height), (*p2, z0+height)], roof)
        quad([bot_c, (*p2, z0), (*p1, z0), (*p0, z0)], bottom)


def tower_glass_uv(u_frac0, u_frac1, tier_lo=0, tier_hi=12):
    """采样中区 12 层圆柱玻璃展示塔贴图（y=160..591 -> v=432/1024..864/1024）。"""
    u0 = (32 + 960*u_frac0)/1024
    u1 = (32 + 960*u_frac1)/1024
    v0 = (432 + tier_lo*36)/1024
    v1 = (432 + tier_hi*36)/1024
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def hall_glass_uv(col_lo, col_hi, floor_lo, floor_hi, flip=False):
    """采样下区 4 层双倍层高透明装配大厅玻璃（y=592..1023 -> v=0..432/1024）。"""
    u0, u1 = (32 + col_lo*20)/1024, (32 + col_hi*20)/1024
    if flip:
        u0, u1 = u1, u0
    v0, v1 = (floor_lo*108)/1024, (floor_hi*108)/1024
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def curtain_block(x, y, z0, height, width, depth, uv_x, uv_y, roof=3, segs_x=1, segs_y=1):
    hx, hy = width/2, depth/2
    corners = [(x-hx, y-hy), (x+hx, y-hy), (x+hx, y+hy), (x-hx, y+hy)]
    sides = [
        (segs_x, 'x', y-hy, False, uv_x),
        (segs_y, 'y', x+hx, False, uv_y),
        (segs_x, 'x', y+hy, True, uv_x),
        (segs_y, 'y', x-hx, True, uv_y),
    ]
    for segs, axis, fixed, rev, uv_fn in sides:
        span = width if axis == 'x' else depth
        center = x if axis == 'x' else y
        for j in range(segs):
            p0, p1 = -span/2 + span*j/segs, -span/2 + span*(j+1)/segs
            if rev:
                p0, p1 = -p0, -p1
            a = (center+p0, fixed) if axis == 'x' else (fixed, center+p0)
            b = (center+p1, fixed) if axis == 'x' else (fixed, center+p1)
            wall(a, b, z0, z0+height, uv_fn(j, rev))
    quad([(*p, z0+height) for p in corners], roof)
    quad([(*p, z0) for p in reversed(corners)], roof)


def planter(x, y, z, width, depth, flower):
    box(x, y, z, width, depth, .46, 0, 8)
    box(x, y, z+.42, width+.24, depth+.24, .12, 2, 8)
    box(x, y, z+.54, width-.8, depth-.8, .24, 6)
    box(x, y, z+.78, max(1.6, width-2.6), max(1.4, depth-2.2), .16, flower)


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
        indices.extend(len(vertices)+j for j in reversed(tri.loops[:]))
    for loop in mesh.loops:
        def unity(v):
            return -v.x, v.z, -v.y
        vertices.append((*unity(mesh.vertices[loop.vertex_index].co), *unity(loop.normal),
                         *unity(loop.tangent), -loop.bitangent_sign, *uv.data[loop.index].uv))
    faces.clear()


for lod in (False, True):
    faces, vertices, indices = [], [], []
    hall = group('90 远景' if lod else '01 透明主车间与展廊')
    hall.hide_render = hall.hide_viewport = lod
    tower_grp = hall if lod else group('02 澄光玻璃成品塔')
    park = hall if lod else group('03 水庭广场与光伏屋面')

    # 127x127 公园式石材基座。
    box(0, 0, 0, 127, 127, .18, 5)

    # 1) 透明装配主大厅（X=-16..+60, Y=-30..+52, Z=0.18..24.18，4 层双倍层高通透玻璃）。
    curtain_block(
        22, 11, .18, 24.0, 76, 82,
        uv_x=lambda j, rev: hall_glass_uv(0 if j == 0 else 24, 24 if j == 0 else 48, 0, 4, flip=rev),
        uv_y=lambda j, rev: hall_glass_uv(0 if j == 0 else 24, 24 if j == 0 else 48, 0, 4, flip=rev),
        roof=3, segs_x=1 if lod else 2, segs_y=1 if lod else 2,
    )
    # 主大厅标志性大挑檐珍珠白屋面（向四周悬挑 3 米）+ 底部暖枫木吊顶与灯槽。
    box(22, 11, 24.18, 82, 88, 1.5, 0, 3)
    if not lod:
        box(22, 11, 23.72, 81.6, 87.6, .46, 10, 3)  # 大挑檐底部一圈常亮冷白灯槽
        box(22, 11, 23.45, 79.0, 85.0, .28, 2)      # 暖枫木吊顶衬底
        # 主大厅四周洁白纤细立柱与水平楼层纤细铝条。
        for z in (6.1, 12.1, 18.1):
            box(22, 11, z, 76.6, 82.6, .34, 0, 3)
        for x in range(-14, 59, 8):
            for sy in (-1, 1):
                box(x, 11 + sy*41.2, .18, .44, .52, 23.5, 0)
        for y in range(-28, 51, 8):
            for sx in (-1, 1):
                box(22 + sx*38.2, y, .18, .52, .44, 23.5, 0)

    # 2) 西侧研发展廊翼楼（X=-56..-16, Y=-2..+46, Z=0.18..16.68，3 层玻璃展廊）。
    curtain_block(
        -36, 22, .18, 16.5, 40, 48,
        uv_x=lambda j, rev: hall_glass_uv(8, 32, 0, 3, flip=rev),
        uv_y=lambda j, rev: hall_glass_uv(16, 40, 0, 3, flip=rev),
        roof=3,
    )
    box(-36, 22, 16.68, 44.5, 52.5, 1.25, 0, 3)
    if not lod:
        box(-36, 22, 16.28, 44.1, 52.1, .40, 10, 3)
        for z in (5.6, 11.1):
            box(-36, 22, z, 40.5, 48.5, .30, 0, 3)
        # 临街入口悬挑玻璃银白雨棚（X=-10..+24, Y=-30..-39, Z=6.2）+ 暖枫木吊顶与发光前缘。
        box(7, -34.5, 6.2, 34, 9.2, .58, 0)
        box(7, -34.5, 5.95, 33.4, 8.6, .25, 2)
        box(7, -39.18, 6.36, 33.6, .18, .26, 10)
        for x in (-8, 0, 14, 22):
            box(x, -38.0, .18, .58, .58, 5.80, 0)
        # 背街洁净货运装卸雨棚（X=+6..+54, Y=+52..+57.5, Z=5.2，供货车整洁进出）。
        box(30, 54.8, 5.2, 48, 5.6, .55, 0)
        box(30, 52.1, .18, 44, .4, 4.8, 1)  # 4 组洁净深灰货运门背景
        for x in (8, 22, 36, 52):
            box(x, 57.2, .18, .48, .48, 5.02, 0)
    finish('透明主车间与展廊', hall)

    # 3) 标志性 48 米高「澄光圆柱玻璃成品展示塔」（X=-38, Y=-28, R=11.5m）+ 高架玻璃传送连廊！
    sides = 12 if lod else 24
    cylinder(
        -38, -28, .18, 45.2, 11.5, sides,
        wall_uv_fn=lambda k, n: tower_glass_uv(k/n, (k+1)/n, 0, 12),
        roof=3, bottom=0,
    )
    # 悬浮圆柱冠檐（R=13.2m）+ 环绕常亮灯环（总高 48.0m）。
    cylinder(-38, -28, 45.9, 2.1, 13.2, sides, lambda k, n: SWATCH_UV[0][:2] and [(SWATCH_UV[0][0], SWATCH_UV[0][2]), (SWATCH_UV[0][1], SWATCH_UV[0][2]), (SWATCH_UV[0][1], SWATCH_UV[0][3]), (SWATCH_UV[0][0], SWATCH_UV[0][3])], roof=3)
    cylinder(-38, -28, 45.2, .72, 12.6, sides, lambda k, n: [(SWATCH_UV[10][0], SWATCH_UV[10][2]), (SWATCH_UV[10][1], SWATCH_UV[10][2]), (SWATCH_UV[10][1], SWATCH_UV[10][3]), (SWATCH_UV[10][0], SWATCH_UV[10][3])], roof=3)
    # 连接玻璃塔与透明主车间的高架全景玻璃传送连廊（X=-27..-15, Y=-24, Z=9..16m）。
    curtain_block(
        -21, -24, 9.2, 6.8, 13.0, 7.6,
        uv_x=lambda j, rev: tower_glass_uv(0.1, 0.4, 2, 4),
        uv_y=lambda j, rev: tower_glass_uv(0.1, 0.3, 2, 4),
        roof=3,
    )
    if not lod:
        # 玻璃塔基座石环与四条高空银铝加强环。
        cylinder(-38, -28, .18, 1.0, 12.2, sides, lambda k, n: [(SWATCH_UV[0][0], SWATCH_UV[0][2]), (SWATCH_UV[0][1], SWATCH_UV[0][2]), (SWATCH_UV[0][1], SWATCH_UV[0][3]), (SWATCH_UV[0][0], SWATCH_UV[0][3])], roof=0)
        for rz in (12.0, 24.0, 36.0):
            cylinder(-38, -28, rz, .42, 11.85, sides, lambda k, n: [(SWATCH_UV[0][0], SWATCH_UV[0][2]), (SWATCH_UV[0][1], SWATCH_UV[0][2]), (SWATCH_UV[0][1], SWATCH_UV[0][3]), (SWATCH_UV[0][0], SWATCH_UV[0][3])], roof=3)
        # 玻璃传送连廊上下银边与常亮灯带。
        box(-21, -24, 8.65, 13.4, 8.1, .55, 0, 3)
        box(-21, -24, 16.0, 13.4, 8.1, .55, 0, 3)
        box(-21, -24, 8.35, 13.0, 8.3, .30, 10, 3)
    finish('澄光玻璃成品塔', tower_grp)

    # 4) 镜面水庭、屋顶深蓝光伏阵列与公园式花坛广场。
    # 前西侧环绕玻璃塔的大尺度镜面水庭（X=-58..-17, Y=-56..-8）。
    box(-37.5, -32, .18, 41.0, 48.0, .38, 0, 11)
    box(-37.5, -32, .18, 39.6, 46.6, .46, 11)
    # 跨越水庭正对圆柱玻璃塔的石材景观步桥。
    box(-38, -48.5, .18, 6.4, 16.0, .62, 5)
    # 主车间与展廊屋顶整齐排列的深蓝光伏方阵（远近景均可见，零污染绿色能源地标）。
    for py in (-14, 10, 34):
        box(22, py, 25.68, 62.0, 16.0, .48, 1, 4)
    for py in (10, 32):
        box(-36, py, 17.93, 30.0, 14.0, .44, 1, 4)
    if not lod:
        # 前东侧公园阶梯花坛与绿地小花园。
        planter(5, -55.5, .18, 22.0, 4.8, 7)
        planter(36, -55.5, .18, 24.0, 4.8, 9)
        box(52.5, -40.5, .18, 15.0, 13.0, .42, 0, 6)
        box(52.5, -40.5, .52, 15.2, 13.2, .10, 2, 6)
        box(52.5, -40.5, .62, 13.6, 11.6, .16, 6)
        box(52.5, -40.5, .78, 6.4, 3.0, .18, 7)
        # 入口与水桥两侧花钵石座。
        for sx in (-12.5, 26.5):
            box(sx, -39.5, .18, 2.0, 2.0, .48, 0, 8)
            box(sx, -39.5, .62, 2.2, 2.2, .12, 2, 8)
        # 背街西侧绿化带花坛（柔和遮挡后勤区）。
        planter(-35, 57.5, .18, 36.0, 5.0, 7)
    else:
        box(21, -54.5, .18, 56.0, 5.2, .55, 6)
        box(-35, 57.5, .18, 36.0, 5.0, .55, 6)
    finish('水庭广场与光伏屋面', park)

    assert len(vertices) < 65536
    key = 'lod' if lod else 'main'
    with (root / (key + '.bin')).open('wb') as out:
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
lamp.rotation_euler = (.62, -.50, -.35)
sun.angle = .14


def view(key, position, scale, night=False):
    cam.location = position
    cam.rotation_euler = (Vector((0, 0, 22)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    camera.ortho_scale = scale
    sun.energy = .22 if night else 3.2
    sky.inputs[0].default_value = (.012, .024, .052, 1) if night else (.58, .73, .89, 1)
    strength.node.inputs[1].default_value = 3.8 if night else 0
    scene.render.filepath = str(root / (key + '.png'))
    bpy.ops.render.render(write_still=True)


view('aerial', (-170, -240, 440), 215)
view('night', (-220, -340, 145), 205, True)
view('day', (-210, -340, 165), 205)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'QT1200.blend'), compress=True)
