"""生成「钱塘 · 澄光智造厂」（QT1200）无污染透明工厂共用贴图集。

上方 144 像素为珍珠白拉丝铝、炭灰钢构、暖枫木内饰、屋顶光伏阵列、冷白建筑灯带、
景观花坛与镜面水池色块；下方 864 像素分为上下两区：
- y=160..591：12 层圆柱玻璃成品展示塔幕墙（带暖枫木内环与通透亮灯）
- y=592..1023：4 层双倍层高透明装配大厅与研发展廊玻璃幕墙
"""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parent
rng = Random(30)

maps = {
    'd': Image.new('RGB', (1024, 1024), (210, 216, 222)),
    's': Image.new('L', (1024, 1024), 56),
    'i': Image.new('L', (1024, 1024), 192),
    'n': Image.new('RGB', (1024, 1024), (128, 128, 255)),
}
d, s, i, n = map(ImageDraw.Draw, maps.values())

# 第 0..3 列：珍珠白拉丝铝、炭灰钢构、暖枫木内饰、屋面浅灰。
for j, (color, spec) in enumerate([
    ((228, 232, 236), 82),   # 0: 珍珠白拉丝银铝
    ((44, 50, 58), 64),      # 1: 深炭灰结构钢
    ((198, 152, 96), 44),    # 2: 暖枫木内饰与吊顶
    ((168, 174, 180), 38),   # 3: 洁净银灰屋面
]):
    rect = (128*j, 0, 128*j+127, 143)
    d.rectangle(rect, color)
    s.rectangle(rect, spec)

# 第 4 列（x=512..639, y=0..143）：屋顶单晶硅深蓝光伏阵列。
d.rectangle((512, 0, 639, 143), (26, 48, 86))
s.rectangle((512, 0, 639, 143), 196)
for py in range(4, 142, 14):
    d.line((514, py, 637, py), (118, 142, 174))
    s.line((514, py, 637, py), 95)
for px in range(516, 638, 16):
    d.line((px, 2, px, 141), (118, 142, 174))
    s.line((px, 2, px, 141), 95)

# 第 5 列：上半为暖灰石材广场（5），下半为常亮冷象牙白建筑灯带（10，i=104）。
d.rectangle((640, 0, 767, 71), (214, 211, 204))
s.rectangle((640, 0, 767, 71), 28)
d.rectangle((640, 72, 767, 143), (244, 248, 255))
s.rectangle((640, 72, 767, 143), 110)
i.rectangle((640, 72, 767, 143), 104)

# 第 6、7 列：绿篱草坪（6）、花坛泥土（8）、玫红花卉（7）、金黄花卉（9）、镜面水庭（11）。
swatches = [
    ((768, 0, 895, 71), (66, 122, 64), 26, 10),    # 6: 绿篱与草坪
    ((768, 72, 895, 143), (74, 57, 44), 18, 10),   # 8: 花坛泥土
    ((896, 0, 959, 71), (202, 76, 98), 34, 10),    # 7: 玫红花卉
    ((896, 72, 959, 143), (228, 174, 56), 38, 10), # 9: 金黄花卉
    ((960, 0, 1023, 143), (54, 124, 148), 222, 7), # 11: 镜面水庭水池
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

# 中区（y=160..591，12 层 × 36px）：圆柱玻璃成品展示塔（带暖枫木展台内环 + 通透亮灯）。
for row in range(12):
    y = 160 + row * 36
    d.rectangle((0, y, 1023, y+3), (214, 220, 226))       # 拉丝铝结构环
    s.rectangle((0, y, 1023, y+3), 90)
    d.rectangle((0, y+4, 1023, y+7), (210, 168, 110))     # 室内暖枫木展台环（常亮微暖光）
    s.rectangle((0, y+4, 1023, y+7), 50)
    i.rectangle((0, y+4, 1023, y+7), 98)
    for col in range(96):
        x = 32 + col * 10
        tint = rng.randrange(-8, 12)
        pane = (x+1, y+8, x+8, y+34)
        d.rectangle(pane, (124+tint, 162+tint, 184+tint))
        s.rectangle(pane, 205)
        if rng.random() < 0.86:
            i.rectangle(pane, rng.choice([rng.randint(128, 146), rng.randint(238, 255)]))
        n.line((x, y+8, x, y+34), (104, 128, 251))
        n.line((x+9, y+8, x+9, y+34), (152, 128, 251))

# 下区（y=592..1023，4 层双倍层高 × 108px）：透明落地玻璃装配大厅与研发展廊。
for row in range(4):
    y = 592 + row * 108
    d.rectangle((0, y, 1023, y+6), (220, 224, 228))       # 珍珠白楼板边
    s.rectangle((0, y, 1023, y+6), 80)
    d.rectangle((0, y+7, 1023, y+15), (206, 162, 104))    # 室内暖枫木格栅吊顶（柔和常亮）
    s.rectangle((0, y+7, 1023, y+15), 42)
    i.rectangle((0, y+7, 1023, y+15), 96)
    col = 0
    while col < 48:
        span = min(rng.randint(2, 5), 48 - col)
        lit = rng.random() < 0.82
        bay_i = rng.choice([rng.randint(128, 148), rng.randint(234, 255)]) if lit else 192
        for k in range(span):
            x = 32 + (col + k) * 20
            tint = rng.randrange(-9, 13)
            pane = (x+2, y+16, x+17, y+104)
            d.rectangle(pane, (108+tint, 148+tint, 172+tint))
            s.rectangle(pane, 200)
            i.rectangle(pane, bay_i)
            # 水平细钢横挺（将 90px 双倍玻璃分为三段通透大窗）
            for bar_y in (y+46, y+76):
                d.rectangle((x+2, bar_y, x+17, bar_y+2), (76, 86, 98))
                s.rectangle((x+2, bar_y, x+17, bar_y+2), 70)
                i.rectangle((x+2, bar_y, x+17, bar_y+2), 192)
            # 竖向拉丝银钢立柱法线倒角
            d.rectangle((x, y+16, x+1, y+104), (176, 184, 192))
            d.rectangle((x+18, y+16, x+19, y+104), (176, 184, 192))
            n.line((x+1, y+16, x+1, y+104), (100, 128, 251))
            n.line((x+18, y+16, x+18, y+104), (156, 128, 251))
        col += span

for suffix, image in maps.items():
    image.save(root / f'QT1200_{suffix}.png')

# 游戏 AssetImporterTextureLoader 反转 XYS 蓝通道与 ACI 红绿通道。
maps['XYS'] = Image.merge('RGB', (*maps['n'].split()[:2], ImageOps.invert(maps['s'])))
maps['ACI'] = Image.merge('RGB', (Image.new('L', (1024, 1024), 0),
                                  Image.new('L', (1024, 1024), 255), maps['i']))
for key in ('d', 'XYS', 'ACI'):
    if key != 'd':
        maps[key].save(root / f'QT1200_{key}.png')
    maps[key].resize((256, 256), Image.Resampling.BOX).save(root / f'LOD_{key}.png')
