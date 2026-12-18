"""在 Blender 后台构建「武林 · 天廊汇」（WL1200）商业综合体场景与游戏网格。米制，临街面朝 -Y。"""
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

material = bpy.data.materials.new('香槟金与银蓝商业幕墙')
material.use_nodes = True
tree = material.node_tree
shader = tree.nodes.get('Principled BSDF')


def texture(key, y):
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.location = (-1050, y)
    tex.image = bpy.data.images.load(str(root / f'WL1200_{key}.png'))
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
shader.inputs['Roughness'].default_value = .30
shader.inputs['Emission Color'].default_value = (1.0, .74, .42, 1)
illum = texture('i', -400)
# 预览同时模拟两类夜灯：随机暖光窗格（|i-192|>27）与常亮建筑灯带（0<i<=120）。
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
    0: (.04, .08, .91, .95),
    1: (.165, .205, .91, .95),
    2: (.29, .33, .91, .95),
    3: (.415, .455, .91, .95),
    5: (.665, .705, .955, .980),          # 广场暖灰花岗岩
    6: (.79, .83, .955, .980),            # 绿篱与草坪
    7: (912/1024, 944/1024, .955, .980),  # 玫红花卉
    8: (.79, .83, .880, .905),            # 深色花坛土
    9: (912/1024, 944/1024, .880, .905),  # 金黄花卉
    10: (.665, .705, .880, .905),         # 常亮香槟金灯带
    11: (976/1024, 1008/1024, .900, .960),# 喷泉水池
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


def podium_uv(floor_lo, floor_hi, col_lo=0, col_hi=12, flip=False):
    """采样第 4 列 6 层商业裙房与连廊玻璃（floor 0=1F 底, 6=6F 顶）。"""
    u0, u1 = (516 + col_lo*10)/1024, (516 + col_hi*10)/1024
    if flip:
        u0, u1 = u1, u0
    v0 = 1 - (138 - floor_lo*22)/1024
    v1 = 1 - (138 - floor_hi*22)/1024
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def tower_uv(col_lo, col_hi, row_lo, row_hi, flip=False):
    """采样下方 32 层塔楼幕墙（row 0=底层, 32=顶层）。"""
    u0, u1 = (32 + col_lo*10)/1024, (32 + col_hi*10)/1024
    if flip:
        u0, u1 = u1, u0
    v0, v1 = (row_lo*27)/1024, (row_hi*27)/1024
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def curtain_block(x, y, z0, height, width, depth, uv_x, uv_y, roof=3, segs_x=1, segs_y=1):
    """按面分段贴图的长方体幕墙，避免大跨度单面重复。"""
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
    """阶梯石材花坛 + 香槟金压顶 + 绿篱与花带。"""
    box(x, y, z, width, depth, .46, 0, 8)
    box(x, y, z+.42, width+.24, depth+.24, .12, 2, 8)
    box(x, y, z+.54, width-.8, depth-.8, .24, 6)
    box(x, y, z+.78, max(1.6, width-2.6), max(1.4, depth-2.2), .16, flower)


