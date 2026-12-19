"""在 Blender 后台构建「钱江 · 潮门中心」（QJ2000）超高层 CBD 办公地标场景与游戏网格。

米制，临街面朝 -Y（导出至 Unity 朝 +Z）。高还原 SOM 双翼流线悬挑拱门塔楼：
- 对称弧面展翼双塔（总高 260 米），顶部斜向飞翼塔冠 + 竖向拉丝银钛肋条 + 夜间「H」形常亮珠光灯轮廓；
- 中央 45 米净跨、52 米净高月门抛物线钢结构巨拱与高空生态玻璃中庭天桥；
- 退台弧翼双层挑空金融大堂裙房 + 屋面弧形木石露台；
- 全新现代主义市民广场：潮涌镜面水廊、4 座流线弧形微地形草坪绿岛、溪石镶边与门户环形雕塑（完全区别于前作矩形花坛）。
"""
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
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.color_mode = 'RGB'
scene.render.use_persistent_data = True
scene.world = bpy.data.worlds.new('天空')
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get('Background')

material = bpy.data.materials.new('钱江潮门金属与冷蓝玻璃幕墙')
material.use_nodes = True
tree = material.node_tree
shader = tree.nodes.get('Principled BSDF')


def texture(key, y):
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.location = (-1050, y)
    tex.image = bpy.data.images.load(str(root / f'QJ2000_{key}.png'))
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
shader.inputs['Emission Color'].default_value = (.92, .95, 1.0, 1)
illum = texture('i', -400)
# 预览同时模拟两类夜灯：随机办公亮灯（|i-192|>27）与常亮珠光灯带（0<i<=120）。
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
    0: (.04, .08, .91, .95),               # 银白石灰华与幕墙石材
    1: (.165, .205, .91, .95),             # 玄武深灰结构钢与基座
    2: (.29, .33, .91, .95),               # 拉丝钛银钢拱框与竖肋
    3: (.415, .455, .91, .95),             # 屋面设备百叶与深灰顶盖
    5: (.665, .705, .955, .980),           # 浅银石英花岗岩铺装
    6: (.79, .83, .955, .980),             # 绿岛草坪
    7: (912/1024, 944/1024, .955, .980),   # 冷调薰衣草蓝观赏草
    8: (.79, .83, .880, .905),             # 浅灰溪石砾边
    9: (912/1024, 944/1024, .880, .905),   # 暖木平台与坐凳板材
    10: (.665, .705, .880, .905),          # 常亮珠光建筑灯带（i=104）
    11: (976/1024, 1008/1024, .900, .960), # 深玄武镜面水池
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


