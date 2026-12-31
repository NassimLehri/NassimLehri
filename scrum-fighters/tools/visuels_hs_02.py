"""Miniature (1280x720) et couvertures des Shorts (1080x1920) du hors-série « Premier jour ». Usage : python3 tools/visuels_hs_02.py"""
import glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
T = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(T) + '/hors-serie/hs-02-premier-jour/'
F = lambda s: ImageFont.truetype(T + '/fonts/bangers.ttf', s)
JAUNE = (255, 214, 0)
rd = lambda n: ImageEnhance.Color(ImageEnhance.Contrast(Image.open(B + 'images/' + n).convert('RGB')).enhance(1.15)).enhance(1.2)
def txt(im, xy, t, size, fill, stroke):
    l = Image.new('RGBA', im.size); a = dict(font=F(size), anchor='mm', stroke_width=stroke)
    ImageDraw.Draw(l).text((xy[0] + 8, xy[1] + 10), t, fill=(0, 0, 0, 235), stroke_fill=(0, 0, 0, 235), **a)
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, fill=fill, stroke_fill=(0, 0, 0), **a)
# miniature : Kevin ému le premier jour (doré), puis face au logiciel de montage (bleu), séparés par une coupe franche
W, H = 1280, 720
def face(n, cx, ey, s, X, Y, teinte, k):
    c = rd(os.path.basename(glob.glob(B + f'images/{n}_*.png')[0])); c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
    o = Image.new('RGB', (W, H)); o.paste(c, (round(X - cx * s), round(Y - ey * s))); return Image.blend(o, Image.new('RGB', (W, H), teinte), k)
L = ImageEnhance.Brightness(face('08', 700, 268, 1.25, 345, 262, (255, 180, 60), .14)).enhance(1.1)
R = ImageEnhance.Contrast(face('29', 700, 310, 1.2, 945, 275, (20, 70, 220), .14)).enhance(1.1)
P = [(735, 0), (585, H)]
m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(P + [(W, H), (W, 0)], fill=255)
im = Image.composite(R, L, m.filter(ImageFilter.GaussianBlur(1))).convert('RGBA')
g = Image.new('RGBA', (W, H)); ImageDraw.Draw(g).line(P, fill=(255, 40, 40, 255), width=34); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
ImageDraw.Draw(im).line(P, fill=(0, 0, 0), width=22); ImageDraw.Draw(im).line(P, fill=(255, 255, 255), width=8)
a, b = '« J’AI JUSTE ', 'COUPÉ. »'; z = 200
while F(z).getlength(a + b) > W - 90: z -= 2
f = F(z); w = f.getlength(a + b); x = (W - w) / 2
txt(im, (x + f.getlength(a) / 2, 622), a, z, JAUNE, 12); txt(im, (x + f.getlength(a) + f.getlength(b) / 2, 622), b, z, (255, 60, 50), 12)
txt(im, (175, 505), 'LE PREMIER JOUR', 54, (255, 255, 255), 6)
d = ImageDraw.Draw(im); lab = 'SCRUM FIGHTERS · HORS-SÉRIE'
d.rounded_rectangle((18, 16, 58 + F(38).getlength(lab), 70), 12, fill=(220, 20, 30), outline=(0, 0, 0), width=5)
d.text((38, 43), lab, font=F(38), fill=(255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
im.convert('RGB').save(B + 'hs-02-miniature.jpg', quality=92)
# couvertures des Shorts
W, H = 1080, 1920
for n, img, x0, lw, lignes in [('01', '06_Homme_au_carton_ascenseur.png', 250, 860, ['MOI, C’EST', 'LE DERNIER']), ('02', '18_Gerard_regarde_le_film.png', 270, 760, ['J’AI JUSTE', 'COUPÉ'])]:
    s = rd(img); im = s.resize((round(H * 1344 / 756), H)); x = (im.width - W) // 2
    im = ImageEnhance.Brightness(im.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(28))).enhance(.5).convert('RGBA')
    c = s.crop((x0, 0, x0 + lw, 756)); c = c.resize((W, round(756 * W / lw)), Image.LANCZOS); y = 530; im.alpha_composite(c.convert('RGBA'), (0, y))
    d = ImageDraw.Draw(im)
    for k in (y, y + c.height): d.line((0, k, W, k), fill=JAUNE, width=8)
    txt(im, (W // 2, 120), 'SCRUM FIGHTERS', 70, (255, 255, 255), 6)
    size = 140
    while max(F(size).getlength(t) for t in lignes) > W - 110: size -= 4
    for i, t in enumerate(lignes): txt(im, (W // 2, 262 + i * 158), t, size, JAUNE, 10)
    d = ImageDraw.Draw(im); d.rounded_rectangle((W // 2 - 220, 1670, W // 2 + 220, 1770), 18, fill=JAUNE, outline=(0, 0, 0), width=6)
    d.text((W // 2, 1720), 'HORS-SÉRIE', font=F(66), fill=(0, 0, 0), anchor='mm')
    im.convert('RGB').save(B + f'shorts/hs-02-miniature-short-{n}.jpg', quality=92)
