"""Miniature de l'épisode 4 (1280x720) : la caméra qui filme (Gérard dans l'objectif) face à Ren qui craque.
Usage : python3 miniature_ep04.py <images_dir> <sortie.jpg> <fonts_dir/>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
I, OUT, S = sys.argv[1:4]
W, H = 1280, 720
F = lambda s: ImageFont.truetype(S + 'bangers.ttf', s)
def part(f, x0, x1):
    im = Image.open(I + '/' + f).convert('RGB'); sx = im.width / 1344
    c = im.crop((int(x0 * sx), 0, int(x1 * sx), im.height)); return c.resize((int(c.width * H / c.height), H), Image.LANCZOS)
L = part('08_Objectif_camera_REC.png', 170, 760)     # objectif, Gérard en reflet, voyant REC
R = part('26_Ren_frappe_pupitre.png', 260, 1180)     # Ren frappe le pupitre et hurle
a = np.asarray(ImageEnhance.Brightness(L).enhance(1.15)).astype(float); a = a * .9 + np.array([90, 10, 20.]) * .1; L = Image.fromarray(a.clip(0, 255).astype(np.uint8))
R = ImageEnhance.Contrast(R).enhance(1.1)
bg = Image.new('RGB', (W, H)); bg.paste(L, (0, 0)); bgR = Image.new('RGB', (W, H)); bgR.paste(R, (W - R.width + 60, 0))
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon([(600, 0), (W, 0), (W, H), (480, H)], fill=255)
bg = Image.composite(bgR, bg, mask.filter(ImageFilter.GaussianBlur(2)))
d = ImageDraw.Draw(bg); d.line([(600, 0), (480, H)], fill=(255, 214, 0), width=10)
im = bg.convert('RGBA')
def txt(xy, t, size, fill, stroke=9, anchor='mm'):
    l = Image.new('RGBA', im.size); dd = ImageDraw.Draw(l)
    dd.text((xy[0] + 7, xy[1] + 9), t, font=F(size), fill=(0, 0, 0, 230), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 230))
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text(xy, t, font=F(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))
txt((W // 2, 610), 'LE CRAQUAGE', 165, (255, 214, 0))
# voyant REC
d = ImageDraw.Draw(im); d.rounded_rectangle((40, 96, 236, 160), 12, fill=(0, 0, 0, 190))
d.ellipse((58, 110, 94, 146), fill=(235, 30, 30)); d.text((108, 128), 'REC', font=F(52), fill=(255, 255, 255), anchor='lm')
d.rounded_rectangle((18, 16, 228, 74), 12, fill=(255, 214, 0), outline=(0, 0, 0), width=5)
d.text((123, 45), 'ÉPISODE 4', font=F(44), fill=(0, 0, 0), anchor='mm')
im.convert('RGB').save(OUT, quality=92)
