"""Nouvelles miniatures A et B des épisodes 1 à 7 (d'après l'analyse de YouTube Studio), 1280x720.
Ne remplace pas les miniatures actuelles : écrit episode-NN/miniatures-ab/. Usage : python3 tools/miniatures_ab.py [NN ...]"""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T) + '/'; W, H = 1280, 720
F = lambda s: ImageFont.truetype(T + '/fonts/bangers.ttf', s)
JAUNE, ROUGE, BLANC = (255, 214, 0), (255, 58, 48), (255, 255, 255)
RGE, BLEU = (200, 20, 10), (20, 60, 150)
def rd(ep, n): return ImageEnhance.Color(ImageEnhance.Contrast(Image.open(sorted(glob.glob(R + f'episode-0{ep}/images/{n}_*') or glob.glob(R + f'episode-0{ep}/images/{n}*'))[0]).convert('RGB')).enhance(1.12)).enhance(1.2)
def pose(c, cx, cy, e, px, py):  # le point (cx, cy) tombe en (px, py) ; e : 1 = largeur de l'image sur 1280
    k = e * W / c.width; c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    x, y = round(px - cx * c.width), round(py - cy * c.height)
    o = Image.new('RGB', (W, H)); o.paste(c, (x, y)); return o
def teinte(im, col, k): return Image.blend(im, Image.new('RGB', im.size, col), k)
def lum(im, k): return ImageEnhance.Brightness(im).enhance(k)
def coupe(g, d, xh=700, xb=590):
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon([(xh, 0), (W, 0), (W, H), (xb, H)], fill=255)
    im = Image.composite(d, g, m).convert('RGBA'); l = Image.new('RGBA', (W, H))
    ImageDraw.Draw(l).line([(xh, 0), (xb, H)], fill=(255, 230, 80, 255), width=26); im.alpha_composite(l.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(im).line([(xh, 0), (xb, H)], fill=(255, 255, 235), width=9); return im
def vignette(im, k=.45):
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).ellipse((-160, -200, W + 160, H + 160), fill=255)
    return Image.composite(im, lum(im, k), m.filter(ImageFilter.GaussianBlur(120)))
def txt(im, xy, t, size, fill, stroke=12, anchor='mm'):
    l = Image.new('RGBA', im.size); a = dict(font=F(size), anchor=anchor, stroke_width=stroke)
    ImageDraw.Draw(l).text((xy[0] + 8, xy[1] + 10), t, fill=(0, 0, 0, 235), stroke_fill=(0, 0, 0, 235), **a)
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, fill=fill, stroke_fill=(0, 0, 0), **a)
def viseur(im, x0=30, y0=28, x1=W - 30, y1=690):  # viseur de caméra : coins et REC
    d = ImageDraw.Draw(im); q = 80
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            for w, c in ((14, (0, 0, 0)), (8, BLANC)): d.line([(x + sx * q, y), (x, y), (x, y + sy * q)], fill=c, width=w, joint='curve')
    d.ellipse((x0 + 34, y0 + 30, x0 + 82, y0 + 78), fill=ROUGE, outline=(0, 0, 0), width=5); txt(im, (x0 + 100, y0 + 54), 'REC', 66, BLANC, 6, 'lm')
