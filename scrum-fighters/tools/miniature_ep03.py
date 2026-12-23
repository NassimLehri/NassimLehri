"""Miniature de l'épisode 3 (1280x720) : Gérard derrière ses stores face à Ren épuisé dans le miroir.
Usage : python3 miniature_ep03.py <images_dir> <sortie.jpg> <fonts_dir/>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
I, OUT, S = sys.argv[1:4]
W, H = 1280, 720
F = lambda s: ImageFont.truetype(S + 'bangers.ttf', s)
def part(f, x0, x1):
    im = Image.open(I + '/' + f).convert('RGB'); sx = im.width / 1344
    c = im.crop((int(x0 * sx), 0, int(x1 * sx), im.height)); return c.resize((int(c.width * H / c.height), H), Image.LANCZOS)
L = part('34_Gerard_observe_derriere_ses_stores.png', 330, 1010)   # Gérard derrière les stores
R = part('18_Ren_dans_le_miroir_des.png', 0, 800)                  # Ren épuisé dans le miroir
# Gérard un peu plus sombre et froid, Ren désaturé (l'usure)
a = np.asarray(ImageEnhance.Brightness(L).enhance(.85)).astype(float); a = a * .85 + np.array([20, 40, 80.]) * .15; L = Image.fromarray(a.clip(0, 255).astype(np.uint8))
R = ImageEnhance.Color(R).enhance(.6)
bg = Image.new('RGB', (W, H)); bg.paste(L, (-20, 0)); bgR = Image.new('RGB', (W, H)); bgR.paste(R, (W - R.width + 20, 0))
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon([(640, 0), (W, 0), (W, H), (520, H)], fill=255)
bg = Image.composite(bgR, bg, mask.filter(ImageFilter.GaussianBlur(2)))
d = ImageDraw.Draw(bg); d.line([(640, 0), (520, H)], fill=(255, 214, 0), width=10)
im = bg.convert('RGBA')
def txt(xy, t, size, fill, stroke=9, anchor='mm'):
    l = Image.new('RGBA', im.size); dd = ImageDraw.Draw(l)
    dd.text((xy[0] + 7, xy[1] + 9), t, font=F(size), fill=(0, 0, 0, 230), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 230))
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text(xy, t, font=F(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))
txt((W // 2, 600), "L'USURE", 190, (255, 214, 0))
# jauge de résistance qui clignote à 50 %
d = ImageDraw.Draw(im); x, y = 700, 80
d.rounded_rectangle((x - 16, y - 50, x + 560, y + 34), 12, fill=(0, 0, 0, 170))
d.text((x, y - 30), 'RÉSISTANCE DE REN', font=F(30), fill=(255, 255, 255), anchor='lm')
for i in range(10):
    d.rectangle((x + i * 40, y - 8, x + i * 40 + 34, y + 22), fill=(255, 140, 30) if i < 5 else (40, 40, 40), outline=(0, 0, 0), width=3)
d.text((x + 420, y + 7), '50 %', font=F(48), fill=(255, 140, 30), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))
d.rounded_rectangle((18, 16, 228, 74), 12, fill=(255, 214, 0), outline=(0, 0, 0), width=5)
d.text((123, 45), 'ÉPISODE 3', font=F(44), fill=(0, 0, 0), anchor='mm')
im.convert('RGB').save(OUT, quality=92)
