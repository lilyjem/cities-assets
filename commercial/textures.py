"""生成「武林 · 天廊汇」（WL1200）商业综合体共用贴图集。

下方 864 像素为 32 层塔楼幕墙（商务办公与酒店集群亮灯），上方 144 像素为实体材质、
六层商业裙房玻璃窗格、暖金建筑灯带、景观花坛与喷泉水池色块。
"""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parent
rng = Random(28)

maps = {
    'd': Image.new('RGB', (1024, 1024), (44, 52, 62)),
    's': Image.new('L', (1024, 1024), 48),
    'i': Image.new('L', (1024, 1024), 192),
    'n': Image.new('RGB', (1024, 1024), (128, 128, 255)),
}
d, s, i, n = map(ImageDraw.Draw, maps.values())

# 第 0..3 列：象牙石材、深炭灰框架、香槟金构件、屋面灰。
for j, (color, spec) in enumerate([
    ((208, 202, 190), 32),   # 0: 象牙香槟石材
    ((38, 43, 50), 48),      # 1: 深炭灰结构框
    ((188, 152, 86), 128),   # 2: 香槟金金属饰条
    ((96, 106, 114), 36),    # 3: 屋面与设备百叶
]):
    rect = (128*j, 0, 128*j+127, 143)
    d.rectangle(rect, color)
    s.rectangle(rect, spec)

# 第 4 列（x=512..639, y=0..143）：6 层商业裙房与空中连廊暖光玻璃幕墙（上至下对应 6F..1F）。
d.rectangle((512, 0, 639, 143), (42, 48, 56))
s.rectangle((512, 0, 639, 143), 72)
podium_lit = (
    {0, 1, 3, 4, 5, 7, 8, 10},                # 6F 屋顶餐饮与会所
    {0, 2, 3, 4, 6, 7, 9, 10, 11},            # 5F 商业与连廊层
    {0, 1, 2, 4, 5, 6, 7, 9, 10, 11},         # 4F 精品零售
    {0, 1, 3, 4, 5, 6, 8, 9, 10, 11},         # 3F 精品零售 / 高空连廊取样
    {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11},   # 2F 旗舰双层挑空橱窗（全暖光）
    {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11},   # 1F 临街大堂与奢品橱窗（全暖光）
)
for floor, lit_cols in enumerate(podium_lit):
    ry = 6 + floor * 22
    for col in range(12):
        bx = 516 + col * 10
        tint = rng.randrange(-8, 11)
        pane = (bx+1, ry+3, bx+8, ry+19)
        d.rectangle(pane, (64+tint, 92+tint, 118+tint))
        s.rectangle(pane, 186)
        if col in lit_cols:
            if floor >= 4:
                val = rng.choice([rng.randint(128, 144), rng.randint(240, 255)])
            else:
                val = rng.choice([rng.randint(132, 156), rng.randint(226, 252)])
            i.rectangle(pane, val)
        n.line((bx, ry+3, bx, ry+19), (100, 128, 251))
        n.line((bx+9, ry+3, bx+9, ry+19), (156, 128, 251))
        d.line((bx+1, ry+14, bx+8, ry+14), (48, 56, 66))
        i.line((bx+1, ry+14, bx+8, ry+14), 192)

# 第 5 列：上半为暖灰花岗岩广场地砖（5），下半为夜间常亮香槟金建筑灯带（10，i=104）。
d.rectangle((640, 0, 767, 71), (212, 207, 196))
s.rectangle((640, 0, 767, 71), 30)
d.rectangle((640, 72, 767, 143), (248, 224, 166))
s.rectangle((640, 72, 767, 143), 120)
i.rectangle((640, 72, 767, 143), 104)

# 第 6、7 列：花坛绿篱（6）、深色泥土（8）、玫红花卉（7）、金黄花卉（9）与喷泉水池（11）。
swatches = [
    ((768, 0, 895, 71), (64, 118, 62), 26, 10),    # 6: 绿篱与草坪
    ((768, 72, 895, 143), (74, 57, 44), 18, 10),   # 8: 花坛泥土
    ((896, 0, 959, 71), (198, 72, 92), 34, 10),    # 7: 玫红花卉
    ((896, 72, 959, 143), (224, 170, 56), 38, 10), # 9: 金黄花卉
    ((960, 0, 1023, 143), (58, 128, 152), 215, 8), # 11: 喷泉镜面水池
]
for rect, base, spec, amp in swatches:
    d.rectangle(rect, base)
    s.rectangle(rect, spec)
    x0, y0, x1, y1 = rect
    for py in range(y0, y1+1, 2):
        for px in range(x0, x1+1, 2):
            delta = rng.randrange(-amp, amp+1)
            d.rectangle((px, py, min(px+1, x1), min(py+1, y1)),
                        tuple(max(0, min(255, c+delta)) for c in base))

# 下方 864 像素：32 层商务写字楼/酒店幕墙（每层 27 像素），按 2-4 联间成组亮灯。
for row in range(32):
    y = 160 + row * 27
    d.rectangle((0, y, 1023, y+2), (168, 156, 134))
    s.rectangle((0, y, 1023, y+2), 78)
    col = 0
    while col < 96:
        span = min(rng.randint(2, 4), 96 - col)
        lit = rng.random() < 0.56
        suite_i = rng.choice([rng.randint(130, 162), rng.randint(220, 254)]) if lit else 192
        for k in range(span):
            x = 32 + (col + k) * 10
            tint = rng.randrange(-10, 16)
            pane = (x+1, y+5, x+8, y+23)
            d.rectangle(pane, (54+tint, 84+tint, 114+tint))
            s.rectangle(pane, 192)
            i.rectangle(pane, suite_i)
            n.line((x, y+5, x, y+23), (98, 128, 251))
            n.line((x+9, y+5, x+9, y+23), (158, 128, 251))
            d.line((x+1, y+17, x+8, y+17), (44, 58, 74))
            i.line((x+1, y+17, x+8, y+17), 192)
        col += span

for suffix, image in maps.items():
    image.save(root / f'WL1200_{suffix}.png')

# 游戏 AssetImporterTextureLoader 反转 XYS 蓝通道与 ACI 红绿通道：
# XYS=(法线 X, 法线 Y, 255-反光)，ACI=(255-不透明度, 255-改色遮罩, 自发光)。
maps['XYS'] = Image.merge('RGB', (*maps['n'].split()[:2], ImageOps.invert(maps['s'])))
maps['ACI'] = Image.merge('RGB', (Image.new('L', (1024, 1024), 0),
                                  Image.new('L', (1024, 1024), 255), maps['i']))
for key in ('d', 'XYS', 'ACI'):
    if key != 'd':
        maps[key].save(root / f'WL1200_{key}.png')
    maps[key].resize((256, 256), Image.Resampling.BOX).save(root / f'LOD_{key}.png')