def fini(im, ep, v, parts, size=210, badge=None, y=584, dest=None):
    im = im.convert('RGBA'); o = Image.new('L', (1, H)); [o.putpixel((0, j), max(0, min(190, (j - 430) * 190 // 200))) for j in range(H)]
    n = Image.new('RGBA', (W, H), (0, 0, 0, 255)); n.putalpha(o.resize((W, H))); im.alpha_composite(n)
    while F(size).getlength(''.join(t for t, _ in parts)) > W - 80: size -= 4
    f = F(size); x = (W - f.getlength(''.join(t for t, _ in parts))) / 2
    for t, c in parts: w = f.getlength(t); txt(im, (x + w / 2, y), t, size, c, 13); x += w
    if badge:
        d = ImageDraw.Draw(im); w = F(60).getlength(badge); d.rounded_rectangle((24, 20, 72 + w, 104), 14, fill=(220, 20, 30), outline=(0, 0, 0), width=6)
        d.text((48, 62), badge, font=F(60), fill=BLANC, anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))
    if dest: im.convert('RGB').save(dest, quality=92); return
    D = R + f'episode-0{ep}/miniatures-ab/'; os.makedirs(D, exist_ok=True); im.convert('RGB').save(D + f'episode-0{ep}-miniature-{v}.jpg', quality=92)
def ep1():
    fini(coupe(pose(rd(1, '29'), .56, .42, 1.25, 320, 270), teinte(pose(rd(1, '31'), .5, .42, 1.1, 950, 260), RGE, .2)), 1, 'a', [('IL A ', JAUNE), ('3 MOIS', ROUGE)], 250, 'ÉP. 1')
    im = fondu(pose(rd(1, '29'), .56, .42, 1.15, 300, 270), pose(rd(1, '34'), .48, .3, 2.0, 900, 260), 520, 680)
    fini(vignette(im, .6), 1, 'b', [('IL NE ', JAUNE), ('TIENDRA PAS', ROUGE)], 220, 'ÉP. 1')
def ep2():
    g = rd(2, '27')
    fini(coupe(teinte(pose(g, .52, .33, 1.35, 300, 250), RGE, .12), teinte(pose(rd(2, '22'), .47, .2, 1.5, 950, 210), BLEU, .12)), 2, 'a', [('PIÈGE ', JAUNE), ('SILENCIEUX', ROUGE)])
    fini(vignette(pose(g, .52, .33, 1.3, 560, 265)), 2, 'b', [('AUCUNE ', JAUNE), ('TRACE', ROUGE)], 250)
def fondu(g, d, x0, x1):  # g à gauche, d à droite, mélange progressif entre x0 et x1
    m = Image.new('L', (W, 1)); [m.putpixel((x, 0), max(0, min(255, (x - x0) * 255 // (x1 - x0)))) for x in range(W)]
    return Image.composite(d, g, m.resize((W, H)))
def rouge(im):  # deux tons, noir et rouge sombre
    return ImageOps.colorize(ImageOps.autocontrast(im.convert('L')), (8, 0, 4), (235, 60, 45), mid=(110, 12, 16))
def ep3():
    fini(coupe(teinte(pose(rd(3, '34'), .53, .3, 1.5, 320, 260), RGE, .16), pose(rd(3, '18'), .515, .30, 2.5, 950, 290)), 3, 'a', [('23H47', JAUNE)], 290, 'ÉP. 3')
    c = pose(rd(3, '10'), .36, .45, 1.03, 690, 332)
    fini(vignette(fondu(rouge(pose(rd(3, '34'), .53, .3, 1.3, 225, 250)), c, 330, 500), .55), 3, 'b', [('IL NIE ', JAUNE), ('TOUT', ROUGE)], 250, 'ÉP. 3')
def ep4():
    im = coupe(pose(rd(4, '15'), .46, .5, 1.25, 320, 270), pose(rd(4, '26'), .58, .22, 1.7, 980, 230)); viseur(im, y0=118, x1=585, y1=490)
    fini(im, 4, 'a', [('C’ÉTAIT UN ', JAUNE), ('PIÈGE', ROUGE)], badge='ÉP. 4')
    im = vignette(pose(rd(4, '22'), .5, .36, 1.18, 640, 275)).convert('RGBA'); viseur(im, y0=118, y1=500)
    fini(im, 4, 'b', [('TOUT ÉTAIT ', JAUNE), ('FILMÉ', ROUGE)], badge='ÉP. 4')
def ep5():
    fini(coupe(pose(rd(5, '19'), .47, .55, 1.25, 320, 290), pose(rd(5, '08'), .53, .45, 1.08, 950, 310)), 5, 'a', [('IL A LA ', JAUNE), ('PREUVE', ROUGE)], badge='ÉP. 5')
    fini(vignette(pose(rd(5, '20'), .5, .42, 1.15, 640, 270)), 5, 'b', [('SA ', JAUNE), ('VENGEANCE ?', ROUGE)], badge='ÉP. 5')
def ep6():
    g = pose(rd(6, '15'), .455, .27, 1.95, 350, 225)
    im = coupe(teinte(g, RGE, .08), pose(rd(6, '21'), .5, .33, 1.35, 960, 270))
    fini(im, 6, 'a', [('TROP ', JAUNE), ('TARD', ROUGE)], 270, 'ÉP. 6')
    d = pose(ImageOps.mirror(rd(6, '15')), .545, .27, 2.3, 960, 290)
    fini(vignette(fondu(pose(rd(6, '21'), .5, .33, 1.45, 340, 280), d, 590, 740), .6), 6, 'b', [('PIÉGÉ', ROUGE)], 280, 'ÉP. 6')
def ep7():
    fini(coupe(teinte(pose(rd(7, '53'), .52, .25, 1.9, 340, 260), RGE, .1), pose(rd(7, '45'), .6, .33, 1.5, 970, 260)), 7, 'a', [('LA ', JAUNE), ('CHUTE', ROUGE)], 270, 'FINAL')
    im = fondu(pose(rd(7, '60'), .44, .42, 1.5, 300, 290), pose(rd(7, '56'), .5, .33, 1.08, 960, 238), 590, 720)
    fini(vignette(im, .6), 7, 'b', [('SUSPENDU', ROUGE)], 280, 'FINAL')
if __name__ == '__main__':
    for n in sys.argv[1:] or '1234567': globals()['ep' + str(int(n))]()
