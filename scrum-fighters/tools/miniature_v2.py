"""Miniatures « v2 » (1280x720), d'après les statistiques de la chaîne : plus de contraste, un conflit lisible
(Gérard en rouge à gauche, Ren en bleu à droite, éclair au milieu), un mot-choc énorme, la série et le numéro en badge
(le titre YouTube met l'accroche en premier, la série à la fin).
Usage : python3 miniature_v2.py <n> <images_dir> <gauche.png> <x0> <x1> <droite.png> <x0> <x1> "<MOT-CHOC>" <sortie.jpg> <fonts_dir/>"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
n, I, LF, lx0, lx1, RF, rx0, rx1, HOOK, OUT, S = sys.argv[1:12]
W, H = 1280, 720
F = lambda s: ImageFont.truetype(S + 'bangers.ttf', s)
def part(f, x0, x1, tint):
    f = os.path.basename(glob.glob(os.path.join(I, f))[0])
    im = Image.open(os.path.join(I, f)).convert('RGB'); sx = im.width / 1344
    c = im.crop((int(float(x0) * sx), 0, int(float(x1) * sx), im.height)); c = c.resize((int(c.width * H / c.height), H), Image.LANCZOS)
    c = ImageEnhance.Color(ImageEnhance.Contrast(c).enhance(1.28)).enhance(1.25)
    a = np.asarray(c).astype(float); a = a * .78 + np.array(tint) * .22
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
L = part(LF, lx0, lx1, (200, 20, 30)); R = part(RF, rx0, rx1, (20, 70, 210))
bg = Image.new('RGB', (W, H)); bg.paste(L, (min(0, 640 - L.width // 2 - 260), 0))
bR = Image.new('RGB', (W, H)); bR.paste(R, (max(W - R.width, 640 - R.width // 2 + 300), 0))
poly = [(700, 0), (W, 0), (W, H), (560, H)]
m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(poly, fill=255)
bg = Image.composite(bR, bg, m.filter(ImageFilter.GaussianBlur(2)))
# vignette
v = Image.new('L', (W, H)); ImageDraw.Draw(v).ellipse((-260, -200, W + 260, H + 200), fill=255)
bg = Image.composite(bg, Image.new('RGB', (W, H)), v.filter(ImageFilter.GaussianBlur(120)))
im = bg.convert('RGBA')
# éclair au milieu
g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)
pts = [(700, 0), (655, 210), (690, 300), (610, 470), (640, 540), (560, H)]
gd.line(pts, fill=(255, 230, 80, 255), width=26, joint='curve'); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
ImageDraw.Draw(im).line(pts, fill=(255, 255, 230), width=9, joint='curve')
def txt(xy, t, size, fill, stroke=10):
    l = Image.new('RGBA', im.size); dd = ImageDraw.Draw(l)
    dd.text((xy[0] + 8, xy[1] + 10), t, font=F(size), fill=(0, 0, 0, 240), anchor='mm', stroke_width=stroke + 4, stroke_fill=(0, 0, 0, 240))
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, font=F(size), fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0))
size = 230
while F(size).getlength(HOOK) > W - 90: size -= 6
txt((W // 2, H - size // 2 - 30), HOOK, size, (255, 214, 0), 12)
d = ImageDraw.Draw(im)
lab = f'SCRUM FIGHTERS · ÉP. {n}'; w = F(46).getlength(lab)
d.rounded_rectangle((18, 16, 58 + w, 80), 12, fill=(220, 20, 30), outline=(0, 0, 0), width=5)
d.text((38, 48), lab, font=F(46), fill=(255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
im.convert('RGB').save(OUT, quality=92)