def terrace_garden(x, y, z, width, depth, flower):
    """裙房屋面退台花园：石材围边 + 大面积绿地 + 居中花带。"""
    box(x, y, z, width, depth, .40, 0, 6)
    box(x, y, z+.36, width+.24, depth+.24, .10, 2, 6)
    box(x, y, z+.46, width-1.2, depth-1.2, .14, 6)
    box(x, y, z+.60, width*.46, min(2.8, depth*.32), .20, flower)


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
    base = group('90 远景' if lod else '01 广场与商业裙房')
    base.hide_render = base.hide_viewport = lod
    towers = base if lod else group('02 错落双塔')
    bridge = base if lod else group('03 空中连廊与灯冠')

    # 127x127 广场地基与 1-4F 巨型商业裙房（退线留出 19.5 米临街大广场）。
    box(0, 0, 0, 127, 127, .18, 5)
    curtain_block(
        0, 4, .18, 18.0, 116, 96,
        uv_x=lambda j, rev: podium_uv(0, 4, flip=(j % 2 == 1)),
        uv_y=lambda j, rev: podium_uv(0, 4, flip=(j % 2 == 1)),
        roof=3, segs_x=1 if lod else 3, segs_y=1 if lod else 2,
    )
    # 5-6F 左右退台商业翼楼，中间留出屋面中庭与前广场观景露台。
    for sign in (-1, 1):
        curtain_block(
            sign*32, 8, 18.18, 9.0, 46, 78,
            uv_x=lambda j, rev, s=sign: podium_uv(4, 6, flip=(s > 0)),
            uv_y=lambda j, rev, s=sign: podium_uv(4, 6, flip=(j % 2 == 1)),
            roof=3, segs_x=1, segs_y=1 if lod else 2,
        )

    if not lod:
        # 商业裙房水平香槟金腰线与石材檐口。
        for z in (4.6, 9.1, 13.6, 17.85):
            box(0, 4, z, 117.2, 97.2, .48, 0 if z != 17.85 else 2, 3)
        for sign in (-1, 1):
            for z in (22.6, 26.85):
                box(sign*32, 8, z, 47.0, 79.0, .44, 0 if z != 26.85 else 2, 3)
            # 1-4F 前后与左右香槟金竖向壁柱。
            for x in range(-56, 57, 8):
                box(x, 4 + sign*48.2, .18, .48, .56, 18.0, 2)
            for y in range(-40, 49, 8):
                box(sign*58.2, y, .18, .56, .48, 18.0, 2)

        # 中央三层挑空玻璃主入口 + 36 米大跨度香槟金雨棚（含常亮暖金灯带）。
        box(0, -44.5, .18, 30, 1.0, 13.5, 1)
        wall((-13.8, -45.05), (13.8, -45.05), .45, 13.1, podium_uv(0, 3, 1, 11))
        box(0, -48.4, 6.2, 36, 8.4, .65, 2)
        box(0, -52.65, 6.38, 35.6, .18, .26, 10)  # 雨棚前缘暖金灯带
        for x in (-15, -9, -3, 3, 9, 15):
            box(x, -51.6, .18, .72, .72, 6.02, 0)

        # 前广场中央喷泉水池（7.8x7.8 米阶梯石池 + 镜面水体，与雨棚留出 2 米步行通廊）。
        box(0, -58.5, .18, 7.8, 7.8, .42, 0, 11)
        box(0, -58.5, .52, 8.2, 8.2, .12, 2, 11)
        box(0, -58.5, .18, 6.8, 6.8, .58, 11)

        # 前广场对称 4 座阶梯花坛 + 入口两侧花钵台座 + 背街两侧花坛 + 裙房露台花园。
        for sign in (-1, 1):
            planter(sign*23.5, -58.5, .18, 18.0, 4.6, 7)
            planter(sign*48.5, -58.5, .18, 18.0, 4.6, 9)
            box(sign*19.5, -50.2, .18, 2.0, 2.0, .48, 0, 8)
            box(sign*19.5, -50.2, .62, 2.2, 2.2, .12, 2, 8)
            planter(sign*38.5, 58.2, .18, 28.0, 4.8, 9 if sign > 0 else 7)
            terrace_garden(sign*32, -37.2, 18.18, 32.0, 9.2, 7 if sign < 0 else 9)
        terrace_garden(0, -24.5, 18.18, 15.0, 22.0, 9)
    else:
        for sign in (-1, 1):
            box(sign*32, -37.2, 18.2, 32.0, 9.2, .5, 6)
        box(0, -24.5, 18.2, 15.0, 22.0, .5, 6)
        box(0, -58.5, .18, 7.8, 7.8, .55, 11)
    finish('广场与商业裙房', base)

    # 错落双塔：西主塔 152 米（28 层退台 + 8 米发光楼冠），东副塔 122 米（21 层退台 + 8 米发光楼冠）。
    # 西主塔（X = -32, Y = +10）
    curtain_block(
        -32, 10, 27.18, 84.82, 36, 34,
        uv_x=lambda j, rev: tower_uv(0 if not rev else 48, 24 if not rev else 72, 0, 20),
        uv_y=lambda j, rev: tower_uv(24 if not rev else 72, 48 if not rev else 96, 0, 20),
        roof=3,
    )
    curtain_block(
        -32, 10, 112.0, 32.0, 32, 30,
        uv_x=lambda j, rev: tower_uv(12 if not rev else 60, 36 if not rev else 84, 20, 30),
        uv_y=lambda j, rev: tower_uv(36 if not rev else 84, 60 if not rev else 96, 20, 30),
        roof=3,
    )
    # 东副塔（X = +32, Y = +10）
    curtain_block(
        32, 10, 27.18, 68.82, 34, 32,
        uv_x=lambda j, rev: tower_uv(48 if not rev else 0, 72 if not rev else 24, 2, 18),
        uv_y=lambda j, rev: tower_uv(72 if not rev else 24, 96 if not rev else 48, 2, 18),
        roof=3,
    )
    curtain_block(
        32, 10, 96.0, 18.0, 30, 28,
        uv_x=lambda j, rev: tower_uv(20 if not rev else 56, 44 if not rev else 80, 18, 24),
        uv_y=lambda j, rev: tower_uv(44 if not rev else 72, 68 if not rev else 96, 18, 24),
        roof=3,
    )
    if not lod:
        # 双塔香槟金竖向主肋与避难/退台分层腰线。
        for tx, tw, td, h1, h2 in ((-32, 36, 34, 112, 144), (32, 34, 32, 96, 114)):
            for z in (55, 83, h1 - .8):
                box(tx, 10, z, tw+1.1, td+1.1, 1.2, 0, 3)
            box(tx, 10, h2 - 1.0, tw-3.0, td-3.0, 1.1, 2, 3)
            # 塔身四角与中线竖向香槟金立柱（低段 + 退台高段）
            for dx in (-tw/2, -tw/6, tw/6, tw/2):
                for sy in (-1, 1):
                    box(tx+dx, 10+sy*(td/2+.18), 27.18, .55, .55, h1-27.18, 2)
            for dy in (-td/6, td/6):
                for sx in (-1, 1):
                    box(tx+sx*(tw/2+.18), 10+dy, 27.18, .55, .55, h1-27.18, 2)
            uw, ud = tw - 4, td - 4
            for dx in (-uw/2, 0, uw/2):
                for sy in (-1, 1):
                    box(tx+dx, 10+sy*(ud/2+.16), h1, .50, .50, h2-h1, 2)
            for sx in (-1, 1):
                box(tx+sx*(uw/2+.16), 10, h1, .50, .50, h2-h1, 2)
    finish('错落双塔', towers)

    # 标志性双层玻璃空中连廊（高空 Z=68..79m，裙房中庭 Z=19.5..26.5m）与双塔香槟金发光楼冠。
    # 高空观景连廊（净跨西塔东缘 X=-14 至东塔西缘 X=+15）
    curtain_block(
        .5, 10, 68.0, 11.0, 30.0, 12.0,
        uv_x=lambda j, rev: podium_uv(1, 3, flip=rev),
        uv_y=lambda j, rev: podium_uv(1, 3, 2, 8),
        roof=3, segs_x=1 if lod else 2,
    )
    # 底层中庭商业连廊（连接 5-6F 左右商业翼楼 X=-9..+9）
    curtain_block(
        0, 4, 19.5, 7.0, 20.0, 12.0,
        uv_x=lambda j, rev: podium_uv(4, 6, 1, 11, flip=rev),
        uv_y=lambda j, rev: podium_uv(4, 6, 3, 9),
        roof=3,
    )
    # 双塔顶冠（西塔 144->152m，东塔 114->122m）
    for tx, cw, cd, base_z in ((-32, 30, 28, 144.0), (32, 28, 26, 114.0)):
        box(tx, 10, base_z, cw-4, cd-4, 5.2, 1, 3)          # 屋顶设备核心
        box(tx, 10, base_z+5.8, cw, cd, 2.2, 2, 3)          # 悬浮香槟金冠檐
        box(tx, 10, base_z+5.2, cw-.4, cd-.4, .65, 10, 3)   # 环绕常亮暖金灯环
        if not lod:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    box(tx+sx*(cw/2-.9), 10+sy*(cd/2-.9), base_z, 1.4, 1.4, 5.8, 2)
    if not lod:
        # 高空连廊上下香槟金桁架梁与连续常亮暖金灯带（屋顶保持屋面灰 3）。
        box(.5, 10, 67.1, 30.4, 12.6, .95, 2, 3)
        box(.5, 10, 79.0, 30.4, 12.6, .95, 2, 3)
        box(.5, 10, 66.65, 30.0, 12.9, .45, 10, 3)
        box(.5, 10, 79.95, 30.0, 12.9, .45, 10, 3)
        for x in (-10, -3, 4, 11):
            for sy in (-1, 1):
                box(x, 10+sy*6.15, 68.0, .55, .45, 11.0, 2)
        # 底层中庭连廊上下金边与灯带。
        box(0, 4, 18.9, 20.4, 12.5, .62, 2, 3)
        box(0, 4, 26.5, 20.4, 12.5, .62, 2, 3)
        box(0, 4, 18.55, 20.0, 12.7, .35, 10, 3)
    finish('空中连廊与灯冠', bridge)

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
lamp.rotation_euler = (.62, -.52, -.32)
sun.angle = .14


def view(key, position, scale, night=False):
    cam.location = position
    cam.rotation_euler = (Vector((0, 0, 70)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    camera.ortho_scale = scale
    sun.energy = .22 if night else 3.1
    sky.inputs[0].default_value = (.012, .024, .052, 1) if night else (.56, .71, .87, 1)
    strength.node.inputs[1].default_value = 3.8 if night else 0
    scene.render.filepath = str(root / (key + '.png'))
    bpy.ops.render.render(write_still=True)


view('aerial', (-160, -230, 560), 235)
view('night', (-195, -420, 155), 255, True)
view('day', (225, -420, 215), 265)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'WL1200.blend'), compress=True)
