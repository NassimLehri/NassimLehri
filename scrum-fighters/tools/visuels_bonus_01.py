"""Miniature (1280x720) et couverture du Short (1080x1920) du bonus « La veille ». Usage : python3 tools/visuels_bonus_01.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/saison-2/bonus-01/'
F = lambda s: ImageFont.truetype(os.path.dirname(os.path.abspath(__file__)) + '/fonts/bangers.ttf', s)
JAUNE = (255, 214, 0)
rd = lambda n: ImageEnhance.Color(ImageEnhance.Contrast(Image.open(B + 'images/' + n).convert('RGB')).enhance(1.15)).enhance(1.2)
def txt(im, xy, t, size, fill, stroke):
    l = Image.new('RGBA', im.size); a = dict(font=F(size), anchor='mm', stroke_width=stroke)
    ImageDraw.Draw(l).text((xy[0] + 8, xy[1] + 10), t, fill=(0, 0, 0, 235), stroke_fill=(0, 0, 0, 235), **a)
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, fill=fill, stroke_fill=(0, 0, 0), **a)
# miniature : Sofia inquiète à gauche, Ren à droite, la nuit entre eux
W, H = 1280, 720
def part(n, box):
    c = rd(n).crop(box); return c.resize((round(c.width * H / c.height), H), Image.LANCZOS)
L = part('05_Sofia_reflet.png', (300, 60, 850, 560)); R = part('15_Balustrade.png', (740, 0, 1300, 400))
bg = Image.new('RGB', (W, H)); bg.paste(L, (-80, 0)); r = Image.new('RGB', (W, H)); r.paste(R, (560, 0)); 
m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(690, 0), (W, 0), (W, H), (590, H)], fill=255)
im = Image.composite(r, bg, m.filter(ImageFilter.GaussianBlur(2))).convert('RGBA')
g = Image.new('RGBA', (W, H)); ImageDraw.Draw(g).line([(690, 0), (590, H)], fill=(255, 205, 130, 255), width=26); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
ImageDraw.Draw(im).line([(690, 0), (590, H)], fill=(255, 245, 220), width=8)
txt(im, (W // 2, 590), 'IL PART ?', 210, JAUNE, 12)
d = ImageDraw.Draw(im); lab = 'SCRUM FIGHTERS · LA VEILLE'
d.rounded_rectangle((18, 16, 58 + F(46).getlength(lab), 80), 12, fill=(220, 20, 30), outline=(0, 0, 0), width=5)
d.text((38, 48), lab, font=F(46), fill=(255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
im.convert('RGB').save(B + 's2-bonus-01-miniature.jpg', quality=92)
# couverture du Short
W, H = 1080, 1920; s = rd('05_Sofia_reflet.png')
im = s.resize((round(H * 1344 / 756), H)).crop((1100, 0, 1100 + W, H)).filter(ImageFilter.GaussianBlur(28)); im = ImageEnhance.Brightness(im).enhance(.5).convert('RGBA')
c = s.crop((340, 0, 1110, 756)); c = c.resize((W, round(756 * W / 770)), Image.LANCZOS); y = 530; im.alpha_composite(c.convert('RGBA'), (0, y))
d = ImageDraw.Draw(im)
for k in (y, y + c.height): d.line((0, k, W, k), fill=JAUNE, width=8)
txt(im, (W // 2, 120), 'SCRUM FIGHTERS', 70, (255, 255, 255), 6)
for i, t in enumerate(['NE LUI DEMANDE', 'PAS DE RESTER']): txt(im, (W // 2, 270 + i * 140), t, 140, JAUNE, 10)
d = ImageDraw.Draw(im); d.rounded_rectangle((W // 2 - 190, 1670, W // 2 + 190, 1770), 18, fill=JAUNE, outline=(0, 0, 0), width=6)
d.text((W // 2, 1720), 'LA VEILLE', font=F(66), fill=(0, 0, 0), anchor='mm')
im.convert('RGB').save(B + 'shorts/s2-bonus-01-miniature-short-01.jpg', quality=92)
