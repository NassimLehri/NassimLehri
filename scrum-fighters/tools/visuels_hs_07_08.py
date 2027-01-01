"""Miniatures (1280x720) et couvertures des Shorts (1080x1920) des hors-séries 7 et 8. Usage : python3 tools/visuels_hs_07_08.py"""
import glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T) + '/hors-serie/'
D = {n: glob.glob(R + f'hs-{n}-*')[0] + '/' for n in ('07', '08')}
F = lambda s: ImageFont.truetype(T + '/fonts/bangers.ttf', s)
JAUNE, ROUGE, VERT, BLANC = (255, 214, 0), (255, 58, 48), (60, 235, 100), (255, 255, 255)
def rd(hs, n): return ImageEnhance.Color(ImageEnhance.Contrast(Image.open(glob.glob(D[hs] + f'images/{n}_*.png')[0]).convert('RGB')).enhance(1.12)).enhance(1.2)
def txt(im, xy, t, size, fill, stroke):
    l = Image.new('RGBA', im.size); a = dict(font=F(size), anchor='mm', stroke_width=stroke)
    ImageDraw.Draw(l).text((xy[0] + 8, xy[1] + 10), t, fill=(0, 0, 0, 235), stroke_fill=(0, 0, 0, 235), **a)
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, fill=fill, stroke_fill=(0, 0, 0), **a)
W, H = 1280, 720
def pose(c, cx, cy, e, px, py):  # le point (cx, cy) de l'image, agrandie e fois, tombe en (px, py)
    o = Image.new('RGB', (W, H)); c = c.resize((round(c.width * e), round(c.height * e)), Image.LANCZOS); o.paste(c, (round(px - cx * c.width), round(py - cy * c.height))); return o
def teinte(im, col, k): return Image.blend(im, Image.new('RGB', im.size, col), k)
def coupe(g, d, xh, xb):  # moitié gauche et moitié droite séparées par une diagonale lumineuse
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(xh, 0), (W, 0), (W, H), (xb, H)], fill=255)
    im = Image.composite(d, g, m).convert('RGBA'); l = Image.new('RGBA', (W, H))
    ImageDraw.Draw(l).line([(xh, 0), (xb, H)], fill=(255, 230, 80, 255), width=26); im.alpha_composite(l.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(im).line([(xh, 0), (xb, H)], fill=(255, 255, 235), width=9); return im
def fini(im, hs, parts, size, labs=()):  # titre en deux couleurs, étiquette rouge, libellés
    o = Image.new('L', (1, H)); [o.putpixel((0, y), max(0, min(190, (y - 430) * 190 // 200))) for y in range(H)]
    n = Image.new('RGBA', (W, H), (0, 0, 0, 255)); n.putalpha(o.resize((W, H))); im.alpha_composite(n)
    while F(size).getlength(''.join(t for t, _ in parts)) > W - 70: size -= 4
    f = F(size); x = (W - f.getlength(''.join(t for t, _ in parts))) / 2
    for t, c in parts: w = f.getlength(t); txt(im, (x + w / 2, 612), t, size, c, 12); x += w
    for t, px, py, c, s in labs: txt(im, (px, py), t, s, c, 7)
    d = ImageDraw.Draw(im); lab = 'SCRUM FIGHTERS · HORS-SÉRIE'
    d.rounded_rectangle((18, 16, 58 + F(38).getlength(lab), 70), 12, fill=(220, 20, 30), outline=(0, 0, 0), width=5)
    d.text((38, 43), lab, font=F(38), fill=BLANC, anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
    im.convert('RGB').save(D[hs] + f'hs-{hs}-miniature.jpg', quality=92)
# 7 : le jeune Ren qui hurle, et le bureau vide
g = teinte(pose(rd('07', '11'), .30, .30, 1.45, 330, 290), (200, 20, 10), .22)
d = teinte(pose(rd('07', '13'), .5, .45, 1.75, 950, 300), (20, 60, 150), .18)
fini(coupe(g, d, 720, 610), '07', [('« J’AVAIS ', JAUNE), ('RAISON ! »', ROUGE)], 200, [('ET PLUS PERSONNE', 1010, 482, BLANC, 66)])
# 8 : petite Yuki, son 98 sur 100
im = pose(rd('08', '08'), .45, .42, 1.22, 560, 300).convert('RGBA')
fini(im, '08', [('« ET LES ', JAUNE), ('DEUX POINTS ? »', ROUGE)], 190, [('98 / 100', 175, 400, BLANC, 100)])
# couvertures des Shorts : (hors-série, n°, image, x de départ, largeur prise, lignes)
W, H = 1080, 1920
for hs, n, img, x0, lw, lignes in [
    ('07', '01', '14', 180, 900, ['OUI. ET MAINTENANT,', 'AVEC QUI ?']), ('07', '02', '35', 330, 860, ['JE SUIS FATIGUÉ,', 'MAÎTRE.']),
    ('08', '01', '08', 190, 860, ['BRAVO. ET LES', 'DEUX POINTS ?']), ('08', '02', '35', 290, 860, ['J’ÉTAIS À NEUF', 'MILLE KILOMÈTRES.'])]:
    s = rd(hs, img); im = s.resize((round(H * 1344 / 756), H)); x = (im.width - W) // 2
    im = ImageEnhance.Brightness(im.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(28))).enhance(.5).convert('RGBA')
    c = s.crop((x0, 0, x0 + lw, 756)); c = c.resize((W, round(756 * W / lw)), Image.LANCZOS); y = 530; im.alpha_composite(c.convert('RGBA'), (0, y))
    d = ImageDraw.Draw(im)
    for k in (y, y + c.height): d.line((0, k, W, k), fill=JAUNE, width=8)
    txt(im, (W // 2, 120), 'SCRUM FIGHTERS', 70, BLANC, 6)
    size = 140
    while max(F(size).getlength(t) for t in lignes) > W - 110: size -= 4
    for i, t in enumerate(lignes): txt(im, (W // 2, 270 + i * 140), t, size, JAUNE, 10)
    d = ImageDraw.Draw(im); d.rounded_rectangle((W // 2 - 220, 1670, W // 2 + 220, 1770), 18, fill=JAUNE, outline=(0, 0, 0), width=6)
    d.text((W // 2, 1720), 'HORS-SÉRIE', font=F(66), fill=(0, 0, 0), anchor='mm')
    os.makedirs(D[hs] + 'shorts', exist_ok=True); im.convert('RGB').save(D[hs] + f'shorts/hs-{hs}-miniature-short-{n}.jpg', quality=92)
