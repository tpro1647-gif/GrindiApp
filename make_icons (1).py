from PIL import Image, ImageChops, ImageDraw
import os

RES = 'android/app/src/main/res'
src = Image.open('icon.png').convert('RGBA').resize((600, 600), Image.LANCZOS)
r, g, b, a = src.split()
white = ImageChops.darker(ImageChops.darker(r, g), b)
tick = ImageChops.multiply(white.point(lambda x: max(0, min(255, (x - 150) * 255 // 100))), a)

def save(img, folder, name, size):
    os.makedirs(f'{RES}/{folder}', exist_ok=True)
    img.resize((size, size), Image.LANCZOS).save(f'{RES}/{folder}/{name}.png')

fg = Image.new('RGBA', (900, 900), (255, 255, 255, 0))
fg.paste((255, 255, 255, 255), (150, 150), tick)

top, bottom = src.getpixel((300, 20))[:3], src.getpixel((300, 580))[:3]
bg = Image.new('RGBA', (900, 900))
d = ImageDraw.Draw(bg)
for y in range(900):
    t = min(1, max(0, (y - 150) / 600))
    d.line([(0, y), (900, y)], fill=tuple(round(p + (q - p) * t) for p, q in zip(top, bottom)) + (255,))

mask = Image.new('L', (2400, 2400), 0)
ImageDraw.Draw(mask).ellipse([0, 0, 2399, 2399], fill=255)
alpha = ImageChops.subtract(mask.resize((600, 600), Image.LANCZOS), tick)
note = Image.new('RGBA', (600, 600), (255, 255, 255, 0))
note.putalpha(alpha)

for name, k in [('mdpi', 1), ('hdpi', 1.5), ('xhdpi', 2), ('xxhdpi', 3), ('xxxhdpi', 4)]:
    m = f'mipmap-{name}'
    save(src, m, 'ic_launcher', int(48 * k))
    save(src, m, 'ic_launcher_round', int(48 * k))
    save(fg, m, 'ic_launcher_foreground', int(108 * k))
    save(bg, m, 'ic_launcher_background', int(108 * k))
    save(note, f'drawable-{name}', 'ic_stat_notify', int(24 * k))

xml = ('<?xml version="1.0" encoding="utf-8"?>\n'
       '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
       '  <background android:drawable="@mipmap/ic_launcher_background"/>\n'
       '  <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
       '</adaptive-icon>\n')
os.makedirs(f'{RES}/mipmap-anydpi-v26', exist_ok=True)
for n in ('ic_launcher', 'ic_launcher_round'):
    open(f'{RES}/mipmap-anydpi-v26/{n}.xml', 'w').write(xml)