def ring_prism(cx, cy, z0, height, r, sides, paint, roof=None):
    """正多边形棱柱（sides 须为 4 的倍数，如 8/12），面片全为外法线凸四边形。"""
    assert sides % 4 == 0
    pts = [(cx + r*math.cos(2*math.pi*k/sides), cy + r*math.sin(2*math.pi*k/sides)) for k in range(sides)]
    for k in range(sides):
        wall(pts[k], pts[(k+1) % sides], z0, z0+height, paint)
    top = paint if roof is None else roof
    r_in = r * .08
    inner = [(cx + r_in*math.cos(2*math.pi*k/sides), cy + r_in*math.sin(2*math.pi*k/sides)) for k in range(sides)]
    for k in range(sides):
        k1 = (k + 1) % sides
        quad([(*pts[k], z0+height), (*pts[k1], z0+height), (*inner[k1], z0+height), (*inner[k], z0+height)], top)
        quad([(*pts[k1], z0), (*pts[k], z0), (*inner[k], z0), (*inner[k1], z0)], paint)
    q_in = [inner[i] for i in (0, sides // 4, sides // 2, 3 * sides // 4)]
    quad([(*p, z0+height) for p in q_in], top)
    quad([(*p, z0) for p in reversed(q_in)], paint)


def strip_prism(left_pts, right_pts, z0, z1, wall_paint, top_paint, end_paint=None):
    """沿任意曲线中心线左右边界点列放样实体条带，顶/底/四面全为正外法线凸四边形。

    要求从 left[0] -> left[1] 方向看，right 点位于左侧（即 [L_i, L_{i+1}, R_{i+1}, R_i] 呈 CCW）。
    """
    n = len(left_pts) - 1
    assert n >= 1 and len(right_pts) == n + 1
    ep = wall_paint if end_paint is None else end_paint
    for i in range(n):
        l0, l1 = left_pts[i], left_pts[i+1]
        r0, r1 = right_pts[i], right_pts[i+1]
        # 检查 2D 有向面积确认 CCW，必要时自动修正不会影响条带邻接。
        area = (l1[0]-l0[0])*(r0[1]-l0[1]) - (l1[1]-l0[1])*(r0[0]-l0[0])
        if area < 0:
            l0, l1, r0, r1 = r0, r1, l0, l1
        h0 = z0[i] if isinstance(z0, list) else z0
        h1 = z0[i+1] if isinstance(z0, list) else z0
        t0 = z1[i] if isinstance(z1, list) else z1
        t1 = z1[i+1] if isinstance(z1, list) else z1
        # 左侧壁（朝外）、右侧壁（朝外）
        quad([(*l0, h0), (*l1, h1), (*l1, t1), (*l0, t0)], wall_paint)
        quad([(*r1, h1), (*r0, h0), (*r0, t0), (*r1, t1)], wall_paint)
        # 顶面（+Z）、底面（-Z）
        quad([(*l0, t0), (*l1, t1), (*r1, t1), (*r0, t0)], top_paint)
        quad([(*l0, h0), (*r0, h0), (*r1, h1), (*l1, h1)], wall_paint)
    # 两端封口（检查首尾局部方向确保外法线）
    a0 = (left_pts[1][0]-left_pts[0][0])*(right_pts[0][1]-left_pts[0][1]) - (left_pts[1][1]-left_pts[0][1])*(right_pts[0][0]-left_pts[0][0])
    s_l0, s_r0 = (left_pts[0], right_pts[0]) if a0 >= 0 else (right_pts[0], left_pts[0])
    h0 = z0[0] if isinstance(z0, list) else z0
    t0 = z1[0] if isinstance(z1, list) else z1
    quad([(*s_r0, h0), (*s_l0, h0), (*s_l0, t0), (*s_r0, t0)], ep)

    an = (left_pts[-1][0]-left_pts[-2][0])*(right_pts[-2][1]-left_pts[-2][1]) - (left_pts[-1][1]-left_pts[-2][1])*(right_pts[-2][0]-left_pts[-2][0])
    e_l, e_r = (left_pts[-1], right_pts[-1]) if an >= 0 else (right_pts[-1], left_pts[-1])
    hn = z0[-1] if isinstance(z0, list) else z0
    tn = z1[-1] if isinstance(z1, list) else z1
    quad([(*e_l, hn), (*e_r, hn), (*e_r, tn), (*e_l, tn)], ep)


def arc_tube(pts_xz, y_center, width_y, half_thick_r, paint):
    """在 XZ 平面沿着分段点列放样立体弧形结构梁（横截面为矩形），完全封闭。"""
    n = len(pts_xz) - 1
    y0, y1 = y_center - width_y / 2, y_center + width_y / 2
    in_pts, out_pts = [], []
    for k, (px, pz) in enumerate(pts_xz):
        if k == 0:
            tx, tz = pts_xz[1][0] - px, pts_xz[1][1] - pz
        elif k == n:
            tx, tz = px - pts_xz[n-1][0], pz - pts_xz[n-1][1]
        else:
            tx, tz = pts_xz[k+1][0] - pts_xz[k-1][0], pts_xz[k+1][1] - pts_xz[k-1][1]
        L = math.hypot(tx, tz) or 1.0
        # 切向 (-T) 右侧径向朝外：对于自 -X 向 +X 上弯弧，(-tz, tx) 指向外上方。
        nx, nz = -tz / L, tx / L
        out_pts.append((px + nx * half_thick_r, pz + nz * half_thick_r))
        in_pts.append((px - nx * half_thick_r, pz - nz * half_thick_r))
    for k in range(n):
        ix0, iz0 = in_pts[k]
        ix1, iz1 = in_pts[k+1]
        ox0, oz0 = out_pts[k]
        ox1, oz1 = out_pts[k+1]
        # 校验 XZ 断面手性：希望 [in0, in1, out1, out0] 指向 -Y（正面）。
        cross_y = (ix1 - ix0) * (oz0 - iz0) - (iz1 - iz0) * (ox0 - ix0)
        if cross_y > 0:
            # Blender 中 (X, 0, Z) × (0, 0, 1) -> -Y 对应 cross_xz = dx*dz2 - dz*dx2 < 0（因为 +Z × +X = +Y，+X × +Z = -Y）。
            quad([(ix0, y0, iz0), (ox0, y0, oz0), (ox1, y0, oz1), (ix1, y0, iz1)], paint)
            quad([(ix0, y1, iz0), (ix1, y1, iz1), (ox1, y1, oz1), (ox0, y1, oz0)], paint)
            quad([(ox0, y0, oz0), (ox0, y1, oz0), (ox1, y1, oz1), (ox1, y0, oz1)], paint)
            quad([(ix0, y1, iz0), (ix0, y0, iz0), (ix1, y0, iz1), (ix1, y1, iz1)], paint)
        else:
            quad([(ix0, y0, iz0), (ix1, y0, iz1), (ox1, y0, oz1), (ox0, y0, oz0)], paint)
            quad([(ix0, y1, iz0), (ox0, y1, oz0), (ox1, y1, oz1), (ix1, y1, iz1)], paint)
            quad([(ox0, y1, oz0), (ox0, y0, oz0), (ox1, y0, oz1), (ox1, y1, oz1)], paint)
            quad([(ix0, y0, iz0), (ix0, y1, iz0), (ix1, y1, iz1), (ix1, y0, iz1)], paint)
    # 两端封口（法向沿 -T0 与 +Tn）。
    for idx, rev in ((0, True), (n, False)):
        ix, iz = in_pts[idx]
        ox, oz = out_pts[idx]
        tx, tz = (pts_xz[1][0]-pts_xz[0][0], pts_xz[1][1]-pts_xz[0][1]) if idx == 0 else (pts_xz[n][0]-pts_xz[n-1][0], pts_xz[n][1]-pts_xz[n-1][1])
        # (ox-ix, 0, oz-iz) × (0, y1-y0, 0) = (0,0,?) -> +X × +Y = +Z
        nx = -(y1 - y0) * (oz - iz)
        nz = (y1 - y0) * (ox - ix)
        dot = nx * tx + nz * tz
        want_pos = not rev
        if (dot > 0) == want_pos:
            quad([(ix, y0, iz), (ox, y0, oz), (ox, y1, oz), (ix, y1, iz)], paint)
        else:
            quad([(ix, y0, iz), (ix, y1, iz), (ox, y1, oz), (ox, y0, oz)], paint)


def podium_uv(floor_lo, floor_hi, col_lo=0, col_hi=12, flip=False):
    u0, u1 = (516 + col_lo*10)/1024, (516 + col_hi*10)/1024
    if flip:
        u0, u1 = u1, u0
    v0 = 1 - (138 - floor_lo*22)/1024
    v1 = 1 - (138 - floor_hi*22)/1024
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def tower_uv(col_lo, col_hi, row_lo, row_hi, flip=False):
    u0, u1 = (32 + col_lo*10)/1024, (32 + col_hi*10)/1024
    if flip:
        u0, u1 = u1, u0
    v0, v1 = (row_lo*27)/1024, (row_hi*27)/1024
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def wing_profile(side, z, crown_mode=None):
    """返回杭州之门展翼塔楼在高度 z 处的 8 点横截面环（顺应 SOM 流线梭翼平面）。"""
    y_mid = 4.0
    t = max(0.0, min(1.0, z / 226.0))
    xin = 19.6 + 1.4 * t
    xout = 54.0 - 12.0 * (t ** .85)
    hd = 14.2 - 3.8 * (t ** .90)
    if crown_mode == 'core':
        xin += 1.4
        xout -= 2.0
        hd -= 1.2
    dx = xout - xin
    pts = [
        (side * xin, y_mid - hd * .86),               # 0: 内侧前角
        (side * (xin + .35 * dx), y_mid - hd * 1.04), # 1: 前弧脊
        (side * (xin + .72 * dx), y_mid - hd * .84),  # 2: 前翼收分
        (side * xout, y_mid - hd * .30),              # 3: 外翼尖前倒角
        (side * xout, y_mid + hd * .30),              # 4: 外翼尖后倒角
        (side * (xin + .72 * dx), y_mid + hd * .84),  # 5: 后翼收分
        (side * (xin + .35 * dx), y_mid + hd * 1.04), # 6: 后弧脊
        (side * xin, y_mid + hd * .86),               # 7: 内侧后角
    ]
    return pts, xin, xout


def wing_zs(side, xy_pts, z_inner, z_outer, xin, xout):
    """按横向位置线性倾斜顶面，使内缘高达 260 米而外翼顺滑下收。"""
    span = max(1e-4, xout - xin)
    out = []
    for px, _ in xy_pts:
        frac = max(0.0, min(1.0, (abs(px) - xin) / span))
        out.append(z_inner + (z_outer - z_inner) * frac)
    return out


def uv_arch_wall(x0, x1, z0, z1, flip_u=False):
    """按实际标高 z 与水平坐标 x 投影拱桥幕墙 UV，确保抛物线拱顶上的所有楼层横挺保持水平。"""
    u_a = (516 + (0 if not flip_u else 120)) / 1024
    u_b = (516 + (120 if not flip_u else 0)) / 1024
    # 使跨度 45.2m 内重复 3 组 12 列（每段约 3.7m -> ~4 列窗宽），水平比例紧凑自然
    span_u = abs(x1 - x0) / 15.0 * 120.0 / 1024.0
    if flip_u:
        u_a, u_b = 636/1024, 636/1024 - span_u
    else:
        u_a, u_b = 516/1024, 516/1024 + span_u
    def vz(z):
        fl = max(0.0, min(6.0, (z - 30.0) / (68.8 - 30.0) * 6.0))
        return 1.0 - (138.0 - fl * 22.0) / 1024.0
    # 顶点顺序需与 quad([(x0,y,z0),(x1,y,z1),(x1,y,zt),(x0,y,zt)]) 一一对应。
    return [(u_a, vz(z0)), (u_b, vz(z1)), (u_b, vz(68.8)), (u_a, vz(68.8))]


def loft_wing(side, ring_a, za, ring_b, zb, side_uv_fn, top_paint=None, bot_paint=None):
    """在两层 8 边形翼面间生成封闭实体段（含选配斜顶盖）。"""
    # 对于 side=+1，ring_a 按 CCW 排列；对 side=-1，镜像导致顺时针，故需反转围墙顺序保证外法线。
    for k in range(8):
        k1 = (k + 1) % 8
        if side > 0:
            p0, p1 = ring_a[k], ring_a[k1]
            q0, q1 = ring_b[k], ring_b[k1]
            z0a, z0b, z1a, z1b = za[k], za[k1], zb[k], zb[k1]
        else:
            p0, p1 = ring_a[k1], ring_a[k]
            q0, q1 = ring_b[k1], ring_b[k]
            z0a, z0b, z1a, z1b = za[k1], za[k], zb[k1], zb[k]
        uv = side_uv_fn(k, z0a, z0b, z1a, z1b)
        quad([(*p0, z0a), (*p1, z0b), (*q1, z1b), (*q0, z1a)], uv)
    cap_quads = [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)]
    if bot_paint is not None:
        for a, b, c, d in cap_quads:
            idx = (a, b, c, d) if side < 0 else (a, d, c, b)
            quad([(*ring_a[i], za[i]) for i in idx], bot_paint)
    if top_paint is not None:
        for a, b, c, d in cap_quads:
            idx = (a, b, c, d) if side > 0 else (a, d, c, b)
            quad([(*ring_b[i], zb[i]) for i in idx], top_paint)


def curve_berm(cx, cy, dir_y, half_span, arc_sag, lod=False):
    """生成流线弧形微地形绿岛：白色石灰华弧形坐墙 + 暖木贴沿坐凳 + 溪石镶边 + 起伏草坪坡丘 + 冷调观赏草曲线带。

    dir_y = +1 表示拱弧朝 +Y；沿同一中心弧脊按真实法向偏置各层边缘，确保所有弧带严丝合缝、绝不与前作矩形花坛雷同。
    """
    if lod:
        box(cx, cy, .18, half_span * 1.4, 8.2, .75, 0, 6)
        return

    steps = 8
    def sample_curve(center_shift, half_w):
        ls, rs = [], []
        for s in range(steps + 1):
            u = -1.0 + 2.0 * s / steps
            px = cx + u * half_span
            taper = .32 + .68 * (math.cos(u * math.pi * .46) ** .80)
            spine_y = cy + dir_y * arc_sag * (1.0 - u * u)
            slope_dy = -dir_y * arc_sag * 2.0 * u / half_span
            L = math.hypot(1.0, slope_dy)
            nx, ny = -slope_dy / L, 1.0 / L  # 局部朝 +Y 法向量
            c_x = px + nx * (center_shift * taper)
            c_y = spine_y + ny * (center_shift * taper)
            hw = half_w * taper
            ls.append((c_x - nx * hw, c_y - ny * hw))
            rs.append((c_x + nx * hw, c_y + ny * hw))
        return ls, rs

    # 1) 外圈流线白石座台与溪石镶边（宽 11.2m，弧脊平滑收尖）
    l0, r0 = sample_curve(0.0, 5.6)
    strip_prism(l0, r0, .18, .54, 0, 8)
    # 2) 面向广场主轴一侧的悬挑暖木弧形坐凳沿（严格贴合石墙外缘，随弯弧收窄，零错位端头）
    bench_side = 1.0 if cy < 0 else -1.0
    lt, rt = sample_curve(bench_side * 5.05, .62)
    strip_prism(lt, rt, .52, .66, 9, 9)
    # 3) 中央拱起翡翠草坪弧岛（柔和坡峰高 0.68..1.16m）
    l_g, r_g = sample_curve(-bench_side * .35, 4.15)
    z_mound = [.68 + .48 * math.cos((-1.0 + 2.0 * s / steps) * math.pi * .46) for s in range(steps + 1)]
    strip_prism(l_g, r_g, .52, z_mound, 6, 6)
    # 4) 嵌于草坪之中的 S 形冷调薰衣草蓝观赏草饰带（低矮雅致，无艳俗粉/黄矩形块）
    lf, rf = [], []
    for s in range(steps + 1):
        u = -1.0 + 2.0 * s / steps
        taper = .32 + .68 * (math.cos(u * math.pi * .46) ** .80)
        shift = -bench_side * .35 + 1.35 * math.sin(u * math.pi)
        px = cx + u * half_span
        spine_y = cy + dir_y * arc_sag * (1.0 - u * u)
        slope_dy = -dir_y * arc_sag * 2.0 * u / half_span
        L = math.hypot(1.0, slope_dy)
        nx, ny = -slope_dy / L, 1.0 / L
        hw = 1.05 * taper
        lf.append((px + nx * (shift * taper - hw), spine_y + ny * (shift * taper - hw)))
        rf.append((px + nx * (shift * taper + hw), spine_y + ny * (shift * taper + hw)))
    strip_prism(lf, rf, .60, [v + .16 for v in z_mound], 7, 7)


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
    plaza_grp = group('90 远景' if lod else '01 潮涌水廊广场与弧翼裙房')
    plaza_grp.hide_render = plaza_grp.hide_viewport = lod
    towers_grp = plaza_grp if lod else group('02 对称展翼双塔与月门巨拱')

    # =========================================================================
    # 1. 现代主义市民广场、潮涌镜面水廊、门户雕塑与流线弧形绿岛
    # =========================================================================
    box(0, 0, 0, 127, 127, .18, 5)  # 浅银石英花岗岩底座

    # 前轴与月门下串联的「钱塘潮涌」镜面玄武水廊（完全居中贯通，呼应上空 52 米巨拱）。
    if not lod:
        box(0, -44.5, .18, 15.6, 27.0, .28, 1, 11)  # 前水池外框与池底
        box(0, -44.5, .18, 14.4, 25.8, .38, 11)    # 前镜像水体
        box(0, 6.0, .18, 15.6, 36.0, .28, 1, 11)    # 拱下主镜像水池
        box(0, 6.0, .18, 14.4, 34.8, .38, 11)      # 拱下镜像水体
        box(0, -44.5, .18, 4.2, 28.0, .48, 0, 5)
        box(0, 4.5, .18, 18.0, 9.6, .52, 0, 9)     # 月门正下暖木观景浮桥
    else:
        box(0, -44.5, .18, 15.6, 27.0, .38, 1, 11)
        box(0, 6.0, .18, 15.6, 36.0, .38, 1, 11)
        box(0, 4.5, .18, 18.0, 9.6, .52, 0, 9)
    if not lod:
        # 前镜面水池两侧沉水常亮珠光灯边（顶部以浅灰石材压顶，只发光侧面，夜间映水面极其通透）。
        for sx in (-1, 1):
            box(sx * 2.22, -44.5, .36, .18, 25.6, .12, 10, 5)
            box(sx * 7.22, -44.5, .36, .20, 25.6, .14, 10, 1)
            box(sx * 7.22, 6.0, .36, .20, 34.6, .14, 10, 1)
        # 地面深玄武石铺装引导轴线，强化中轴空间仪式感。
        for sx in (-1, 1):
            box(sx * 11.2, -44.5, .18, .9, 27.5, .04, 1)
            box(sx * 11.2, 16.0, .18, .9, 54.0, .04, 1)
        box(0, -24.0, .18, 28.0, 2.2, .04, 1)
        box(0, 42.0, .18, 28.0, 2.2, .04, 1)

        # 前广场门户双弧雕塑（位于 X=0, Y=-44.5，以缩小尺度呼应背后 260 米「杭州之门」巨拱）。
        ring_prism(0, -44.5, .48, .36, 4.2, 12, 1)
        ring_prism(0, -44.5, .84, .12, 3.85, 12, 10, 1)
        for s in (-1, 1):
            sculpt_arc = [
                (s * (2.6 - 1.95 * (t ** 1.35)), .94 + 7.6 * math.sin(t * math.pi * .50))
                for t in [k / 6.0 for k in range(7)]
            ]
            arc_tube(sculpt_arc, -44.5, .72, .26, 2)
        box(0, -44.5, 6.0, 3.2, .46, .34, 2)  # 连接双弧的雕塑横梁
    else:
        box(0, -44.5, .48, 7.6, 7.6, .40, 1)

    # 四座流线弧形微地形草坪绿岛（前广场两翼各一、背街花园区两翼各一，完全替代矩形阶梯花坛）。
    for sx in (-1, 1):
        curve_berm(sx * 37.5, -48.5, -1, 19.5, 4.0, lod=lod)
        curve_berm(sx * 37.5, 49.0, 1, 19.5, 4.0, lod=lod)

    # =========================================================================
    # 2. 对称展翼双层挑空裙房（中心 X=-19.5..+19.5 保持彻底畅通，正对月门）
    # =========================================================================
    for side in (-1, 1):
        # 下层双倍层高（Z=0.18..10.4）大堂曲面玻璃裙房（外伸至 57.0，退后留前广场）。
        def podium_outline(s, xin_v, xout_v, y0, y1, bulge):
            dx_v = xout_v - xin_v
            pts = [
                (s * xin_v, y0 + bulge * .5),
                (s * (xin_v + .40 * dx_v), y0),
                (s * (xin_v + .82 * dx_v), y0 + bulge),
                (s * xout_v, y0 + bulge * 2.2),
                (s * xout_v, y1 - bulge * 2.0),
                (s * (xin_v + .82 * dx_v), y1 - bulge),
                (s * (xin_v + .40 * dx_v), y1),
                (s * xin_v, y1 - bulge * .5),
            ]
            return pts
        ring_p1 = podium_outline(side, 20.2, 57.0, -24.0, 32.0, 3.2)
        ring_p2 = podium_outline(side, 20.2, 53.5, -20.0, 28.0, 2.8)
        loft_wing(
            side, ring_p1, [.18]*8, ring_p1, [10.4]*8,
            lambda k, *_: podium_uv(0, 3, 0, 12, flip=(k % 2 == 1)),
            top_paint=3,
        )
        # 二段退台行政画廊裙房（Z=10.4..19.2）
        loft_wing(
            side, ring_p2, [10.4]*8, ring_p2, [19.2]*8,
            lambda k, *_: podium_uv(3, 6, 0, 12, flip=(k % 2 == 1)),
            top_paint=3,
        )
        # 上下挑檐钛银结构冠缘（近景加完整挑檐灯带与屋面露台；LOD 省略次要小挑檐节省三角面）。
        if not lod:
            ring_e1 = podium_outline(side, 19.9, 57.8, -24.6, 32.6, 3.2)
            ring_e2 = podium_outline(side, 19.9, 54.4, -20.7, 28.7, 2.8)
            loft_wing(side, ring_e1, [10.1]*8, ring_e1, [10.85]*8, lambda *_: 2, top_paint=5, bot_paint=2)
            loft_wing(side, ring_e2, [18.9]*8, ring_e2, [19.85]*8, lambda *_: 2, top_paint=3, bot_paint=2)
            # 1F/2F 大堂冠檐与顶檐下方精细珠光夜景灯线（顶面压石材/铝板防泛光）
            ring_led1 = podium_outline(side, 20.0, 57.6, -24.5, 32.5, 3.2)
            ring_led2 = podium_outline(side, 20.0, 54.2, -20.6, 28.6, 2.8)
            loft_wing(side, ring_led1, [9.85]*8, ring_led1, [10.12]*8, lambda *_: 10, top_paint=3)
            loft_wing(side, ring_led2, [18.65]*8, ring_led2, [18.92]*8, lambda *_: 10, top_paint=3)

            # 前翼落客玻璃雨棚（X=±34, Y=-24..-31, Z=6.2）+ V 型钛银柱与发光前沿
            box(side * 34.5, -27.2, 6.2, 18.0, 6.8, .55, 2, 3)
            box(side * 34.5, -30.7, 6.32, 17.6, .20, .24, 10)
            for dx in (-6.5, 6.5):
                box(side * (34.5 + dx), -29.8, .18, .52, .52, 6.02, 2)
            # 裙房前端弧面立柱竖肋（强化 1-2F 通透柱廊韵律）
            for fpx, fpy in ring_p1[:4]:
                box(fpx, fpy, .18, .55, .55, 10.2, 2)

            # 3F 行政露台上的新月弯弧暖木看台与翡翠绿岛（随裙房弧形轮廓蜿蜒展开）
            l_deck, r_deck = [], []
            l_lawns, r_lawns = [], []
            for s in range(6):
                u = s / 5.0
                px = side * (24.0 + u * 27.0)
                cy_arc = -17.5 + 3.2 * math.sin(u * math.pi * .85)
                l_deck.append((px, cy_arc - 2.3))
                r_deck.append((px, cy_arc + .6))
                l_lawns.append((px, cy_arc + .8))
                r_lawns.append((px, cy_arc + 3.2))
            strip_prism(l_deck, r_deck, 19.75, 20.12, 0, 9)
            strip_prism(l_lawns, r_lawns, 19.75, 20.26, 0, 6)

    finish('潮涌水廊广场与弧翼裙房', plaza_grp)

    # =========================================================================
    # 3. 杭州之门对称展翼双塔（Z=19.8..260m）与中央 45 米净跨月门悬挑巨拱
    # =========================================================================
    heights = (
        [0.18, 86.0, 226.0]
        if lod else
        [0.18, 19.8, 30.0, 52.0, 72.0, 76.0, 106.0, 138.0, 142.0, 170.0, 198.0, 202.0, 226.0]
    )
    # 与 height 段对齐映射贴图楼层区段（确保 226 米高塔楼层高分布均匀）
    for side in (-1, 1):
        stations = [wing_profile(side, z) for z in heights]
        for idx in range(len(heights) - 1):
            z0, z1 = heights[idx], heights[idx + 1]
            r0, xin0, xout0 = stations[idx]
            r1, xin1, xout1 = stations[idx + 1]
            is_refuge = (not lod) and ((z0, z1) in ((72.0, 76.0), (138.0, 142.0), (198.0, 202.0)))
            row0 = max(0, min(30, int(round(z0 * 32 / 256))))
            row1 = max(row0 + 2, min(32, int(round(z1 * 32 / 256))))
            def seg_uv(k, _za, _zb, _z1a, _z1b, c0=row0, c1=row1, ref=is_refuge):
                if ref:
                    return 3
                col_a = (k * 12) % 96
                col_b = col_a + 12
                return tower_uv(col_a, col_b, c0, c1, flip=(k % 2 == 1))
            if is_refuge:
                loft_wing(side, r0, [z0]*8, r1, [z1]*8, lambda *_: 3)
                re_pts = [(p[0] + (side*.24 if abs(p[0]-side*xin0)>.5 else -side*.24), p[1] + (.28 if p[1]>4 else -.28)) for p in r0]
                loft_wing(side, re_pts, [z0-.2]*8, re_pts, [z0+.45]*8, lambda *_: 2, top_paint=3)
            else:
                loft_wing(side, r0, [z0]*8, r1, [z1]*8, seg_uv)

        # 顶冠坡面飞翼（Z=226..260m）：按真实高度 z_glaze 投影水平楼层线 + 退台金属冠 + 内侧 260m 翼尖。
        r_top, xin_t, xout_t = stations[-1]
        z_base = [226.0] * 8
        z_glaze = wing_zs(side, r_top, 260.0 if lod else 254.0, 236.0 if lod else 234.0, xin_t, xout_t)
        z_cap = wing_zs(side, r_top, 260.0 if lod else 259.6, 236.0 if lod else 237.0, xin_t, xout_t)
        def crown_uv(k, z0a, z0b, z1a, z1b):
            col_a = (k * 12) % 96
            col_b = col_a + 12
            u0, u1 = (32 + col_a*10)/1024, (32 + col_b*10)/1024
            if k % 2 == 1:
                u0, u1 = u1, u0
            def vz_top(zz):
                row = max(25.0, min(32.0, 25.0 + (zz - 226.0) / 4.0))
                return (row * 27.0) / 1024.0
            return [(u0, vz_top(z0a)), (u1, vz_top(z0b)), (u1, vz_top(z1b)), (u0, vz_top(z1a))]
        loft_wing(side, r_top, z_base, r_top, z_glaze, crown_uv, top_paint=3 if lod else None)
        if not lod:
            # 顶冠钛银包边檐口（顶面封屋面百叶灰 3）
            loft_wing(side, r_top, z_glaze, r_top, z_cap, lambda *_: 2, top_paint=3)
            # 内收金属设备塔冠 core（最内顶点精准拉升到 Z=260.0m！）
            r_core, xin_c, xout_c = wing_profile(side, 226.0, crown_mode='core')
            zc_bot = wing_zs(side, r_core, 255.0, 235.0, xin_c, xout_c)
            zc_top = wing_zs(side, r_core, 260.0, 239.0, xin_c, xout_c)
            loft_wing(side, r_core, zc_bot, r_core, zc_top, lambda *_: 3, top_paint=3)

        # 塔身竖向拉丝银钛肋条与最具辨识度的「H」形夜景轮廓灯带（紧贴渐变塔身直到斜飞翼冠）。
        rib_stations = [(stations[si][0], [heights[si]] * 8) for si in range(len(stations)) if heights[si] >= 19.5]
        rib_stations.append((r_top, z_cap))
        if lod:
            rib_stations = [rib_stations[0], rib_stations[-1]]
            rib_ks = (0, 7)
        else:
            rib_ks = (0, 1, 2, 5, 6, 7)
        for k in rib_ks:
            paint_rib = 10 if k in (0, 7) else 2
            hx, hy = (.30, .34) if k in (0, 7) else (.24, .28)
            for si in range(len(rib_stations) - 1):
                pts_a, zs_a = rib_stations[si]
                pts_b, zs_b = rib_stations[si + 1]
                p0, p1 = pts_a[k], pts_b[k]
                za_r, zb_r = zs_a[k], zs_b[k]
                sy = -1.0 if p0[1] < 4.0 else 1.0
                c0 = (p0[0] - (side * .12 if k in (0, 7) else 0.0), p0[1] + sy * .18)
                c1 = (p1[0] - (side * .12 if k in (0, 7) else 0.0), p1[1] + sy * .18)
                bot = [(c0[0]+i*hx, c0[1]+j*hy, za_r) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                top = [(c1[0]+i*hx, c1[1]+j*hy, zb_r) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                for m in range(4):
                    m1 = (m + 1) % 4
                    quad([bot[m], bot[m1], top[m1], top[m]], paint_rib)
                if si == len(rib_stations) - 2:
                    quad(top, 3)
        if not lod:
            # 翼顶斜脊常亮珠光轮廓灯（沿前缘 k=0->1->2->3 与后缘 k=7->6->5->4 各一段斜梁，顶面压铝条防仰视过曝）
            for f_pair in ((0, 1, 2, 3), (7, 6, 5, 4)):
                for a, b in zip(f_pair[:-1], f_pair[1:]):
                    pa, pb = r_top[a], r_top[b]
                    za_g, zb_g = z_cap[a], z_cap[b]
                    sy = -1.0 if pa[1] < 4.0 else 1.0
                    # 用薄四棱柱沿着 [pa -> pb] 紧贴外侧包边放样
                    p0 = (pa[0], pa[1] + sy * .22)
                    p1 = (pb[0], pb[1] + sy * .22)
                    p2 = (pb[0], pb[1] + sy * .62)
                    p3 = (pa[0], pa[1] + sy * .62)
                    strip_prism([p0, p1], [p3, p2], [za_g - .55, zb_g - .55], [za_g + .15, zb_g + .15], 10, 2, end_paint=2)

    # =========================================================================
    # 4. 杭州之门标志性 45 米跨度「月门」抛物线悬挑巨拱 + 空中生态中庭天桥（Z=30..70m）
    # =========================================================================
    arch_segs = 4 if lod else 12
    x_span = 22.6
    y_front, y_back = -4.5, 12.5
    z_bridge_top = 68.8

    def z_arch(x):
        return 52.0 - 22.0 * (x / x_span) ** 2

    arch_xs = [-x_span + (2.0 * x_span) * i / arch_segs for i in range(arch_segs + 1)]
    # 拱桥幕墙主体（全封闭流形实体，底部由抛物线拱腹形成 52 米高壮观月亮门！）
    for i in range(arch_segs):
        x0, x1 = arch_xs[i], arch_xs[i + 1]
        za0, za1 = z_arch(x0), z_arch(x1)
        # 前幕墙 (-Y) 与后幕墙 (+Y)：按真实高度 z 投影水平窗线，抛物线弧底裁切绝不弯折。
        quad([(x0, y_front, za0), (x1, y_front, za1), (x1, y_front, z_bridge_top), (x0, y_front, z_bridge_top)],
             uv_arch_wall(x0, x1, za0, za1, flip_u=False))
        quad([(x1, y_back, za1), (x0, y_back, za0), (x0, y_back, z_bridge_top), (x1, y_back, z_bridge_top)],
             uv_arch_wall(x0, x1, za1, za0, flip_u=True))
        # 抛物线拱腹底面（法线朝 -Z，向下望入月亮门内壁为拉丝浅银钛面板）
        quad([(x0, y_back, za0), (x1, y_back, za1), (x1, y_front, za1), (x0, y_front, za0)], 0)
        # 天桥顶盖（+Z）
        quad([(x0, y_front, z_bridge_top), (x1, y_front, z_bridge_top), (x1, y_back, z_bridge_top), (x0, y_back, z_bridge_top)], 3)
    # 桥体两端封口（深入双塔内部）
    quad([(-x_span, y_back, z_arch(-x_span)), (-x_span, y_front, z_arch(-x_span)), (-x_span, y_front, z_bridge_top), (-x_span, y_back, z_bridge_top)], 1)
    quad([(x_span, y_front, z_arch(x_span)), (x_span, y_back, z_arch(x_span)), (x_span, y_back, z_bridge_top), (x_span, y_front, z_bridge_top)], 1)

    # 空中悬桥顶檐（Z=68.8..70.1）与中庭屋顶绿地生态廊
    box(0, 4.0, z_bridge_top, 44.6, 18.4, 1.3, 2, 6 if lod else 3)
    if not lod:
        box(0, 4.0, z_bridge_top + 1.3, 34.0, 11.0, .35, 0, 6)  # 空中花园翡翠绿廊
        # 桥顶檐口下沿常亮珠光灯带
        box(0, 4.0, z_bridge_top - .35, 44.0, 18.0, .35, 10, 3)
        # 月门拱弧拉丝银钢主拱圈 + 沿整道抛物线底部盘绕的「月门」常亮珠光灯拱！
        arch_curve = [(x, z_arch(x) + .55) for x in arch_xs]
        arch_led_curve = [(x, z_arch(x) - .10) for x in arch_xs]
        for yy in (y_front - .18, y_back + .18):
            arc_tube(arch_curve, yy, .68, .58, 2)
            arc_tube(arch_led_curve, yy, .52, .22, 10)
        # 拱腹横向铝银拱肋 + 天桥立面斜交格构铝肋（强化工业美感）
        for x in arch_xs[1:-1]:
            zx = z_arch(x)
            box(x, 4.0, zx - .24, .55, 17.4, .42, 2)
            for yy in (y_front - .12, y_back + .12):
                if z_bridge_top - zx > 2.0:
                    box(x, yy, zx + .6, .48, .38, z_bridge_top - zx - .6, 2)
        for z_bar in (56.5, 62.8):
            box(0, y_front - .15, z_bar, 42.0, .36, .45, 2)
            box(0, y_back + .15, z_bar, 42.0, .36, .45, 2)
    else:
        # LOD 简化版拱弧底缘亮带（单弧桥拱）
        arch_led_lod = [(x, z_arch(x)) for x in arch_xs]
        arc_tube(arch_led_lod, y_front - .20, .60, .34, 10)

    finish('对称展翼双塔与月门巨拱', towers_grp)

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
camera.clip_end = 1800
sun = bpy.data.lights.new('阳光', 'SUN')
lamp = bpy.data.objects.new('日照', sun)
studio.objects.link(lamp)
lamp.rotation_euler = (.58, -.48, -.34)
sun.angle = .14


def view(key, position, target, scale, night=False):
    cam.location = position
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    camera.ortho_scale = scale
    sun.energy = .24 if night else 3.2
    sky.inputs[0].default_value = (.012, .024, .052, 1) if night else (.56, .71, .87, 1)
    strength.node.inputs[1].default_value = 2.0 if night else 0
    scene.render.filepath = str(root / (key + '.png'))
    bpy.ops.render.render(write_still=True)


view('aerial', (-170, -240, 620), (0, 0, 110), 255)
view('night', (-205, -450, 185), (0, 0, 128), 320, True)
view('day', (220, -450, 215), (0, 0, 128), 320)
view('plaza_check', (75, -185, 78), (0, -25, 18), 145)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'QJ2000.blend'), compress=True)
