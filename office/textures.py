"""生成「钱江 · 潮门中心」（QJ2000）超高层 CBD 办公地标共用贴图集。

上方 144 像素为 SOM 风格银白幕墙石材、玄武深灰钢构、拉丝钛银翼肋、屋面百叶、
6 层拱门空中中庭与首层挑空大堂幕墙、浅银石英广场铺装、常亮珠光银白建筑灯带（i=104）、
弧形草坪绿岛、溪石砾边、冷调薰衣草蓝观赏草、暖木休憩平台及镜面潮涌水池；
下方 864 像素为 32 层甲级写字楼冷蓝反光玻璃幕墙（含细银层间梁与分组办公亮灯）。
"""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parent
rng = Random(2000)

maps = {
    'd': Image.new('RGB', (1024, 1024), (44, 52, 62)),
    's': Image.new('L', (1024, 1024), 48),
    'i': Image.new('L', (1024, 1024), 192),
    'n': Image.new('RGB', (1024, 1024), (128, 128, 255)),
}
d, s, i, n = map(ImageDraw.Draw, maps.values())

# 第 0..3 列：银白幕墙石材、玄武深灰钢构、拉丝钛银竖肋、屋面百叶灰。
for j, (color, spec) in enumerate([
    ((226, 230, 234), 64),   # 0: 银白石灰华与幕墙石材
    ((34, 40, 48), 68),      # 1: 玄武深灰结构钢与景台基座
    ((196, 206, 218), 165),  # 2: 拉丝钛银钢拱框与幕墙竖肋
    ((88, 98, 108), 40),     # 3: 屋面设备百叶与深灰顶盖
]):
    rect = (128 * j, 0, 128 * j + 127, 143)
    d.rectangle(rect, color)
    s.rectangle(rect, spec)

# 为屋面灰（第 3 列）添加极细微的设备百叶肌理（保持远视柔和）。
for ly in range(4, 143, 8):
    d.line((386, ly, 509, ly), (76, 86, 96))
    s.line((386, ly, 509, ly), 32)

# 第 4 列（x=512..639, y=0..143）：6 层大堂与月门空中中庭玻璃幕墙（上至下对应 6F..1F）。
d.rectangle((512, 0, 639, 143), (54, 62, 72))
s.rectangle((512, 0, 639, 143), 96)
podium_lit = (
    {0, 1, 3, 4, 5, 7, 8, 10},                # 6F 空中花园上层
    {0, 2, 3, 4, 6, 7, 9, 10, 11},            # 5F 月门空中中庭
    {0, 1, 2, 4, 5, 6, 7, 9, 10, 11},         # 4F 拱桥挑空展厅
    {0, 1, 3, 4, 5, 6, 8, 9, 10, 11},         # 3F 行政连廊层
    {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11},   # 2F 金融大堂夹层（通亮）
    {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11},   # 1F 双倍层高落客大堂（通亮）
)
for floor, lit_cols in enumerate(podium_lit):
    ry = 6 + floor * 22
    d.rectangle((512, ry, 639, ry + 2), (184, 194, 206))
    s.rectangle((512, ry, 639, ry + 2), 148)
    for col in range(12):
        bx = 516 + col * 10
        tint = rng.randrange(-8, 11)
        pane = (bx + 1, ry + 3, bx + 8, ry + 19)
        d.rectangle(pane, (76 + tint, 118 + tint, 150 + tint))
        s.rectangle(pane, 205)
        if col in lit_cols:
            if floor >= 4:
                val = rng.choice([rng.randint(128, 146), rng.randint(238, 255)])
            else:
                val = rng.choice([rng.randint(130, 158), rng.randint(224, 252)])
            i.rectangle(pane, val)
        n.line((bx, ry + 3, bx, ry + 19), (100, 128, 251))
        n.line((bx + 9, ry + 3, bx + 9, ry + 19), (156, 128, 251))
        d.line((bx + 1, ry + 13, bx + 8, ry + 13), (58, 70, 84))
        i.line((bx + 1, ry + 13, bx + 8, ry + 13), 192)

# 第 5 列：上半为浅银石英花岗岩铺装（5），下半为夜间常亮珠光银白建筑灯带（10，i=104）。
d.rectangle((640, 0, 767, 71), (204, 210, 214))
s.rectangle((640, 0, 767, 71), 38)
for py in range(4, 71, 16):
    d.line((642, py, 765, py), (186, 192, 198))
