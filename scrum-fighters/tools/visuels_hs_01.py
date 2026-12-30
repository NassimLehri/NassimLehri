"""Miniature (1280x720) et couvertures des Shorts (1080x1920) du hors-série « Trop junior ». Usage : python3 tools/visuels_hs_01.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
T = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(T) + '/hors-serie/hs-01-trop-junior/'
F = lambda s: ImageFont.truetype(T + '/fonts/bangers.ttf', s)
JAUNE = (255, 214, 0)
rd = lambda n: ImageEnhance.Color(ImageEnhance.Contrast(Image.open(B + 'images/' + n).convert('RGB')).enhance(1.15)).enhance(1.2)
def txt(im, xy, t, size, fill, stroke):
    l = Image.new('RGBA', im.size); a = dict(font=F(size), anchor='mm', stroke_width=stroke)
    ImageDraw.Draw(l).text((xy[0] + 8, xy[1] + 10), t, fill=(0, 0, 0, 235), stroke_fill=(0, 0, 0, 235), **a)
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, fill=fill, stroke_fill=(0, 0, 0), **a)
# miniature : Victor se moque du carton, la jeune Sofia encaisse
W, H = 1280, 720
def part(n, box, teinte):
    c = rd(n).crop(box); c = c.resize((round(c.width * H / c.height), H), Image.LANCZOS)
    return Image.blend(c, Image.new('RGB', c.size, teinte), .12)
L = part('21_Victor_tient_le_carton.png', (300, 0, 1020, 700), (210, 30, 30)); R = part('23_Sofia_blessee.png', (320, 0, 1080, 756), (20, 60, 200))
bg = Image.new('RGB', (W, H)); bg.paste(L, (-30, 0)); r = Image.new('RGB', (W, H)); r.paste(R, (W - R.width, 0))
m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(710, 0), (W, 0), (W, H), (610, H)], fill=255)
im = Image.composite(r, bg, m.filter(ImageFilter.GaussianBlur(2))).convert('RGBA')
P = [(710, 0), (672, 200), (700, 290), (632, 460), (655, 530), (610, H)]
g = Image.new('RGBA', (W, H)); ImageDraw.Draw(g).line(P, fill=(255, 230, 80, 255), width=26, joint='curve'); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
ImageDraw.Draw(im).line(P, fill=(255, 255, 230), width=9, joint='curve')
txt(im, (W // 2, 600), 'TROP JUNIOR ?', 200, JAUNE, 12)
d = ImageDraw.Draw(im); lab = 'SCRUM FIGHTERS · HORS-SÉRIE'
d.rounded_rectangle((18, 16, 58 + F(46).getlength(lab), 80), 12, fill=(220, 20, 30), outline=(0, 0, 0), width=5)
d.text((38, 48), lab, font=F(46), fill=(255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
im.convert('RGB').save(B + 'hs-01-miniature.jpg', quality=92)
# couvertures des Shorts
W, H = 1080, 1920
for n, img, x0, lignes in [('01', '23_Sofia_blessee.png', 305, ['TROP JUNIOR', 'POUR COMPRENDRE']), ('02', '15_Rosa_surprise_touchee.png', 250, ['LA PREMIÈRE', 'À NOUS REGARDER'])]:
    s = rd(img); im = s.resize((round(H * 1344 / 756), H)); x = (im.width - W) // 2
    im = ImageEnhance.Brightness(im.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(28))).enhance(.5).convert('RGBA')
    c = s.crop((x0, 0, x0 + 770, 756)); c = c.resize((W, round(756 * W / 770)), Image.LANCZOS); y = 530; im.alpha_composite(c.convert('RGBA'), (0, y))
    d = ImageDraw.Draw(im)
    for k in (y, y + c.height): d.line((0, k, W, k), fill=JAUNE, width=8)
    txt(im, (W // 2, 120), 'SCRUM FIGHTERS', 70, (255, 255, 255), 6)
    size = 140
    while max(F(size).getlength(t) for t in lignes) > W - 110: size -= 4
    for i, t in enumerate(lignes): txt(im, (W // 2, 270 + i * 140), t, size, JAUNE, 10)
    d = ImageDraw.Draw(im); d.rounded_rectangle((W // 2 - 220, 1670, W // 2 + 220, 1770), 18, fill=JAUNE, outline=(0, 0, 0), width=6)
    d.text((W // 2, 1720), 'HORS-SÉRIE', font=F(66), fill=(0, 0, 0), anchor='mm')
    im.convert('RGB').save(B + f'shorts/hs-01-miniature-short-{n}.jpg', quality=92)
