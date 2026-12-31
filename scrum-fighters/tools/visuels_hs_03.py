"""Miniature (1280x720) et couvertures des Shorts (1080x1920) du hors-série « Le badge ». Usage : python3 tools/visuels_hs_03.py"""
import glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
T = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(T) + '/hors-serie/hs-03-le-badge/'
F = lambda s: ImageFont.truetype(T + '/fonts/bangers.ttf', s)
JAUNE = (255, 214, 0)
rd = lambda n: ImageEnhance.Color(ImageEnhance.Contrast(Image.open(B + 'images/' + n).convert('RGB')).enhance(1.15)).enhance(1.2)
def txt(im, xy, t, size, fill, stroke):
    l = Image.new('RGBA', im.size); a = dict(font=F(size), anchor='mm', stroke_width=stroke)
    ImageDraw.Draw(l).text((xy[0] + 8, xy[1] + 10), t, fill=(0, 0, 0, 235), stroke_fill=(0, 0, 0, 235), **a)
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, fill=fill, stroke_fill=(0, 0, 0), **a)
# miniature : le même visage à 22 ans (lueur rouge de la lampe) et à 52 ans (lumière dorée)
W, H = 1280, 720; CX, EY = 640, 226  # nez et yeux alignés
def face(n, cx, ey, ecart, teinte, k):
    c = rd(n); s = 206 / ecart; c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
    o = Image.new('RGB', (W, H)); o.paste(c, (round(CX - cx * s), round(EY - ey * s))); return Image.blend(o, Image.new('RGB', (W, H), teinte), k)
L = face(os.path.basename(glob.glob(B + 'images/20_*.png')[0]), 670, 262, 162, (225, 20, 20), .16)
L = ImageEnhance.Brightness(ImageEnhance.Color(L).enhance(.8)).enhance(1.2)
R = face(os.path.basename(glob.glob(B + 'images/36_*.png')[0]), 680, 283, 188, (255, 190, 60), .08)
g = Image.new('RGB', (W, H)); ImageDraw.Draw(g).ellipse((-330, -130, 330, 530), fill=(255, 30, 20)); L = ImageChops.screen(L, g.filter(ImageFilter.GaussianBlur(120)))
P = [(CX + 10, 0), (CX - 14, 130), (CX + 12, 250), (CX - 10, 390), (CX + 8, 520), (CX - 8, H)]
m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(P + [(W, H), (W, 0)], fill=255)
im = Image.composite(R, L, m.filter(ImageFilter.GaussianBlur(1))).convert('RGBA')
g = Image.new('RGBA', (W, H)); ImageDraw.Draw(g).line(P, fill=(255, 230, 80, 255), width=24, joint='curve'); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(13)))
ImageDraw.Draw(im).line(P, fill=(255, 255, 230), width=8, joint='curve')
a, b = '« SIGNE ', 'VERT. »'; f = F(200); w = f.getlength(a + b); x = (W - w) / 2
txt(im, (x + f.getlength(a) / 2, 605), a, 200, JAUNE, 12); txt(im, (x + f.getlength(a) + f.getlength(b) / 2, 605), b, 200, (60, 235, 100), 12)
for t, px in (('22 ANS', 150), ('52 ANS', W - 150)): txt(im, (px, 450), t, 84, (255, 255, 255), 7)
d = ImageDraw.Draw(im); lab = 'SCRUM FIGHTERS · HORS-SÉRIE'
d.rounded_rectangle((18, 16, 58 + F(38).getlength(lab), 70), 12, fill=(220, 20, 30), outline=(0, 0, 0), width=5)
d.text((38, 43), lab, font=F(38), fill=(255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
im.convert('RGB').save(B + 'hs-03-miniature.jpg', quality=92)
# couvertures des Shorts
W, H = 1080, 1920
for n, img, x0, lw, lignes in [('01', '14_Delmas_demande_la_signature.png', 215, 800, ['ALORS', 'SIGNE VERT']), ('02', '35_Le_pere_sort_le_papier.png', 240, 860, ['C’EST TA', 'SIGNATURE'])]:
    s = rd(img); im = s.resize((round(H * 1344 / 756), H)); x = (im.width - W) // 2
    im = ImageEnhance.Brightness(im.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(28))).enhance(.5).convert('RGBA')
    c = s.crop((x0, 0, x0 + lw, 756)); c = c.resize((W, round(756 * W / lw)), Image.LANCZOS); y = 530; im.alpha_composite(c.convert('RGBA'), (0, y))
    d = ImageDraw.Draw(im)
    for k in (y, y + c.height): d.line((0, k, W, k), fill=JAUNE, width=8)
    txt(im, (W // 2, 120), 'SCRUM FIGHTERS', 70, (255, 255, 255), 6)
    size = 140
    while max(F(size).getlength(t) for t in lignes) > W - 110: size -= 4
    for i, t in enumerate(lignes): txt(im, (W // 2, 270 + i * 140), t, size, JAUNE, 10)
    d = ImageDraw.Draw(im); d.rounded_rectangle((W // 2 - 220, 1670, W // 2 + 220, 1770), 18, fill=JAUNE, outline=(0, 0, 0), width=6)
    d.text((W // 2, 1720), 'HORS-SÉRIE', font=F(66), fill=(0, 0, 0), anchor='mm')
    im.convert('RGB').save(B + f'shorts/hs-03-miniature-short-{n}.jpg', quality=92)