for px in range(644, 767, 16):
    d.line((px, 2, px, 69), (186, 192, 198))

d.rectangle((640, 72, 767, 143), (234, 242, 255))
s.rectangle((640, 72, 767, 143), 132)
i.rectangle((640, 72, 767, 143), 104)

# 第 6、7 列：弧形草坪（6）、溪石砾边（8）、冷调观赏草（7）、暖木平台（9）、镜面水池（11）。
swatches = [
    ((768, 0, 895, 71), (62, 122, 68), 24, 8),      # 6: 建筑绿岛草坪
    ((768, 72, 895, 143), (152, 158, 164), 26, 14),# 8: 浅灰溪石砾边
    ((896, 0, 959, 71), (108, 136, 174), 32, 10),  # 7: 冷调薰衣草蓝观赏草
    ((896, 72, 959, 143), (158, 118, 82), 36, 6),  # 9: 暖木景观平台与坐凳板材
    ((960, 0, 1023, 143), (44, 96, 122), 230, 6),  # 11: 深玄武镜面水池
]
for rect, base, spec, amp in swatches:
    d.rectangle(rect, base)
    s.rectangle(rect, spec)
    x0, y0, x1, y1 = rect
    for py in range(y0, y1 + 1, 2):
        for px in range(x0, x1 + 1, 2):
            delta = rng.randrange(-amp, amp + 1)
            d.rectangle(
                (px, py, min(px + 1, x1), min(py + 1, y1)),
                tuple(max(0, min(255, c + delta)) for c in base),
            )
# 为暖木平台添加细密木条拼缝纹路，区分石材与草坪质感。
for wx in range(899, 958, 6):
    d.line((wx, 73, wx, 142), (124, 90, 60))

# 下方 864 像素：32 层甲级 CBD 写字楼冷蓝反光幕墙（每层 27 像素），按 2-5 联间分组亮灯。
for row in range(32):
    y = 160 + row * 27
    d.rectangle((0, y, 1023, y + 2), (178, 188, 200))
    s.rectangle((0, y, 1023, y + 2), 138)
    col = 0
    while col < 96:
        span = min(rng.randint(2, 5), 96 - col)
        lit = rng.random() < 0.58
        suite_i = rng.choice([rng.randint(128, 164), rng.randint(220, 255)]) if lit else 192
        for k in range(span):
            x = 32 + (col + k) * 10
            tint = rng.randrange(-10, 14)
            pane = (x + 1, y + 4, x + 8, y + 24)
            d.rectangle(pane, (58 + tint, 96 + tint, 128 + tint))
            s.rectangle(pane, 210)
            i.rectangle(pane, suite_i)
            n.line((x, y + 4, x, y + 24), (98, 128, 251))
            n.line((x + 9, y + 4, x + 9, y + 24), (158, 128, 251))
            d.line((x + 1, y + 17, x + 8, y + 17), (46, 68, 90))
            i.line((x + 1, y + 17, x + 8, y + 17), 192)
        col += span

for suffix, image in maps.items():
    image.save(root / f'QJ2000_{suffix}.png')

# 游戏 AssetImporterTextureLoader 反转 XYS 蓝通道与 ACI 红绿通道：
# XYS=(法线 X, 法线 Y, 255-反光)，ACI=(255-不透明度, 255-改色遮罩, 自发光)。
maps['XYS'] = Image.merge('RGB', (*maps['n'].split()[:2], ImageOps.invert(maps['s'])))
maps['ACI'] = Image.merge('RGB', (
    Image.new('L', (1024, 1024), 0),
    Image.new('L', (1024, 1024), 255),
    maps['i'],
))
for key in ('d', 'XYS', 'ACI'):
    if key != 'd':
        maps[key].save(root / f'QJ2000_{key}.png')
    # ACI 使用最近邻降采样，保持 i=104 常亮灯带与随机亮灯窗口阈值不被灰化稀释。
    resample = Image.Resampling.NEAREST if key == 'ACI' else Image.Resampling.BOX
    maps[key].resize((256, 256), resample).save(root / f'LOD_{key}.png')
