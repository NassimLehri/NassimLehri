"""Miniatures (1280x720) et couvertures des Shorts (1080x1920) des hors-séries 4, 5 et 6. Usage : python3 tools/visuels_hs_04_06.py"""
import glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T) + '/hors-serie/'
D = {n: glob.glob(R + f'hs-{n}-*')[0] + '/' for n in ('04', '05', '06')}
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
# 4 : Jo de face, toute la salle le fixe
c = pose(rd('04', '16'), .5, .40, 1.32, 640, 300)
m = Image.new('L', (W, H)); ImageDraw.Draw(m).ellipse((370, 20, 910, 900), fill=255); m = m.filter(ImageFilter.GaussianBlur(90))
im = Image.composite(c, ImageEnhance.Brightness(teinte(c, (190, 10, 10), .28)).enhance(.82), m)
fini(im.convert('RGBA'), '04', [('« QUI A ', JAUNE), ('APPUYÉ ? »', ROUGE)], 200)
# 5 : Gérard à 26 ans, Gérard trente ans plus tard
g = pose(rd('05', '07'), .70, .29, 1.62, 330, 300)
d = pose(rd('05', '26'), .5, .36, 1.42, 930, 290)
fini(coupe(teinte(g, (255, 200, 90), .08), d, 690, 590), '05', [('« J’AI ÉCRIT ', JAUNE), ('TON NOM. »', ROUGE)], 190, [('26 ANS', 125, 480, BLANC, 78), ('56 ANS', 1155, 480, BLANC, 78)])
# 6 : Daichi, et l'envers du tableau
g = pose(rd('06', '03'), .44, .34, 1.5, 300, 300); d = pose(rd('06', '25'), .5, .3, 1.42, 880, 300)
fini(coupe(g, d, 640, 530), '06', [('« RETOURNE ', JAUNE), ('LE TABLEAU. »', ROUGE)], 180, [('14 CARTES CACHÉES', 975, 482, BLANC, 70)])
# couvertures des Shorts : (hors-série, n°, image, x de départ, largeur prise, lignes)
W, H = 1080, 1920
for hs, n, img, x0, lw, lignes in [
    ('04', '01', '18', 300, 800, ['UN INCIDENT A', 'TOUJOURS UN NOM']), ('04', '02', '38', 330, 800, ['ARRÊTE DE', 'TE CHERCHER']),
    ('05', '01', '14', 270, 800, ['LE CRAYON, C’EST', 'POUR CEUX QUI DOUTENT']), ('05', '02', '35', 270, 800, ['JE NE TE', 'PARDONNE PAS']),
    ('06', '01', '18', 400, 860, ['IL MENT. JE LUI', 'EN PARLE DEMAIN.']), ('06', '02', '37', 480, 800, ['J’AI BESOIN', 'D’AIDE.'])]:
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
