"""生成一代建筑按钮图集，供原版和 Loading Screen Mod Revisited 读取。"""
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps

root = Path(__file__).resolve().parent
day = Image.open(root / 'day.png').convert('RGB')
background = day.getpixel((0, 0))
thumb = ImageOps.pad(day, (109, 100), color=background)
atlas = Image.new('RGBA', (512, 512))


def sprite(image, x, y):
    atlas.paste(image, (x, atlas.height-y-image.height))


sprite(thumb, 0, 149)
sprite(ImageOps.grayscale(thumb).convert('RGB'), 111, 251)
sprite(ImageEnhance.Contrast(thumb).enhance(1.25), 0, 251)
sprite(ImageEnhance.Brightness(thumb).enhance(1.15), 0, 353)
sprite(ImageEnhance.Brightness(thumb).enhance(.78), 111, 149)
for index, key in enumerate(('day', 'aerial', 'night')):
    view = Image.open(root / (key+'.png')).convert('RGB')
    sprite(ImageOps.pad(view, (164, 147), color=view.getpixel((0, 0))), index*164, 0)
atlas.save(root / 'thumb.png')
ImageOps.pad(day, (644, 360), color=background).save(root / 'snapshot.png')
