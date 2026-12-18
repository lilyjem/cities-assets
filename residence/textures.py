"""生成共用窗格图集。下方 864 像素为 36 层，上方色块供实体构件取样。"""
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parent
rng = Random(26)
maps = {
    'd': Image.new('RGB', (1024, 1024), (36, 61, 68)),
    's': Image.new('L', (1024, 1024), 48),
    'i': Image.new('L', (1024, 1024), 192),
    'n': Image.new('RGB', (1024, 1024), (128, 128, 255)),
}
d, s, i, n = map(ImageDraw.Draw, maps.values())
for j, color in enumerate([(183, 188, 181), (32, 53, 61), (170, 132, 76), (106, 127, 131),
                           (62, 117, 121), (207, 203, 186)]):
    rect = (128*j, 0, 128*j+127, 143)
    d.rectangle(rect, color)
    s.rectangle(rect, 170 if j == 4 else 34)
# 第 4 列（x=512..639, y=0..143）绘制三层裙房玻璃幕墙窗格：上中下对应 3F/2F/1F，含夜景暖光窗灯。
d.rectangle((512, 0, 639, 143), (42, 74, 80))
s.rectangle((512, 0, 639, 143), 68)
for floor, lit_cols in ((0, {1, 3, 5, 8, 10}), (1, {0, 2, 4, 5, 7, 9, 11}),
                        (2, {0, 1, 3, 4, 5, 6, 7, 8, 10, 11})):
    ry = 8 + floor * 44
    for col in range(12):
        bx = 516 + col * 10
        tint = rng.randrange(-8, 13)
        pane = (bx+1, ry+5, bx+8, ry+39)
        d.rectangle(pane, (56+tint, 110+tint, 116+tint))
        s.rectangle(pane, 174)
        if col in lit_cols:
            hi = (128, 152) if floor == 2 else (132, 162)
            lo = (232, 254) if floor == 2 else (220, 250)
            i.rectangle(pane, rng.choice([rng.randint(*hi), rng.randint(*lo)]))
        n.line((bx, ry+5, bx, ry+39), (102, 128, 251))
        n.line((bx+9, ry+5, bx+9, ry+39), (154, 128, 251))
        d.line((bx+1, ry+28, bx+8, ry+28), (42, 74, 80))
        i.line((bx+1, ry+28, bx+8, ry+28), 192)
# 第 6、7 列上下各分两块，供花坛绿篱、深色泥土与红/黄花卉取样。
garden = [
    ((768, 0, 895, 71), (66, 118, 64), 26),     # 6: 绿篱与草坪
    ((768, 72, 895, 143), (74, 57, 44), 18),    # 8: 花坛泥土
    ((896, 0, 1023, 71), (196, 72, 92), 34),    # 7: 玫红花卉
    ((896, 72, 1023, 143), (222, 168, 56), 38), # 9: 金黄花卉
]
for rect, base, spec in garden:
    d.rectangle(rect, base)
    s.rectangle(rect, spec)
    x0, y0, x1, y1 = rect
    for py in range(y0, y1+1, 2):
        for px in range(x0, x1+1, 2):
            delta = rng.randrange(-10, 11)
            d.rectangle((px, py, min(px+1, x1), min(py+1, y1)),
                        tuple(max(0, min(255, c+delta)) for c in base))
for row in range(36):
    y = 160 + row*24
    d.rectangle((0, y, 1023, y+1), (130, 153, 154))
    for col in range(96):
        x = 32 + col*10
        tint = rng.randrange(-12, 20)
        rect = (x+1, y+4, x+8, y+20)
        d.rectangle(rect, (46+tint, 96+tint, 104+tint))
        s.rectangle(rect, 178)
        i.rectangle(rect, rng.choice([rng.randint(130, 182), rng.randint(202, 254), 192]))
        n.line((x, y+4, x, y+20), (98, 128, 251))
        n.line((x+9, y+4, x+9, y+20), (158, 128, 251))
        d.line((x+1, y+15, x+8, y+15), (39, 68, 74))
        i.line((x+1, y+15, x+8, y+15), 192)
for suffix, image in maps.items():
    image.save(root / f'LJ1600_{suffix}.png')
# 游戏 AssetImporterTextureLoader 会反转 XYS 蓝通道与 ACI 红绿通道：
# XYS=(法线 X, 法线 Y, 255-反光)，ACI=(255-不透明度, 255-改色遮罩, 夜灯)。
# 全不透明且无随机改色时 ACI 红通道必须为 0、绿通道为 255。
maps['XYS'] = Image.merge('RGB', (*maps['n'].split()[:2], ImageOps.invert(maps['s'])))
maps['ACI'] = Image.merge('RGB', (Image.new('L', (1024, 1024), 0),
                                 Image.new('L', (1024, 1024), 255), maps['i']))
for key in ('d', 'XYS', 'ACI'):
    if key != 'd':
        maps[key].save(root / f'LJ1600_{key}.png')
    maps[key].resize((256, 256), Image.Resampling.BOX).save(root / f'LOD_{key}.png')
